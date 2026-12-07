# Examples

Run these commands from the repository root. uv creates the environment automatically.

## Start here

```bash
uv run python examples/first_evaluation.py
```

This compares one versus two actions per model call using three mock episodes
per setting. It prints successes and total model calls and saves each setting's
results in `runs/first-evaluation/`. It needs no model or GPU.

## Research examples

| Example | What you can learn |
| --- | --- |
| [Refinement vs. Replanning](refinement_refresh/) | Recalculate the paper's SmolVLA success counts from retained outcomes; no simulation needed. |
| [Outcome Recovery](outcome_recovery/) | Design paired nominal and perturbed episodes; actual execution requires your native evaluator. |

## Advanced examples

| Example | Purpose |
| --- | --- |
| [Campaign configurations](campaigns/) | Define larger evaluations and matched conditions. |
| [External runtime](external_runtime/) | Connect models or simulators in separate Python environments. |
| [Resource preflight](resource_preflight/) | Measure local hardware and optional simulator/runtime behavior. |
| [Mock transfer](run_mock_transfer.py) | Learn how to compare execution environments with synthetic data. |
| [Mock robustness](run_mock_robustness.py) | Explore robustness report generation using fixtures. |
| [Mock recovery](run_mock_recovery.py) | Explore campaign recovery using fixtures. |
| [Mock workers](run_mock_workers.py) | Explore distributed execution using fixtures. |

The mock examples teach ReVa's APIs. They do not establish performance of a
trained robot policy. For full command options, see the
[workflow reference](../docs/workflows.md).
