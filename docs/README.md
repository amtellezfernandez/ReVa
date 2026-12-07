# ReVa documentation

Run source examples from the repository root with [uv](https://docs.astral.sh/uv/)
installed. uv sets up the environment automatically.

```bash
uv run examples/01_first_evaluation.py
```

![Swap models or plug in a benchmark](assets/reva-workflow.svg)

The shortest path is: run the toy example, replace the policy adapter, then
replace the simulator adapter if you have your own benchmark. You do not need
to learn the campaign CLI first.

## What do you want to do?

| Task | Start here |
| --- | --- |
| Change a setting and compare results | [First evaluation](../examples/README.md#01--run-and-change-an-evaluation) |
| Use my own policy or simulator | [Connect a model](adapter-authoring.md) |
| Bring an existing benchmark or build one | [Build or adapt a benchmark](benchmark-adapter.md) |
| Define tasks, models and seeds for a study | [Design a study](../examples/README.md#04--design-a-multi-variable-experiment) |
| Validate native execution before a study | [Native qualification](native-qualification.md) |
| Find and check the files from a run | [Read and verify results](results.md) |
| Run a model in a separate environment | [External runtimes](../examples/advanced/external_runtime/) |
| Check memory or run on a cluster | [Resource checks](resource-preflight.md) · [Cluster execution](cluster-execution.md) |

The first example uses three fixed starting positions and no model download or
GPU. Its purpose is to show the wiring, not to make a scientific claim.

## Reference

- [Command reference](workflows.md) and [advanced examples](../examples/advanced/)
- [Architecture](architecture.md) and [research applications](research-applications.md)
- [Image transport](visual-vla-transport.md) and [source attribution](source-attribution.md)
