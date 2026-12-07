"""Compare two replanning schedules using a tiny deterministic policy."""

from pathlib import Path

import reva as rv
from reva.mock import MockSimulator


def predict(payload, denoising_steps, seed):
    # A chunk of two scalar actions accepted by this mock simulator.
    return [1, 1]


def main():
    for h in (1, 2):
        policy = rv.CallablePolicyAdapter(predict, policy_id="toy-policy")
        result = rv.run_episodes(
            policy,
            MockSimulator(),
            rv.RunConfig(episodes=3, seed=42, denoising_steps=None, action_prefix=h),
            Path(f"runs/first-evaluation/h{h}"),
        )
        if result["campaign_status"] != "completed":
            raise RuntimeError(result)
        calls = sum(episode["policy_calls"] for episode in result["episodes"])
        print(f"h={h}: {result['success_count']}/3 successes, {calls} policy calls")


if __name__ == "__main__":
    main()
