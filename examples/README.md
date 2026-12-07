# Learn ReVa by running an experiment

**Research question:** How often should a policy generate a new action chunk?

We use a small reaching task, then show how the same question was investigated
with SmolVLA in the companion paper. Start with no external model or simulator.

From a ReVa checkout, uv creates the Python environment automatically.

## 1. Run your first experiment

```bash
uv run examples/first_evaluation.py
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
uv run examples/first_evaluation.py --episodes 12
```

The toy simulator cycles through three starting positions; more episodes
repeat those positions rather than adding new independent tasks.

Or compare either setting alone with `--prefixes 1` or `--prefixes 2`.
Open [first_evaluation.py](first_evaluation.py) to change the model, task or
initial conditions. The program uses a new output directory if one already
exists, so earlier results are retained.

Read the path printed at the end of the run:

- `comparison.json`: successes compared on matched initial conditions and model call counts.
- `h1/summary.json` and `h2/summary.json`: per-episode success, timing and calls.
- `h1/episodes.jsonl` and `h2/episodes.jsonl`: detailed evaluation events.

Verify the first run's files with `uv run reva verify runs/first-evaluation/h1`.
Use the printed path instead if you reran the example.

## 3. Turn the experiment into a reproducible study

```bash
uv run examples/paired_study.py
```

[paired_study.py](paired_study.py) imports the same simulator and prediction
function. It defines both settings and all three seeds before execution,
then runs the six planned attempts and checks that the results are recorded
and their files are intact. It prints the same success and model-call totals
as the first experiment.

The output is `runs/paired-study/`. Rerunning the command resumes that same
plan; use `--output runs/my-new-study` when changing the design.
The frozen plan records what you intended to run, while the results record
what happened.

## 4. See how this becomes real research

The [Refinement vs. Replanning paper](refinement_refresh/) evaluates the same
replanning question with a frozen SmolVLA policy. It also varies the amount
of computation inside each prediction (denoising steps).

```bash
uv run examples/refinement_refresh/verify.py
```

This analyses retained benchmark outcomes instead of running the model.
The paper holds the task and initial conditions matched, compares success
alongside compute, and separates preplanned comparisons from later analyses.
The paper's main comparison changes denoising while holding the execution
prefix fixed, so it addresses a different control than the toy experiment.

## 5. Replace the toy model and environment with yours

Follow the [adapter guide](../docs/adapter-authoring.md). Replace the
prediction function and simulator methods in the first example. Once native
outputs and resets agree, move the same adapters into the paired study.

## When you need more

These are independent advanced demonstrations, not prerequisites for the tutorial.

| Goal | Example or guide |
| --- | --- |
| Recover an interrupted study | `uv run examples/run_mock_recovery.py` |
| Run a frozen study with multiple workers | `uv run examples/run_mock_workers.py` |
| Compare two environments | `uv run examples/run_mock_transfer.py` |
| Design a disturbance study | [Outcome Recovery](outcome_recovery/) |
| Connect a model in another Python environment | [External runtime example](external_runtime/) |
| Check memory and optional simulator runtimes | [Resource preflight](resource_preflight/) |
| Describe a study in a configuration file | [Campaign examples](campaigns/) |
| Run on a cluster | [Cluster execution](../docs/cluster-execution.md) |

The [workflow reference](../docs/workflows.md) lists advanced options and
integration fixtures. Mock results teach the APIs; they are not evidence of
a trained robot policy's performance.
