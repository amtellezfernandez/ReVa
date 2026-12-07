# Share an experiment as a configuration file

Use a configuration file when a study needs to be reviewed, repeated or
distributed to other researchers. The [Python paired study](../../02_paired_study.py)
is the simpler starting point for writing experiments.

## Run

```bash
uv run reva --campaign-spec examples/advanced/campaigns/mock-worldepisode.json --execute-mock --output runs/mock-worldepisode --plan-output runs/mock-worldepisode-plan.json --audit
```

This freezes two settings and two seeds, runs four mock attempts and audits
their records. It needs no external runtime.

## Change

Each configuration describes a study:

| Section | What to specify |
| --- | --- |
| `task` | Benchmark task and revision. |
| `model` | Model adapter and configuration. |
| `environments` | Simulator or evaluation environments. |
| `evaluation` | Settings, seeds and repetitions. |

Use a new output path after changing a study or model. To freeze a plan
without running it, omit `--execute-mock` and `--audit`.

## Results

The command writes a frozen plan and records the attempts under
`runs/mock-worldepisode/`. Individual attempts retain their manifest,
episode events and summary.

## Other configurations

| File | Purpose |
| --- | --- |
| [external-process.json](external-process.json) | Run separate model and simulator processes; see [external runtime guide](../external_runtime/). |
| [trace-policy.json](trace-policy.json) | Replay a saved prediction trace. |
| [mock-robustness.json](mock-robustness.json) | Plan a mock disturbance study with [its intervention definitions](mock-robustness-interventions.json). |
| [approved-physical-boundary.json](approved-physical-boundary.json) | Illustrate a disabled physical environment. It does not authorize or run hardware. |

See [campaign commands](../../../docs/workflows.md#campaign-compilation-and-execution)
for other execution modes.
