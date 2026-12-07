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

## Numerical agreement

Exact trace comparisons are the default. If a comparison intentionally permits
numerical differences, choose tolerances before inspecting outcomes and use
the separate numeric comparison helper:

```python
import reva as rv

reference = [[0.0, 1.0]]
candidate = [[0.0001, 1.0]]
report = rv.compare_numeric_arrays(reference, candidate, atol=0.001, rtol=0.0)
print(report.exact_equal)       # False
print(report.within_tolerance)  # True
```

The values here are illustrative, not recommended tolerances. Every component
must satisfy `abs(candidate - reference) <= atol + rtol * abs(reference)`.
Shapes must match; empty, ragged, nonfinite or nonnumeric inputs are rejected.
The helper accepts finite Python numeric scalars and rectangular sequences;
convert arrays from external libraries to host sequences before comparison.
Use `report.to_dict()` to retain JSON-compatible evidence with component
counts, maximum absolute error, tolerances and the reference denominator.
It requires no numerical-library dependency. Record the original dtype,
observation identity and compared boundary separately. Numerical agreement
alone does not establish trace identity, action semantics or task equivalence.

## Fixed-horizon chunk execution

For non-diffusion chunk predictors, select `denoising_steps=None`.
Declare the actual model output bound as `max_chunk_length` in
`ModelCapabilityProfile`, with `supports_variable_action_horizon=False`
for a fixed-horizon predictor. For example, a native predictor returning
ten actions per call should declare a maximum of ten; ReVa can then
schedule prefixes of one, two, five or ten without modifying its model.
The runner rejects impossible prefixes and short or oversized predictions
before dispatching actions. Variable-horizon adapters may produce shorter
chunks, and legacy adapters without a declared bound retain their existing
short-prefix behavior.

Each executed-action event records `predicted_chunk_length` and
`planned_prefix_length` alongside the requested `action_prefix`.
Actual execution can be shorter because an episode ends or reaches its
step budget; count executed-action events by inference ID. These values
distinguish output length, planned prefix and observed execution without
assuming that recurrent processing inside a chunk persists between observations.

## Native preprocessing and action boundaries

Use `reva.analysis.parity.compare_native_boundaries` to compare captured
native numeric input tensors by name and the postprocessed action vectors
against a reference implementation, with explicit tolerances. Convert tensors
to host numeric sequences first. Supply the native and adapted `ActionSpec`
descriptions independently; equal numeric values do not qualify if units,
ordering, labels, dimension, signal or reference frame differ. Missing inputs,
malformed chunks and unequal shapes fail rather than broadcast.

This helper compares captures, not models. The experiment must independently
bind the raw observation identity, dtype/layout, checkpoint, preprocessing
and postprocessing revisions using the existing capability and artifact
records. A declared matching ActionSpec is not proof that a robot or simulator
uses those semantics; verify against the native evaluator. At runtime,
`PolicySession` validates each action in a chunk before dispatch using
the configured ActionSpec.

## Stateful and offline evaluation

Declare `ModelCapabilityProfile.state_update_mode` as `stateless`,
`chunk_local`, `prediction` (persistent state advances on prediction calls),
or `observation` (explicit ingest advances persistent state). Omit it for
legacy adapters with unknown semantics. Only the observation mode enables
`ingest_every_step`; the runner rejects contradictory configurations, and
persistent modes cannot use cached execution. The session rejects duplicate
or out-of-order ingests and requires the latest ingested observation instance
for an observation-mode prediction. Adapters must treat observation payloads
as immutable during ingest/predict; equal sequence numbers alone do not prove
that two native payloads are identical.

Use `reva.analysis.parity.probe_recurrent_history` for an observation-ingesting
policy (or pass `state_update_mode="prediction"` for call-driven state): hold the final observation and reset seed constant, change only
earlier observations, and replay both histories to detect reset carryover or
nondeterminism. A repeatable output difference is evidence of history
dependence for that intervention, not proof of internal architecture.
An absent difference does not prove absence of memory.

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
