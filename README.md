# ReVa

**Design, run and compare robotics experiments.**

[PyPI](https://pypi.org/project/reva/) · [Tutorials](examples/) ·
[Documentation](docs/) · [MAAT Institute](https://maatinstitute.com/)

## From research question to results

```mermaid
flowchart LR
    M["Models<br/>Checkpoints · Policies"] --> P["Experiment design"]
    B["Benchmarks<br/>Tasks · Environments"] --> P
    C["Variables<br/>Settings · Seeds"] --> P
    P --> R["ReVa<br/>Plan · Run · Resume"]
    R --> O["Compare<br/>Success · Latency · Resources"]
    classDef input stroke:#008577,stroke-width:1.5px
    classDef core fill:#dceefb,stroke:#2274a5,color:#16364d,stroke-width:2px
    class M,B,C input
    class P,R,O core
```

Bring your own model and benchmark. ReVa handles matched attempts,
execution and result recording while preserving native scoring.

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

```mermaid
flowchart LR
    B["Your benchmark<br/>Environment"] -->|"Observation"| M["Your model<br/>Predict actions"]
    M -->|"Action chunk"| R["ReVa<br/>Execution schedule"]
    R -->|"Execute selected actions"| B
    B -->|"Native outcome"| E["Episode results"]
    R -->|"Timing · Calls · Steps"| E
    classDef native stroke:#008577,stroke-width:1.5px
    classDef core fill:#dceefb,stroke:#2274a5,color:#16364d,stroke-width:2px
    class B,M native
    class R,E core
```

[Connect a model](docs/adapter-authoring.md) ·
[Adapt a benchmark](docs/benchmark-adapter.md)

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
