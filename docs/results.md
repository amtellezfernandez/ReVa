# Read and verify results

## Find your results

Use the output path the example prints. For example, the
[first evaluation](../examples/README.md#01--run-and-change-an-evaluation)
writes `runs/first-evaluation/` on its first run.

| Question | File |
| --- | --- |
| How did the settings compare? | `comparison.json` in the first tutorial. |
| Did an episode succeed, and how many steps or calls did it take? | `h1/summary.json` or `h2/summary.json`. |
| What did ReVa do during the episode? | `episodes.jsonl` in that run directory. |
| What settings and runtime were recorded? | `manifest.json` in that run directory. |

For a paired campaign, `campaign-plan.json` lists the scheduled attempts.
`attempt-results.jsonl` records their status and links to individual
summaries. Use the same task and initial conditions when comparing settings.
Keep task failures separate from attempts that errored or never ran.

## Verify a run

For the first tutorial, verify one setting's files:

```bash
uv run reva --verify-artifact runs/first-evaluation/h1
```

Replace the path if the script created a timestamped output directory.
A successful check reports `"valid": true`. Verification checks evidence
integrity; it does not rerun the model or validate the benchmark's scoring.

## Audit a campaign

After running `uv run examples/02_paired_study.py`, use:

```bash
uv run reva --audit-output runs/paired-study
```

Check whether all attempts were recorded and their evidence verified.
An audit can verify the files while still finding insufficient evidence for
a research claim. For an adapted benchmark, check
[native outcomes](benchmark-adapter.md#verify-against-the-native-evaluator)
separately before scaling up.
