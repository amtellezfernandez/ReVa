import pytest

from reva.analysis.dataset_splits import audit_grouped_split
from reva.protocols import measure_native_latency


def test_native_timing_excludes_warmup_and_includes_completion():
    completions = []
    work = []
    ticks = iter([100, 125, 150, 195])
    report = measure_native_latency(
        lambda: work.append("invoke"),
        boundary="forward",
        warmup_calls=3,
        measured_calls=2,
        synchronize=lambda: completions.append(len(work)),
        clock_ns=lambda: next(ticks),
    )
    assert len(work) == 5
    assert completions == [3, 4, 4, 5]
    assert report["samples_ns"] == [25, 45]
    assert report["denominator"] == "invocation"
    assert report["completion"] == "adapter_synchronized"

    with pytest.raises(ValueError, match="cold load"):
        measure_native_latency(lambda: None, boundary="load", warmup_calls=2, measured_calls=1)


def test_grouped_split_catches_trajectory_overlap_across_distinct_frames():
    rows = [
        {"trajectory": "a", "split": "train", "frame": 0},
        {"trajectory": "a", "split": "test", "frame": 1},
        {"trajectory": "b", "split": "test", "frame": 0},
    ]
    report = audit_grouped_split(rows, group_key="trajectory")
    assert report["cross_partition_groups"] == {"a": ["test", "train"]}
    assert not report["disjoint_by_group"]
    assert audit_grouped_split([rows[0], rows[2]], group_key="trajectory")["disjoint_by_group"]


def test_recurrent_parity_detects_missing_updates_between_predictions():
    from reva.analysis.parity import compare_recurrent_policy_outputs
    from reva.contracts import ActionChunk, Observation

    class Model:
        policy_id = "recurrent"

        def __init__(self, skip=None):
            self.skip = skip

        def reset(self, *, seed):
            self.state = seed

        def ingest(self, observation):
            if observation.sequence != self.skip:
                self.state += observation.sequence

        def predict(self, observation, *, denoising_steps):
            return ActionChunk((self.state,))

    observations = [Observation(seq, float(seq)) for seq in range(3)]

    def compare(other):
        return compare_recurrent_policy_outputs(
            Model(), other, observations, prediction_sequences=[0, 2], seed=42
        )

    assert compare(Model()).equrevaent
    assert compare(Model(skip=1)).mismatches == ({"sequence": 2, "kind": "action_chunk_mismatch"},)
