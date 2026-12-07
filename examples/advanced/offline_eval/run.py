"""Measure open-loop loss on frozen trajectories without simulating episodes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from reva import CampaignExecutor, PairedStudy, condition_grid
from reva.analysis.dataset_splits import audit_grouped_split
from reva.evidence import sha256_file
from reva.protocols import ProtocolResult

DATASET = Path(__file__).with_name("trajectories.json")


class OfflineActionLoss:
    protocol_id = "offline-action-loss.v1"

    def validate(self, attempt):
        scale = attempt.metadata["condition"]["scale"]
        if scale not in (0.5, 1.0):
            raise ValueError("this fixture defines only two policy settings")

    @staticmethod
    def predict(observation, scale):
        # Replace this fixture with native checkpoint inference.
        return [scale * observation, 2 * scale * observation]

    def execute(self, attempt, context):
        rows = json.loads(context.inputs["trajectories"].read_text())
        split = audit_grouped_split(rows, group_key="trajectory_id")
        if not split["disjoint_by_group"]:
            raise ValueError("trajectory crosses the frozen split")
        scale = attempt.metadata["condition"]["scale"]
        losses = []
        groups = set()
        for row in rows:
            if row["split"] != "evaluation":
                continue
            groups.add(row["trajectory_id"])
            prediction = self.predict(row["observation"], scale)
            target = row["actions"]
            if not target or len(prediction) != len(target):
                raise ValueError("native prediction and target action chunks must align")
            losses.extend(
                (estimated - expected) ** 2 for estimated, expected in zip(prediction, target)
            )
        if not losses:
            raise ValueError("no held-out action components to score")
        return ProtocolResult(
            "action_chunk",
            {
                "mean_squared_error": sum(losses) / len(losses),
                "denominator": "held_out_action_component",
                "action_components": len(losses),
                "held_out_trajectories": len(groups),
                "split_audit": split,
            },
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runs/offline-evaluation"))
    args = parser.parse_args()
    protocol = OfflineActionLoss()
    study = PairedStudy(
        name="offline-action-loss",
        task_id="frozen-trajectories",
        environments=({"id": "local-cpu", "kind": "offline"},),
        execution={"protocol_id": protocol.protocol_id},
        conditions=condition_grid(
            scale=[0.5, 1.0],
            fixed={
                "input_artifacts": [
                    {
                        "artifact_id": "trajectories",
                        "kind": "evaluation_dataset",
                        "sha256": sha256_file(DATASET),
                    }
                ]
            },
        ),
        seeds=(42,),
    )
    plan = study.freeze()
    executor = CampaignExecutor(
        plan,
        args.output,
        evaluation_protocol=protocol,
        input_resolver=lambda _: {"trajectories": DATASET},
    )
    result = executor.run()
    audit = executor.audit()
    if result.failed_attempt_ids or not audit.evidence_verified or not audit.attempts_complete:
        raise RuntimeError(f"Check the attempt ledger in {args.output}")
    for attempt in plan.attempts:
        row = executor.ledger.record_for(attempt.key.attempt_id)
        summary = json.loads(Path(row["attempt_summary_path"]).read_text())
        metrics = summary["metrics"]
        print(
            f"scale={attempt.metadata['condition']['scale']}: MSE {metrics['mean_squared_error']:.3f}"
        )
    print(f"Evidence: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
