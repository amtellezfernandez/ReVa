# Advanced examples

Choose these examples when you need a specific feature in your own experiment.
They are independent of each other. If you are new to ReVa, use the
[numbered tutorials](../README.md) first.

## Integrate your research stack

| Need | Guide |
| --- | --- |
| Describe and share a study in a file | [Campaigns](campaigns/) |
| Evaluate recorded trajectories without a simulator | [Offline evaluation](offline_eval/) |
| Run models and simulators in separate environments | [External runtimes](external_runtime/) |
| Check memory and simulator performance | [Resource preflight](resource_preflight/) |
| Compare recovery after a controlled disturbance | [Outcome Recovery](outcome_recovery/) |

## Run a demonstration

Run the commands from the repository root. No model weights or GPU are
required for these mock examples.

| What to learn | Command | Result |
| --- | --- | --- |
| Resume interrupted attempts | `uv run examples/advanced/run_mock_recovery.py` | `runs/mock-recovery/recovery-report.json` — recorded, skipped and missing attempts. |
| Execute multiple workers | `uv run examples/advanced/run_mock_workers.py` | `runs/mock-workers/worker-report.json` — planned and committed attempts. |
| Compare two environments | `uv run examples/advanced/run_mock_transfer.py` | `runs/mock-transfer/transfer-report.json` — matched mock outcomes. |
| Plan and record disturbances | `uv run examples/advanced/run_mock_robustness.py` | `runs/mock-robustness/counterfactual-results.jsonl` — synthetic nominal and intervention outcomes. |
| Check benchmark message transport | `uv run examples/advanced/run_robochallenge_mock.py` | Printed transport validation report; no robot execution. |

For a fresh run of the recovery, workers, transfer or robustness example,
pass a new `--output` path. For the workers example, try `--workers 2`.

These examples demonstrate the mechanics of evaluation using fixtures.
Transfer and robustness outcomes here are synthetic, not evidence of real
robot behavior. For a real study, supply qualified model, environment and
scoring interfaces.

## Supporting files

- [traces/](traces/): saved policy outputs for a replay fixture.
- [urdf_studio_so101_cube/](urdf_studio_so101_cube/): inputs to the optional
  [local demo](../../docs/workflows.md#local-demonstration).

See the [workflow reference](../../docs/workflows.md) for advanced command
options and [cluster execution](../../docs/cluster-execution.md) for distributed runs.
