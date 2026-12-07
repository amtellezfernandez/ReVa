# Refinement vs. Replanning: Inference Compute Allocation in Robot Policies

**Research case study.** This example verifies retained outcomes from a
SmolVLA/LIBERO study of inference compute allocation. It is optional;
start with the [general tutorials](../README.md) to learn ReVa.

[Read the paper](paper.pdf) · [Alba María Téllez Fernández](https://amtellezfernandez.com/)
· [MAAT Institute](https://maatinstitute.com/)

Accepted at *Post-Training Adaptation of Robot Foundation Models*, a NeurIPS
2026 workshop.

## Run

```bash
uv run python examples/refinement_refresh/verify.py
```

No model weights or simulator are required. Add `--json` to obtain the
full structured report. The script reanalyses historical records; it does not
execute new episodes.

## What the study compares

| Control | Meaning |
| --- | --- |
| `d` | Number of denoising steps per prediction. |
| `h` | Number of actions executed before replanning. |
| `K = 50` | Fixed predicted chunk length. |

A different model may expose other controls. Use the [model comparison](../03_compare_policies.py)
and [study design](../04_design_a_study.py) tutorials to design your own
experiments.

## Results

The verification reconstructs 1,120 held-out attempts, 171,805 recorded
actions and the seven setting totals. At fixed `h=2`, the primary comparison
is 139/160 successes for `d=2` versus 122/160 for `d=5`: +10.625 percentage
points, with 24 paired wins, seven losses and 129 ties.

The paper's task-conditional bootstrap interval [4.375, 16.875] percentage
points is retained separately from ReVa's discordance interval. They use
different uncertainty constructions. The later prefix comparisons are
descriptive and do not establish equivalence.

## Included materials

| File | Contents |
| --- | --- |
| [paper.pdf](paper.pdf) | Study methods, results and limitations. |
| [confirmation_outcomes.jsonl](confirmation_outcomes.jsonl) | Compact canonical episode outcomes. |
| [expected_summary.json](expected_summary.json) | Published totals and source archive/member identities (SHA-256). |
| [verify.py](verify.py) | Reconstruct setting totals and paired comparisons. |

The original episodes came from the pinned native LeRobot/LIBERO runtime,
not ReVa. The records do not include simulator states, action tensors,
images, weights or runtime logs. Rerunning the study requires the pinned
native stack and a validated integration; this script does not establish
native-runtime parity or generalization to other models or robots.

## Cite

If you use this study, its outcome records or analysis, cite the paper.
For the ReVa infrastructure, cite [CITATION.cff](../../CITATION.cff).

```bibtex
@misc{tellezfernandez2026refinement,
  author = {T{\'e}llez Fern{\'a}ndez, Alba Mar{\'i}a},
  title = {Refinement vs. Replanning: Inference Compute Allocation in Robot Policies},
  year = {2026},
  note = {Accepted at Post-Training Adaptation of Robot Foundation Models, a NeurIPS 2026 workshop},
  url = {https://github.com/maatinstitute/ReVa/tree/main/examples/refinement_refresh}
}
```

Use the arXiv identifier as the canonical citation once it is assigned.
