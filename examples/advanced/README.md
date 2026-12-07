# Advanced examples

These examples are optional. Start with the three [numbered tutorials](../README.md)
before choosing the integration that fits your study.

| Need | Example |
| --- | --- |
| Describe a study in a file | [Campaigns](campaigns/) |
| Separate model and simulator environments | [External runtimes](external_runtime/) |
| Check hardware capacity | [Resource preflight](resource_preflight/) |
| Design matched disturbances | [Outcome Recovery](outcome_recovery/) |
| Resume interrupted attempts | `uv run examples/advanced/run_mock_recovery.py` |
| Execute multiple workers | `uv run examples/advanced/run_mock_workers.py` |
| Compare two environments | `uv run examples/advanced/run_mock_transfer.py` |
| Test disturbance accounting | `uv run examples/advanced/run_mock_robustness.py` |
| Test benchmark message transport | `uv run examples/advanced/run_robochallenge_mock.py` |

The `traces/` and `urdf_studio_so101_cube/` directories contain inputs used
by these integrations and the [local demo](../../docs/workflows.md#local-demonstration).
They are not standalone tutorials.
