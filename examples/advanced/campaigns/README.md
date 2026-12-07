# Define a study in a file

Start with the [Python paired study](../../02_paired_study.py). You can also describe
the same kinds of settings in a JSON file when distributing a study to other
researchers or workers.

Each file specifies the task, policy, environment, initial seeds and settings.
ReVa validates them and creates a frozen plan before running attempts.

## Try an external-runtime campaign

```bash
uv run reva --campaign-spec examples/advanced/campaigns/external-process.json --execute-registry --output runs/external-process --audit
```

This runs two mock episodes using separate policy and simulator processes.
It requires no model weights. Read the [external runtime explanation](../external_runtime/README.md)
before replacing either process with a real runtime.

The other files are advanced fixtures:

- `trace-policy.json`: replay stored policy outputs for a known observation sequence.
- `mock-robustness.json` and `mock-robustness-interventions.json`: inputs for the mock disturbance comparison.
- `mock-worldepisode.json`: scenario identity and execution metadata.
- `approved-physical-boundary.json`: a disabled physical execution boundary; it does not run hardware.

See [campaign commands](../../../docs/workflows.md#campaign-compilation-and-execution)
for plan compilation, auditing and cluster execution.
