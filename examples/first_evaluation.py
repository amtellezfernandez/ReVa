"""A complete, editable experiment: how often should a policy replan?"""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import reva as rv

# Change these to design your experiment.
PREFIXES = (1, 2)
EPISODES = 3
SEED = 42
TARGET = 4


class LineSimulator:
    """A tiny simulated robot moving toward a target on a line."""

    simulator_id = "line-simulator"

    def reset(self, *, seed):
        self.position = seed % 3
        self.steps = 0
        return self.observe()

    def observe(self):
        return rv.Observation(
            sequence=self.steps,
            sim_time_s=self.steps * 0.1,
            payload={"position": self.position, "target": TARGET},
        )

    def step(self, action):
        self.position += action
        self.steps += 1
        return self.observe()

    def is_success(self):
        return self.position == TARGET

    def is_done(self):
        return self.is_success()

    def close(self):
        pass


def predict(payload, denoising_steps, seed):
    """Predict two moves from the current observation."""
    distance = payload["target"] - payload["position"]
    return [min(1, max(0, distance - i)) for i in range(2)]


def compare(prefixes, episodes, output):
    results = []
    for h in prefixes:
        policy = rv.CallablePolicyAdapter(predict, policy_id="line-policy")
        result = rv.run_episodes(
            policy,
            LineSimulator(),
            rv.RunConfig(
                task_id="reach-target",
                episodes=episodes,
                seed=SEED,
                denoising_steps=None,
                action_prefix=h,
                max_episode_steps=8,
            ),
            output / f"h{h}",
        )
        if result["campaign_status"] != "completed":
            raise RuntimeError(f"Evaluation failed: inspect {output / f'h{h}' / 'summary.json'}")
        results.append((h, result))

    # Pair the same initial conditions, not simply rows from unrelated runs.
    reference = {row["pair_id"]: row for row in results[0][1]["episodes"]}
    print("Actions/call | Successes | Total model calls | Success change vs first")
    report = []
    for h, result in results:
        current = {row["pair_id"]: row for row in result["episodes"]}
        if current.keys() != reference.keys():
            raise ValueError("Settings do not contain the same paired episodes")
        ids = sorted(reference)
        paired = rv.summarize_paired_outcomes(
            [reference[key]["success"] for key in ids],
            [current[key]["success"] for key in ids],
        )
        calls = sum(row["policy_calls"] for row in current.values())
        gap = 100 * paired.success_gap_b_minus_a
        print(f"{h:12} | {result['success_count']:3}/{episodes:<5} | {calls:17} | {gap:+.1f} pp")
        report.append({"action_prefix": h, "model_calls": calls, "paired": paired.to_dict()})

    (output / "comparison.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Results: {output / 'comparison.json'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefixes", type=int, nargs="+", default=PREFIXES, choices=(1, 2))
    parser.add_argument("--episodes", type=int, default=EPISODES)
    parser.add_argument("--output", type=Path, default=Path("runs/first-evaluation"))
    args = parser.parse_args()
    if args.episodes < 1 or len(set(args.prefixes)) != len(args.prefixes):
        parser.error("Choose positive episodes and distinct prefixes.")
    output = args.output
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        output = output.with_name(f"{output.name}-{stamp}")
    compare(args.prefixes, args.episodes, output)


if __name__ == "__main__":
    main()
