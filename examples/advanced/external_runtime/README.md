# Connect an independent model runtime

Use this pattern if your model and simulator require separate Python
environments. If they can run together, use the simpler
[Python adapter](../../../docs/adapter-authoring.md).

## Run

```bash
uv run reva --campaign-spec examples/advanced/campaigns/external-process.json --execute-registry --output runs/external-process --plan-output runs/external-process-plan.json --audit
```

This runs two mock episodes. ReVa starts a separate model process and a
simulator process, sends observations to the model, receives actions and
records the evaluation.

Expect two completed attempts and verified evidence. No checkpoint is
downloaded; the model and environment are fixtures.

## Change

| File | What to adapt |
| --- | --- |
| [mock_policy.py](mock_policy.py) | Load your model once, reset it for each episode, and return its action chunks. |
| [mock_simulator.py](mock_simulator.py) | Reset and step your environment using the native observation, action, success and termination rules. |
| [external-process.json](../campaigns/external-process.json) | Select the commands and Python environments that own each runtime. |

The [SmolVLA runtime example](lerobot_smolvla_policy.py) shows checkpoint
loading in a separate LeRobot environment. It requires an existing checkpoint
and native preprocessing; it is not a complete LIBERO evaluation.

## Results

`runs/external-process/` contains the frozen campaign, attempt records
and individual evaluation results. Use a new output path after changing
the model or benchmark.

See [runtime integration](../../../docs/workflows.md#cross-backend-and-external-runtimes),
[benchmark adaptation](../../../docs/benchmark-adapter.md) and
[image transport](../../../docs/visual-vla-transport.md).
