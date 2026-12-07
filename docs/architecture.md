# ReVa architecture

ReVa owns measurement and provenance, not robot authority.

```text
policy adapter -> temporal scheduler -> simulator adapter
                       |
                       +-> evidence recorder -> manifest + JSONL + summary
```

`Policy` and `Simulator` are the stable contracts. The scheduler records
observation age, policy latency, action execution intervals, action prefix, and
termination state. The current RoboChallenge boundary is observe-only and
transport-testable; it translates canonical public messages while leaving
safety checks, emergency stops, execution, and official scoring on the platform
side.

Independent model runtimes may use the built-in `external_command` adapter. It
invokes a supplied executable without a shell, sends a versioned JSON request
for each inference, and accepts only a JSON action-chunk response. This is a
process boundary, not a claim that ReVa owns the model runtime.

`ModelCapabilityProfile` is the single model-facing descriptor. In addition to
runtime controls and timing signals, it can record versioned observation and
action specification identifiers, maximum chunk length, seed support, and
checkpoint, preprocessing, and postprocessing digests. These fields identify
semantic compatibility and provenance; they do not move model-specific
preprocessing or action conversion into ReVa. A model runtime remains
responsible for those transformations, while the scheduler validates the
resulting `ActionChunk` against the declared contract.

The simulator registry provides a corresponding persistent JSON-line bridge
with `reset`, `observe`, `step`, and `close` operations. The external process
retains physics and safety authority; ReVa records the resulting
observations, actions, timing, and evidence.

The evidence schema is intentionally JSON-compatible and does not persist raw
images by default. Checkpoint paths and private environment values must be
represented by identifiers or digests, not copied into artifacts.

Trajectory comparison is available through `reva.trajectory`. It uses
the same time-alignment and first-split approach as the existing URDF Studio
rollout analysis, while remaining independent of Pydantic and the web backend.

## Semantic and campaign boundaries

`reva.conformance` provides a deliberately narrow adapter boundary for
WorldEpisode-like observations, action representations, clock capability
declarations, and scenario contracts. It reports missing or unverifiable
metadata instead of fabricating full world-revision conformance.

`reva.campaigns` freezes the evaluation matrix before execution. A plan
separates `scenario_id`, `pair_id`, `condition_id`, and `attempt_id`; its digest
is carried into an append-only attempt ledger. Interrupted campaigns therefore
retain prior results and expose missing attempts without silently reassigning a
result to another condition.

`reva.scenarios` represents a portable task pack by its task revision,
asset SHA-256 digests, initial-condition digest, and success-criterion version.
Campaign pair identities include the pack digest when supplied, so equal task
names do not imply equivalent evaluation worlds.

`CampaignExecutor` is the execution boundary for frozen plans. It creates one
evidence directory per attempt, commits only planned identities to the ledger,
and resumes by skipping already committed attempts. A partial directory without
a completed summary is surfaced as recovery-required rather than retried as a
new statistical sample.

The shared SDK also exposes lifecycle and replay-timing checks, embodiment
signal mappings, score-coverage audits, and conservative missing-outcome
bounds. These are analysis and conformance primitives: they do not replace a
simulator, official scorer, robot driver, or WorldEpisode implementation.

Counterfactual cells can pair a nominal attempt with an intervention branch at
the same transition index and `pair_id`. Deadline audits and critical-event
bookmarks make incomplete execution, timing misses, stale observations, and
unverified execution timestamps explicit without inferring unavailable facts.

Capability profiles, resource audits, transfer-gap estimates, and claim
validation keep the interpretation layer separate from raw outcomes. A
simulation result cannot become a real-world-transfer claim without physical
evidence and a declared transfer protocol; unsupported prerequisites are
reported rather than inferred.

Distributed workers use exclusive attempt leases and durable ledger commits.
The policy parity harness compares canonical action-chunk digests across a
reference and instrumented adapter. The RoboChallenge integration is
observe-only: it validates opaque message digests and records acknowledgments.
The JSONL audit CLI and `examples/advanced/external_runtime/robochallenge_mock.py`
exercise the message boundary without pretending to provide physics, safety,
or official scoring. Those authorities remain external.

The WorldEpisode integration is an adapter boundary: if the reference
validator is installed, ReVa delegates to it; otherwise it returns a
clearly labeled minimal-profile result rather than claiming full WorldEpisode
conformance. Replay timing includes a sourced zero-order-hold fixture based on
the upstream adapter-conformance cases, with no claim of contact-rich physics
coverage.
`CampaignExecutor` acquires and releases those leases around each attempt;
workers report leased-out and explicitly cancelled attempts separately from
completed and missing ones.

Paired summaries retain matched-unit counts, success gaps, numeric deltas, and
standard errors. `reva.reporting` writes a dependency-free JSON-shaped
report and escaped offline HTML, suitable for artifact bundles and CI review.

Simulator implementations register an `AdapterDescriptor`. Optional simulator
dependencies are probed only when readiness is requested; the mock adapter
therefore remains usable in a clean Python environment.

Descriptors also expose explicit `BackendCapabilities`. Campaign tooling can
require properties such as `owns_physics`, `closed_loop`, or
`owns_official_scoring` before construction. This prevents a replay or mock
facade from being silently used as evidence-bearing simulator authority. A
MuJoCo, Genesis, Isaac Lab, or robot adapter may register through the
`reva.simulators` entry-point group when its pinned runtime is supplied;
the core package does not install or pretend to provide those runtimes.

## Replay boundary

`reva.replay` accepts the `robot_joints` NDJSON stream emitted by URDF
Studio-style episode traces. It exposes that sequence through the same `Policy`
contract as a live VLA. `ReplaySimulator` is deliberately a validation facade,
not a physics engine; the next production adapter should implement the same
contract for MuJoCo, Genesis, or RoboChallenge's approved simulator.

## Closed-loop seed and session boundaries

Campaign attempts pass the frozen task seed to the simulator and the frozen
policy seed to the policy reset. Standalone runs can set `RunConfig.policy_seed`;
when omitted, both streams use the base run seed. Both standalone seed streams
advance with the episode index. In a campaign, repeating a task can hold its
initial-state seed constant while varying the policy seed.

Run manifests record both bases. For historical manifests without a policy
seed, ReVa interprets the task seed as the policy seed. Resumption and audit
reject attempts where this differs from the frozen assignment. Preserve those
runs for diagnosis and use a new campaign directory to rerun the design.

Generic caching requires an explicit `supports_cached_predictions` declaration.
Only enable it if predictions and their side effects are safe to reuse for an
identical observation. For in-process asynchronous predictions, a timeout
rejects the action immediately, but session teardown waits for the worker
before resetting or closing the policy. Python cannot forcibly cancel a
running thread; use a process boundary for runtimes that require hard cancellation.

For a model comparison, put a portable `model_reference` with a
`sha256:<digest>` checkpoint inside each condition. The attempt manifest
records this reference instead of the campaign-wide default. If a Python
adapter exposes its `loaded_checkpoint_path`, ReVa compares that file's digest
with the pin and rejects a mismatch before evaluation. The path is not copied
into the evidence. A matching digest verifies the reported file, not how the
adapter loaded or transformed its contents. Without a local file, the pin is
recorded as declared provenance.

## Native execution without episodes

Set a versioned `execution.protocol_id` in the frozen specification and pass
an implementation of `reva.protocols.EvaluationProtocol` to
`CampaignExecutor(evaluation_protocol=...)`. The existing closed-loop runner
remains the default. A native protocol validates and runs an attempt using
its own data and model interfaces. It returns a `ProtocolResult` with a
native output kind and metrics. It can leave task outcome unset for feature
extraction, offline losses and inference measurements.

The executor still owns leases, resumption, receipts and evidence manifests.
Protocol callbacks may write non-reserved regular files in the attempt root;
ReVa binds them into the artifact manifest. A completed protocol attempt
does not by itself establish scientific validity. Its evidence records
assigned seeds; the protocol is responsible for applying them and recording
any native randomness policy. Use independent executor instances for
parallel native evaluations. Interrupted native attempts are retried only
when the protocol explicitly declares `supports_interrupted_retry`.

## Independent observation updates

An adapter that already separates recurrent state updates from prediction
can implement `ObservationIngestingPolicy.ingest(observation)`. Set
`ingest_every_step=True` in the run configuration or campaign condition to
ingest the reset observation and each subsequent nonterminal observation
while actions can still be dispatched. Updates run even between two actions
from the same chunk. Predictions must not ingest that same observation
again. This mode requires fresh observations and disallows generic caching.
State updates are recorded separately using host time, not device-completion
latency. Only enable the mode after checking the native policy's cadence.

For native protocols, `condition.input_artifacts` records portable artifact
IDs, types, SHA-256 digests and optional producer/dependency IDs. Workers
provide local files with `input_resolver(attempt)`; verified paths are passed
through `AttemptContext.inputs` and kept out of the evidence. ReVa checks the
frozen bytes before and after the protocol runs. This checks file identity,
not how a native runtime used the file or whether it contains valid data.

Use `audit_grouped_split` with the study's independent unit (for example
trajectory ID) to check for overlap between declared partitions. Use
`measure_native_latency` to distinguish load, state update, forward and
end-to-end samples with explicit warm-up and synchronization boundaries.
It reports time per invocation; amortization per executed action requires
separate execution evidence. Historical dataset readers retain their original
study-specific validation under the research namespace.


Conditions can declare an ordered `experimental_units` path using
`{"level": "...", "id": "..."}` entries. For example, identify a teacher,
training replicate and resulting checkpoint above the task-seed attempts.
The plan and manifests preserve these identities; ReVa does not infer a
statistical unit or treat all episodes as independent.
