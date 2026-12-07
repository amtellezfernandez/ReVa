"""Design a model-by-execution-setting study across separate tasks."""

import argparse
import json
from pathlib import Path

import reva as rv

from _shared.native_models import make_policy
from _shared.reaching import LineSimulator

# Edit these choices to define a study; keep the evaluation loop unchanged.
MODELS = ("fixed-speed", "goal-aware")
PREFIXES = (1, 2)
TARGETS = (4, 5)
SEEDS = (42, 43, 44)


def run_task(target, output):
    study = rv.PairedStudy(
        name=f"reach-{target}",
        task_id=f"reach-{target}",
        conditions=rv.condition_grid(
            policy=MODELS,
            action_prefix=PREFIXES,
            fixed={"denoising_steps": None, "max_episode_steps": 8},
        ),
        seeds=SEEDS,
    )
    plan = study.freeze()
    executor = rv.CampaignExecutor(
        plan,
        output,
        policy_factory=lambda attempt: make_policy(attempt.metadata["condition"]["policy"]),
        simulator_factory=lambda attempt: LineSimulator(target),
    )
    executor.run()
    audit = executor.audit()
    if not audit.attempts_complete or not audit.evidence_verified:
        raise RuntimeError(f"Study incomplete: {output}")

    conditions = {
        attempt.key.attempt_id: attempt.metadata["condition"] for attempt in plan.attempts
    }
    groups = {}
    for record in executor.ledger.records:
        if record["status"] != "completed":
            raise RuntimeError(f"Attempt failed: {record['attempt_id']}")
        condition = conditions[record["attempt_id"]]
        key = condition["policy"], condition["action_prefix"]
        episode = json.loads(Path(record["attempt_summary_path"]).read_text())["episodes"][0]
        groups.setdefault(key, []).append(episode)

    print(f"Target {target}: {audit.recorded_attempts}/{audit.planned_attempts} attempts verified")
    for (name, prefix), episodes in groups.items():
        successes = sum(row["success"] for row in episodes)
        calls = sum(row["policy_calls"] for row in episodes)
        print(
            f"  {name:11} | prefix={prefix} | {successes}/{len(episodes)} successes | {calls} calls"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runs/designed-study"))
    args = parser.parse_args()
    for target in TARGETS:
        run_task(target, args.output / f"target-{target}")
    print(f"Results: {args.output}")


if __name__ == "__main__":
    main()
