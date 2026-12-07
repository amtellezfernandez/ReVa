# ReVa

**A Python framework for designing, running and comparing robotics experiments.**

[PyPI](https://pypi.org/project/reva/) · [Examples](examples/) ·
[Documentation](docs/) · [MAAT Institute](https://maatinstitute.com/)

ReVa lets you evaluate robot policies under consistent experimental conditions.
Use your existing models, simulators and benchmarks, define the variables
you want to compare, and obtain reproducible results.

- Compare models or checkpoints on the same tasks and initial conditions.
- Study how inference settings, replanning frequency or execution strategies affect performance.
- Evaluate success alongside latency, resource use and other recorded metrics.
- Integrate existing benchmarks while preserving their native evaluation rules.
- Run larger studies locally or on a cluster, and resume interrupted attempts.

**The research question belongs to you. ReVa handles the evaluation workflow.**

## Get started

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uvx reva
```

This runs one mock episode and saves its results in `runs/smoke/`.
No GPU, model weights or external simulator are needed.

To explore the current source and tutorials:

```bash
git clone https://github.com/maatinstitute/ReVa.git
cd ReVa
uv run examples/01_first_evaluation.py
```

The first tutorial compares two replanning settings on three matched
initial conditions in a small reaching environment. Both settings reach
the target; executing two actions before replanning requires five model
calls rather than nine across the three episodes.

See [all tutorials](examples/README.md) to change the experiment,
compare different policies and scale the study.

## How it works

| You provide | ReVa provides |
| --- | --- |
| Model or policy | A common prediction interface and execution scheduling |
| Simulator or benchmark | Episode execution with the native task and stopping rules |
| Experimental variables and seeds | A validated study plan and matched attempts |
| Native evaluation criteria | Recorded outcomes, timing, comparisons and run verification |

The evaluation loop obtains an observation, requests a prediction, executes
the selected actions and repeats until the benchmark terminates the episode.
ReVa keeps the model and simulator interfaces independent of the study design.

## Design an experiment in Python

For example, compare two policies under two execution settings on the same
three seeds. The study definition is ordinary Python:

```python
from reva import PairedStudy, condition_grid

study = PairedStudy(
    name="policy-comparison",
    task_id="reach-target",
    conditions=condition_grid(
        policy=["fixed-speed", "goal-aware"],
        action_prefix=[1, 2],
        fixed={"denoising_steps": None, "max_episode_steps": 8},
    ),
    seeds=(42, 43, 44),
)

plan = study.freeze()
```

This defines 12 matched attempts for one task. The complete runnable version,
[04_design_a_study.py](examples/04_design_a_study.py), connects the model and
simulator factories, executes this design across two tasks and reports
the outcomes separately.

```bash
uv run examples/04_design_a_study.py
```

Change the models, tasks, settings or seeds to investigate your own question.

## Bring your own model or benchmark

- **Model:** wrap the native prediction function with `CallablePolicyAdapter`.
  Your adapter handles preprocessing, action conversion and supported model controls.
- **Simulator:** supply reset, observation, step, termination and success methods,
  or use an available integration.
- **Benchmark:** retain its native tasks, initial conditions and scoring rules.
  Compare the adapted path with the original evaluator before a large study.

Try a real Gymnasium control benchmark with native score verification:

```bash
uv run --extra gymnasium python examples/05_use_a_benchmark.py
```

See the [model and simulator guide](docs/adapter-authoring.md) and
[benchmark adaptation guide](docs/benchmark-adapter.md).

## Explore ReVa

| Tutorial | Learn |
| --- | --- |
| [01 — First evaluation](examples/README.md#01--run-and-change-an-evaluation) | Run an evaluation and change its settings. |
| [02 — Paired study](examples/README.md#02--freeze-and-resume-a-study) | Plan matching attempts and resume execution. |
| [03 — Compare policies](examples/README.md#03--compare-models) | Connect and compare native models. |
| [04 — Design a study](examples/README.md#04--design-a-multi-variable-experiment) | Vary models, tasks, settings and seeds. |
| [05 — Use a benchmark](examples/README.md#05--use-an-existing-benchmark) | Adapt an existing benchmark and check native outcomes. |

For other workflows, see [advanced examples](examples/advanced/) for
resource checks, robustness, recovery, separate runtimes and transfer,
or [cluster execution](docs/cluster-execution.md) for larger studies.

## Research case studies

[**Refinement vs. Replanning: Inference Compute Allocation in Robot Policies**](examples/refinement_refresh/)
demonstrates paired analysis of retained SmolVLA/LIBERO outcomes. The paper
and verification code are available independently of the general tutorials.

The original simulator runs were produced by the native evaluator. The
example reproduces retained results; it does not rerun the model.

## Contribute

Contributions of model adapters, benchmark integrations, examples and
evaluation tools are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
bash scripts/verify_local_ci.sh
```

ReVa is research-use, source-available software. See [LICENSE](LICENSE)
for the terms. Model weights, simulator assets and physical robot safety
systems remain the responsibility of their respective projects.

## Cite ReVa

If you use ReVa in your research, cite the software using
[**CITATION.cff**](CITATION.cff) or GitHub's **Cite this repository** menu.
Cite the benchmarks, models, simulators and datasets used in your experiments
as well. If you use the [SmolVLA case study](examples/refinement_refresh/),
cite the companion paper using the entry provided there.
