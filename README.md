# ReVa

**Modular evaluation infrastructure for embodied AI.**

[PyPI](https://pypi.org/project/reva/) · [Tutorials](examples/) ·
[Documentation](docs/) · [MAAT Institute](https://maatinstitute.com/)

## Plug in your models and build your benchmarks

![ReVa modular workflow: connect models, build benchmarks, design experiments, and compare results](docs/assets/reva-workflow.svg)

Reuse an existing benchmark or design your own tasks and scoring. Connect native
models through adapters; ReVa handles planning, execution and comparison.

## Try it

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uvx reva
```

One mock episode. No GPU or model download. Results in `runs/smoke/`.

For the latest tutorials:

```bash
git clone https://github.com/maatinstitute/ReVa.git
cd ReVa
uv run examples/01_first_evaluation.py
```

## How evaluation works

![Closed-loop evaluation: benchmark observations, model predictions, scheduled execution and results](docs/assets/reva-evaluation.svg)

[Connect a model](docs/adapter-authoring.md) ·
[Build or adapt a benchmark](docs/benchmark-adapter.md)

## Learn by doing

| Tutorial | What you learn |
| --- | --- |
| [01 · First evaluation](examples/README.md#01--run-and-change-an-evaluation) | Run and change an experiment |
| [02 · Paired study](examples/README.md#02--freeze-and-resume-a-study) | Match initial conditions and resume |
| [03 · Compare policies](examples/README.md#03--compare-models) | Evaluate different models |
| [04 · Design a study](examples/README.md#04--design-a-multi-variable-experiment) | Vary models, tasks, settings and seeds |
| [05 · Use a benchmark](examples/README.md#05--use-an-existing-benchmark) | Preserve native scoring and validate the integration |

**Try a real control benchmark:**

```bash
uv run --extra gymnasium python examples/05_use_a_benchmark.py
```

[More examples](examples/advanced/) · [Cluster execution](docs/cluster-execution.md)
· [Getting started guide](docs/README.md)

## Research

[Refinement vs. Replanning: Inference Compute Allocation in Robot Policies](examples/refinement_refresh/)
— a case study using retained SmolVLA/LIBERO outcomes.

## Contribute and cite

[Contributing](CONTRIBUTING.md) · [Research-use license](LICENSE) ·
[**Cite ReVa**](CITATION.cff)

Cite the models, benchmarks, simulators and datasets used in your study.
If you use the SmolVLA case study, cite its companion paper as well.
