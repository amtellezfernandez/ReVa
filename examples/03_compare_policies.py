"""Compare two native models on the same task and initial conditions."""

import argparse
from datetime import datetime, timezone
from pathlib import Path

import reva as rv

from _shared.native_models import make_policy
from _shared.reaching import LineSimulator

MODELS = ("fixed-speed", "goal-aware")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=4)
    parser.add_argument("--output", type=Path, default=Path("runs/compare-policies"))
    args = parser.parse_args()
    if args.target < 3:
        parser.error("target must be at least 3")
    output = args.output
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        output = output.with_name(f"{output.name}-{stamp}")

    config = rv.RunConfig(
        task_id=f"reach-{args.target}",
        seed=42,
        episodes=3,
        denoising_steps=None,
        action_prefix=2,
        max_episode_steps=8,
    )
    results = {}
    print("Policy      | Successes | Model calls")
    for name in MODELS:
        result = rv.run_episodes(
            make_policy(name), LineSimulator(args.target), config, output / name
        )
        if result["campaign_status"] != "completed":
            raise RuntimeError(f"Check {output / name / 'summary.json'}")
        results[name] = {row["pair_id"]: row for row in result["episodes"]}
        calls = sum(row["policy_calls"] for row in result["episodes"])
        print(f"{name:11} | {result['success_count']}/3       | {calls}")

    a, b = (results[name] for name in MODELS)
    if a.keys() != b.keys():
        raise ValueError("Models must be evaluated on the same paired episodes")
    ids = sorted(a)
    paired = rv.summarize_paired_outcomes(
        [a[key]["success"] for key in ids],
        [b[key]["success"] for key in ids],
        numeric_a=[a[key]["policy_calls"] for key in ids],
        numeric_b=[b[key]["policy_calls"] for key in ids],
    )
    print(f"Goal-aware minus fixed-speed: {100 * paired.success_gap_b_minus_a:+.1f} pp")
    print(
        f"Mean paired change in model calls: {paired.mean_numeric_delta_b_minus_a:+.1f} per episode"
    )
    print(f"Results: {output}")


if __name__ == "__main__":
    main()
