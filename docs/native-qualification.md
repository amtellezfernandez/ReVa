# Qualify a native evaluation

Run the stock evaluator and the ReVa integration on the same small set of
attempts before collecting comparison results. Choose these attempts before
running the full study and keep them separate from confirmation.

| Check | Evidence to retain |
| --- | --- |
| Identity | Benchmark and runtime revisions, task and initial-state IDs, task and policy seeds, checkpoint and transform digests. |
| Reset | Native initial state and first observation, including camera order, language inputs and controller state. |
| Execution | Ordered observations, native prediction outputs, actions after postprocessing, executed prefixes and stopping reasons. |
| Outcomes | Native success predicate and score for successes, failures and time limits. |
| Timing | Device, warm-up, batch and chunk sizes, runtime precision, synchronization method and named measurement boundary. |

Run matching inputs through the native and adapted paths. Compare the
preprocessed inputs and the **executed** actions separately from the model's
raw output. Check action normalization, control coordinates and gripper
conventions against the native evaluator. A matching seed does not prove that
the same initial state was selected. In a LIBERO runtime with an initial-state
cursor, freeze the selected state explicitly and check the cursor behavior
across resets and automatic resets.

For a recurrent adapter, verify whether its model advances state per native
observation, per policy call, or only inside a single predicted chunk.
Use `compare_recurrent_policy_outputs` for explicitly scheduled state-update
parity and enable the runner's ingest hook only if native behavior calls
for it. A match with random weights on synthetic observations is an adapter
smoke test, not qualification for a trained checkpoint or benchmark.

Keep offline losses, closed-loop outcomes and latency results in their own
measurement units. A verified artifact, consistent metadata, or connected
simulator alone does not establish a scientific claim. Record what you
checked, which native samples passed, and what remains unverified.

- [Benchmark adapter](benchmark-adapter.md)
- [Offline evaluation example](../examples/advanced/offline_eval/)
- [Evidence and execution boundaries](architecture.md)
