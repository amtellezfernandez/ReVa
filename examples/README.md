# Robotics experiments with ReVa

Learn how to evaluate a policy, compare models, design controlled studies and
connect existing benchmarks. Each tutorial builds on the previous one, but
you can run any of them independently.

Run commands from the ReVa repository root. uv sets up the environment
automatically. Examples 01–04 need no GPU, model weights or external simulator.

## Start here

| Tutorial | What you will learn |
| --- | --- |
| [01 — First evaluation](01_first_evaluation.py) | Change an execution setting and measure its effect. |
| [02 — Paired study](02_paired_study.py) | Plan matched attempts and resume a study. |
| [03 — Compare policies](03_compare_policies.py) | Wrap native models and compare their outcomes. |
| [04 — Design a study](04_design_a_study.py) | Combine models, tasks, settings and seeds. |
| [05 — Use a benchmark](05_use_a_benchmark.py) | Connect an existing benchmark and verify native scoring. |

## 01 · Run and change an evaluation

**Question:** Does executing more actions per prediction reduce the number of
model calls?

```bash
uv run examples/01_first_evaluation.py
```

A point moves toward a target. The policy predicts two moves; ReVa executes
one or two before replanning. Both settings run the same three initial positions.

| Actions before replanning | Successes | Total model calls |
| --- | ---: | ---: |
| 1 | 3/3 | 9 |
| 2 | 3/3 | 5 |

**Change:** try `--episodes 12` or `--prefixes 1`. More episodes repeat the
three initial positions in this toy environment. Change the task or policy
in [the shared model](_shared/reaching.py).

**Results:** `runs/first-evaluation/comparison.json` contains the comparison;
each setting has its own `summary.json` and event records.

## 02 · Freeze and resume a study

**Question:** How do I ensure both settings run the same planned attempts?

```bash
uv run examples/02_paired_study.py
```

ReVa freezes the two settings and three seeds before running. Expect six
recorded attempts, verified files and the same totals as tutorial 01.

**Change:** edit the conditions and seeds in the script. Use a new
`--output runs/my-study` for a changed design or model implementation.
Rerunning the same unchanged plan resumes unfinished attempts.

**Results:** `runs/paired-study/` contains the frozen plan, attempt ledger
and individual run summaries.

## 03 · Compare models

**Question:** Which policy performs better on the same initial conditions?

```bash
uv run examples/03_compare_policies.py
```

Two native models use the same action interface. The fixed-speed model
succeeds in 2/3 episodes; the goal-aware model succeeds in 3/3. ReVa reports
paired success differences and model-call counts, including failed episodes.

**Change:** try `--target 5`, or add a native model in
[_shared/native_models.py](_shared/native_models.py). The adapter handles
native inputs and validates returned actions.

**Results:** `runs/compare-policies/` contains one run directory per model.

## 04 · Design a multi-variable experiment

**Question:** Does a model's performance depend on the task or execution setting?

```bash
uv run examples/04_design_a_study.py
```

Two models × two execution prefixes × two targets × three seeds give 24
attempts. Results are printed separately for each task.

**Change:** edit `MODELS`, `PREFIXES`, `TARGETS` and `SEEDS` at the top
of the script. Add model factories in
[_shared/native_models.py](_shared/native_models.py). Choose a new output
directory when changing the design.

**Results:** `runs/designed-study/` contains a frozen plan and run records
for each task.

## 05 · Use an existing benchmark

**Question:** Can I evaluate my policies with an existing benchmark's own
success and reward definitions?

```bash
uv run --extra gymnasium python examples/05_use_a_benchmark.py
```

This uses Gymnasium's MountainCar-v0 control benchmark. Two policies are
evaluated on three seeds through ReVa and directly through Gymnasium.
Expect agreement in success, steps and accumulated reward for all six cases.

**Change:** replace the model prediction functions. To use another benchmark,
adapt its native observations, actions, scoring and stopping rules using the
[benchmark guide](../docs/benchmark-adapter.md).

**Results:** `runs/benchmark/benchmark.json` records native scores and
benchmark version; the individual model directories retain ReVa's run evidence.

## Read your results

The basic run directories contain:

| File | Use |
| --- | --- |
| `summary.json` | Success, steps, model calls, timing and available resource metrics for each episode. |
| `episodes.jsonl` | Detailed evaluation events. |
| `manifest.json` | Recorded evaluation configuration. |

For example, verify the first run with
`uv run reva --verify-artifact runs/first-evaluation/h1`. Use the actual path printed
by the script if it created a new directory. Tutorials 01, 03 and 05 preserve
existing runs by adding a timestamp to a reused output path.

For campaign files and the difference between audit and benchmark validation,
see [Read and verify results](../docs/results.md).

These small examples teach the evaluation procedure; they do not establish
model quality, equivalence or generalization for real robots.

## Use ReVa in your project

- [Connect a model and simulator](../docs/adapter-authoring.md).
- [Integrate an existing benchmark](../docs/benchmark-adapter.md).
- [Advanced examples](advanced/) — external runtimes, resource checks, robustness,
  recovery, multiple workers and transfer.
- [Cluster execution](../docs/cluster-execution.md).

The [shared tutorial code](_shared/) is editable. Replace the toy environment
or native model with your own while retaining the evaluation and comparison code.

## Optional research case study

[Refinement vs. Replanning](refinement_refresh/) contains the published study
materials and a command to verify retained SmolVLA outcomes. It is an
application of ReVa's analysis tools, separate from the tutorials.
