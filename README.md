# ReVa

**Design, run and compare robotics experiments.**

ReVa helps researchers answer questions such as:

- How do two robot policies compare on the same tasks?
- How does performance change across environments and execution settings?
- How often should a robot policy generate a new action sequence?
- Does additional inference computation improve task success?
- How do changes affect latency, observation age and resource use?

Bring your own model and simulator. ReVa runs the evaluation, records results
and helps compare settings. Your simulator or benchmark defines task success.

## Try it in a minute

With [uv](https://docs.astral.sh/uv/) installed, run:

```bash
uvx reva
```

This runs one small mock episode, without installing ReVa globally. No GPU, model download or simulator
installation is required. Results are saved in `runs/smoke`; open
`summary.json` there to see successes, policy calls and timing.
The mock checks the evaluation workflow, not robot performance.
To verify the saved files, run `uvx reva --verify-artifact runs/smoke`.

## Run your first comparison

For the latest source code and examples (uv installs the dependencies automatically):

```bash
git clone https://github.com/maatinstitute/ReVa.git
cd ReVa
uv run examples/01_first_evaluation.py
```

The example moves a simulated point toward a target on a line. It runs three
matched initial conditions with two replanning settings:

| Actions executed before replanning | Successful episodes | Policy calls (total) |
| --- | --- | --- |
| 1 | 3/3 | 9 |
| 2 | 3/3 | 5 |

This illustrates how changing the number of actions executed per prediction
can change the number of model calls. Real policies may also change success
and latency. Change the episode count with
`uv run examples/01_first_evaluation.py --episodes 12`.

**Next:** follow the [experiment tutorial](examples/README.md) to inspect
results, compare different models, and design a study across tasks.

## Use your own model

A model adapter can be a single Python function:

```python
import reva as rv

def predict(payload, denoising_steps, seed):
    distance = payload["target"] - payload["position"]
    return [min(1, max(0, distance - i)) for i in range(2)]

policy = rv.CallablePolicyAdapter(predict, policy_id="line-policy")
```

This is the prediction function from the reaching example. The function
receives an observation and returns the actions your simulator
can execute. ReVa decides when to request another prediction. A model without
adjustable denoising uses `RunConfig(denoising_steps=None)`.

See [write a model adapter](docs/adapter-authoring.md) for reset behavior,
supported controls and action validation.

## Where to start

| I want to… | Read or run |
| --- | --- |
| Understand the evaluation loop | [Getting started](docs/README.md) |
| Run a complete Python example | [First evaluation](examples/01_first_evaluation.py) |
| Connect my model | [Model adapter guide](docs/adapter-authoring.md) |
| Connect an existing benchmark | [Benchmark adapter guide](docs/benchmark-adapter.md) |
| Compare models | [03 — Compare policies](examples/03_compare_policies.py) |
| Design an experiment across tasks and settings | [04 — Design a study](examples/04_design_a_study.py) |
| Explore published research | [SmolVLA case study](examples/refinement_refresh/) |
| Explore more studies | [Example catalogue](examples/README.md) |
| Run on a cluster | [Cluster execution](docs/cluster-execution.md) |
| Check available runtimes | `uv run reva readiness` |
| Find advanced commands | [Workflow reference](docs/workflows.md) |

ReVa is a research-use, source-available library. Model weights, simulator
assets and physical robot safety systems are supplied separately.

## Contribute

```bash
bash scripts/verify_local_ci.sh
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [architecture guide](docs/architecture.md).

## Citation

If ReVa supports your research, cite the version you used through
GitHub's **Cite this repository** menu or [`CITATION.cff`](CITATION.cff). Also
cite the benchmark, simulator, policy, and datasets that supply the scientific
semantics of the evaluation.

```bibtex
@software{reva_2026,
  author  = {Tellez Fernandez, Alba Maria},
  title   = {ReVa: Evidence-aware evaluation infrastructure for embodied AI},
  year    = {2026},
  version = {0.1.1},
  url     = {https://github.com/maatinstitute/ReVa}
}
```

ReVa includes utilities for reproducing the joint generation-effort and
execution-prefix evaluation used in the companion paper, while keeping model
and simulator outcome authority external. If you use that study design, its
paired outcomes, or the `refinement_refresh` worked example, cite both ReVa and
the paper using the ready-to-copy entries in the
[worked example](examples/refinement_refresh/).
