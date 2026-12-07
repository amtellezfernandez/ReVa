import json
from pathlib import Path

import pytest

from reva.analysis.campaign_audit import audit_campaign_directory
from reva.campaigns import CampaignExecutor, compile_campaign_spec
from reva.protocols import ProtocolResult


def test_native_feature_evaluation_uses_campaign_evidence_without_episodes(tmp_path):
    plan = compile_campaign_spec(
        {
            "schema": "reva.campaign.v1",
            "experiment": {"name": "offline-features"},
            "task": {"task_id": "frozen-features"},
            "environments": [{"id": "cpu", "kind": "offline"}],
            "execution": {"protocol_id": "feature-eval.v1"},
            "evaluation": {"paired": True, "seeds": [7, 9], "conditions": [{"id": "reference"}]},
        }
    )

    class FeatureEvaluation:
        protocol_id = "feature-eval.v1"

        def validate(self, attempt):
            assert attempt.task_seed in (7, 9)

        def execute(self, attempt, context):
            (context.output / "features.json").write_text(json.dumps([attempt.task_seed, 1]))
            return ProtocolResult("features", {"dimensions": 2})

    with pytest.raises(ValueError, match="requires evaluation protocol"):
        CampaignExecutor(plan, tmp_path / "missing")
    executor = CampaignExecutor(
        plan, tmp_path / "campaign", evaluation_protocol=FeatureEvaluation()
    )
    result = executor.run()
    assert len(result.committed_attempt_ids) == 2
    assert executor.run().skipped_attempt_ids == result.committed_attempt_ids
    audit = audit_campaign_directory(tmp_path / "campaign")
    assert audit.attempts_complete and audit.evidence_verified
    assert not audit.claim.prerequisites["outcome_present"]
    for row in executor.ledger.records:
        assert row["task_outcome"] is None
        assert row["success_count"] is None
        summary = json.loads(Path(row["attempt_summary_path"]).read_text(encoding="utf-8"))
        assert summary["output_kind"] == "features"
        assert summary["scientific_validity"] == "unverified"


def test_native_protocol_only_receives_verified_frozen_inputs(tmp_path):
    import hashlib

    dataset = tmp_path / "dataset.json"
    dataset.write_text("[1, 2, 3]", encoding="utf-8")
    sha256 = hashlib.sha256(dataset.read_bytes()).hexdigest()
    plan = compile_campaign_spec(
        {
            "schema": "reva.campaign.v1",
            "experiment": {"name": "offline-input"},
            "task": {"task_id": "read-data"},
            "environments": [{"id": "cpu", "kind": "offline"}],
            "execution": {"protocol_id": "inspect-json.v1"},
            "evaluation": {
                "paired": True,
                "seeds": [13],
                "conditions": [
                    {
                        "id": "inspect",
                        "experimental_units": [
                            {"level": "training_replicate", "id": "replicate-1"},
                            {"level": "checkpoint", "id": "student-1"},
                        ],
                        "input_artifacts": [
                            {"artifact_id": "eval", "kind": "dataset", "sha256": sha256}
                        ],
                    }
                ],
            },
        }
    )
    visits = []

    class InspectDataset:
        protocol_id = "inspect-json.v1"

        def validate(self, attempt):
            pass

        def execute(self, attempt, context):
            visits.append(attempt.key.attempt_id)
            records = json.loads(context.inputs["eval"].read_text())
            return ProtocolResult("dataset_summary", {"records": len(records)})

    def bind(_):
        return {"eval": dataset}

    matched = CampaignExecutor(
        plan,
        tmp_path / "matched",
        evaluation_protocol=InspectDataset(),
        input_resolver=bind,
    )
    assert len(matched.run().committed_attempt_ids) == 1
    assert matched.audit().evidence_verified
    attempt = plan.attempts[0]
    manifest_path = tmp_path / "matched" / "attempts" / attempt.key.attempt_id / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["experimental_units"] == attempt.metadata["condition"]["experimental_units"]
    assert manifest["input_artifacts"][0]["sha256"] == sha256
    assert str(dataset) not in manifest_path.read_text()

    dataset.write_text("[9, 2, 3]", encoding="utf-8")
    mismatch = CampaignExecutor(
        plan,
        tmp_path / "mismatch",
        evaluation_protocol=InspectDataset(),
        input_resolver=bind,
    )
    assert len(mismatch.run().failed_attempt_ids) == 1
    assert len(visits) == 1
    assert "does not match frozen digest" in mismatch.ledger.records[0]["error"]
