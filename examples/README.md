# Learn ReVa by running an experiment

Learn how to evaluate policies, compare configurations and design controlled
robotics experiments. We use a tiny reaching environment throughout so you
can focus on the experiment design without downloading a model or simulator.

From a ReVa checkout, uv creates the Python environment automatically.

## Learning order

| File | Learn |
| --- | --- |
| [01_first_evaluation.py](01_first_evaluation.py) | Run and change an experiment. |
| [02_paired_study.py](02_paired_study.py) | Freeze, execute and resume the same study. |
| [03_compare_policies.py](03_compare_policies.py) | Connect native models and compare them on matched episodes. |
| [04_design_a_study.py](04_design_a_study.py) | Evaluate multiple models and settings across tasks. |
| [05_use_a_benchmark.py](05_use_a_benchmark.py) | Connect an existing benchmark and check native evaluation parity. |

The shared model and environment are in `_shared/`. Optional integrations
are in [advanced/](advanced/). Published research is available separately.

## 1. Run your first experiment

```bash
uv run examples/01_first_evaluation.py
```

A point on a line moves toward a target. The simulator provides its position
and the target; the policy predicts two moves. ReVa executes either one or two
moves before asking the policy for another prediction.

The program prints:

```text
Actions/call | Successes | Total model calls | Success change vs first
           1 |   3/3     |                 9 | +0.0 pp
           2 |   3/3     |                 5 | +0.0 pp
```

The same three initial positions are used for both settings. Both reach the
target, but executing two moves per call needs fewer predictions. This is a
toy experiment; fewer calls do not by themselves establish lower real hardware
latency or equivalent task success.

## 2. Change the experiment

```bash
uv run examples/01_first_evaluation.py --episodes 12
```

The toy simulator cycles through three starting positions; more episodes
repeat those positions rather than adding new independent tasks.

Or compare either setting alone with `--prefixes 1` or `--prefixes 2`.
Open [01_first_evaluation.py](01_first_evaluation.py) to change experiment settings, or
[_shared/reaching.py](_shared/reaching.py) to change the model, task or initial conditions. The program uses a new output directory if one already
exists, so earlier results are retained.

Read the path printed at the end of the run:

- `comparison.json`: successes compared on matched initial conditions and model call counts.
- `h1/summary.json` and `h2/summary.json`: per-episode success, timing and calls.
- `h1/episodes.jsonl` and `h2/episodes.jsonl`: detailed evaluation events.

Verify the first run's files with `uv run reva verify runs/first-evaluation/h1`.
Use the printed path instead if you reran the example.

## 3. Turn the experiment into a reproducible study

```bash
uv run examples/02_paired_study.py
```

[02_paired_study.py](02_paired_study.py) imports the same simulator and prediction
function. It defines both settings and all three seeds before execution,
then runs the six planned attempts and checks that the results are recorded
and their files are intact. It prints the same success and model-call totals
as the first experiment.

The output is `runs/paired-study/`. Rerunning the command resumes that same
plan; use `--output runs/my-new-study` when changing the design.
The frozen plan records what you intended to run, while the results record
what happened.

## 4. Compare different models

```bash
uv run examples/03_compare_policies.py
```

Two native models predict the same kind of action chunk: one always moves at
a fixed speed, while the other uses the target position. Both face the same
three initial positions and execution settings.

The fixed-speed model succeeds in 2/3 episodes; the goal-aware model succeeds
in 3/3. The printed model-call totals include unsuccessful episodes.
The example also calculates the paired change in model calls. These are toy
outcomes, useful for checking the comparison procedure. For a real experiment,
use the saved episode summaries to compare steps, duration, policy latency,
observation age and available resource measurements alongside success.

Read [_shared/native_models.py](_shared/native_models.py) to see how to wrap
a native prediction method and validate its output. Try your own policy by
replacing one model. For a different task target, run:

```bash
uv run examples/03_compare_policies.py --target 5
```

## 5. Design a larger experiment

```bash
uv run examples/04_design_a_study.py
```

This combines two models, two execution prefixes, two task targets and three
seeds: 24 attempts. Each task has its own frozen plan and results.
The example prints success and model calls for each model and setting, separately
for each task. It does not pool task success or claim generalization.

Edit `MODELS`, `PREFIXES`, `TARGETS` and `SEEDS` at the top of
[04_design_a_study.py](04_design_a_study.py) to ask your own question.
Add new model names and factories in [_shared/native_models.py](_shared/native_models.py).
Use a new `--output` when changing the study design or model implementation;
the same output resumes the existing plan and does not rerun completed attempts.

## 6. Use an existing benchmark

```bash
uv run --extra gymnasium python examples/05_use_a_benchmark.py
```

The same workflow now evaluates two policies on a real Gymnasium control
benchmark, MountainCar-v0. The benchmark keeps its native reward, stopping
rule and goal predicate. The example compares the adapted results with direct
native evaluation on the same seeds.

Read the [benchmark adaptation guide](../docs/benchmark-adapter.md) to apply
the pattern to another robotics benchmark.

## 7. Connect your own robotics stack

Follow the [adapter guide](../docs/adapter-authoring.md) to replace the
shared toy simulator and models with your native interfaces. The same
evaluation and study code can be reused across projects.

## Research case studies

[Refinement vs. Replanning](refinement_refresh/) includes the paper and a
separate command to verify the retained SmolVLA outcomes. It illustrates one
application of ReVa; reading or reproducing it is optional.

## When you need more

These are independent advanced demonstrations, not prerequisites for the tutorial.

| Goal | Example or guide |
| --- | --- |
| Recover an interrupted study | `uv run examples/advanced/run_mock_recovery.py` |
| Run a frozen study with multiple workers | `uv run examples/advanced/run_mock_workers.py` |
| Compare two environments | `uv run examples/advanced/run_mock_transfer.py` |
| Design a disturbance study | [Outcome Recovery](advanced/outcome_recovery/) |
| Connect a model in another Python environment | [External runtime example](advanced/external_runtime/) |
| Check memory and optional simulator runtimes | [Resource preflight](advanced/resource_preflight/) |
| Describe a study in a configuration file | [Campaign examples](advanced/campaigns/) |
| Run on a cluster | [Cluster execution](../docs/cluster-execution.md) |

The [workflow reference](../docs/workflows.md) lists advanced options and
integration fixtures. Mock results teach the APIs; they are not evidence of
a trained robot policy's performance.
