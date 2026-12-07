# Build or adapt a benchmark

A benchmark defines the tasks, initial conditions, allowed actions, stopping
rules and score. You can use ReVa to run different policies and experimental
settings around that benchmark without rewriting its environment or evaluator.

## Run a benchmark first

```bash
uv run --extra gymnasium python examples/05_use_a_benchmark.py
```

This uses Gymnasium's native MountainCar-v0 control benchmark. Two simple
policies run on the same three seeds. The native environment defines success
and returns the reward; reaching the time limit alone is not success.

The example also runs each policy directly through Gymnasium, comparing
success, steps and accumulated reward against the adapted runs. It saves
native scores in `runs/benchmark/benchmark.json` alongside ReVa's normal
episode summaries. Expect native and ReVa outcomes, steps and returns to
agree for all six episodes. The comparison is an integration check; it does
not establish performance on robot manipulation or a leaderboard.

## Map your benchmark’s interface

Before changing a benchmark, run its own evaluation example and find:

| Look for | ReVa needs |
| --- | --- |
| Task or scenario ID and benchmark version | A stable experiment/task identity. |
| Reset and initial-state selection | The same initial conditions for each policy. |
| Observation and action format | The native model adapter and action validation. |
| Native environment step | Execution of exactly one action. |
| Success, reward and termination | The benchmark's own outcome and stopping rules. |
| Official aggregation | The benchmark's own score or reporting procedure. |

Do not assume a reward, a terminal flag or the absence of an error means
success. A benchmark may use continuous scores or multiple success predicates.

## Wrap the environment and model

If the benchmark already exposes Gymnasium's interface, use the existing
`GymnasiumSimulator` adapter. In MountainCar, the environment's termination
predicate is the goal:

```python
from reva.integrations import GymnasiumSimulator

simulator = GymnasiumSimulator(
    env_id="MountainCar-v0",
    success_fn=lambda observation, reward, terminated, truncated, info: terminated,
)
```

That success function is specific to MountainCar. For another benchmark,
consult its own evaluator and supply the corresponding success function.

For a custom interface (for example a manipulation benchmark), implement
the six methods in the [simulator adapter guide](adapter-authoring.md).
They should delegate reset, observation, action dispatch, termination and
success to the benchmark. The policy adapter handles the model-specific
input/output transformations.

When using the framework with a benchmark that requires a language
instruction, camera views, an initial-state file, or controller state,
preserve those native inputs. A seed alone may not identify the initial
configuration.

## Verify against the native evaluator

Use a few identical task/initial-state identities on both the stock native
evaluator and your ReVa adapter. Compare reset observations, model outputs,
actions, stopping behavior and official outcomes, including failures and
timeouts. Record the benchmark version, asset revision and model checkpoint.

The example performs outcome, step-count and return checks for its deterministic
policies. For learned policies also check stochastic state, image and action
transforms, and the full action sequence before claiming parity.

For benchmarks whose official evaluation cannot be expressed as a binary
success flag, retain the native scores and aggregation separately. ReVa's
binary success statistics must not be presented as the official score.

## Build your own benchmark

Start with [the multi-task study](../examples/04_design_a_study.py). Its
[reaching environment](../examples/_shared/reaching.py) defines custom tasks,
initial states, allowed actions and success. To build your own benchmark:

1. Define tasks and initial-state identities with a consistent reset procedure.
2. Define the observation, action interface, stopping rules and metrics.
3. Implement or reuse the environment and expose it through the simulator adapter.
4. Freeze the task, model and setting comparisons before execution.

Keep each task's native scoring logic in the benchmark. ReVa runs the policy
against that interface and records the evaluation evidence.

## Design your study

Once the integration agrees with the native path, reuse the same policy and
simulator factories in [the multi-task study](../examples/04_design_a_study.py).
Choose the tasks and initial conditions, model settings and metrics you want
to compare. Freeze the design, run it, and keep the benchmark's native
outcomes alongside ReVa's timing and execution evidence.

For a benchmark requiring a separate runtime, see the
[external-runtime example](../examples/advanced/external_runtime/).
The [SmolVLA/LIBERO case study](../examples/refinement_refresh/) contains
retained benchmark outcomes, not a ready-to-run LIBERO adapter.
