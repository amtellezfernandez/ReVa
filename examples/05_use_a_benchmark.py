"""Evaluate two policies on Gymnasium's native MountainCar-v0 benchmark."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import gymnasium as gym

import reva as rv
from reva.integrations import GymnasiumSimulator

BENCHMARK = "MountainCar-v0"
SEED = 42
EPISODES = 3


def always_right(observation):
    return 2


def build_momentum(observation):
    position, velocity = observation
    return 0 if velocity < 0 else 2


POLICIES = {"always-right": always_right, "build-momentum": build_momentum}


def benchmark_success(observation, reward, terminated, truncated, info):
    # MountainCar terminates when its native goal predicate is satisfied.
    # The native time limit truncates an episode; truncation alone is not success.
    return terminated


def make_policy(name, native_predict, env):
    def predict(payload, denoising_steps, seed):
        return [native_predict(payload["observation"])]

    def validate(chunk):
        if len(chunk.actions) != 1 or not env.action_space.contains(chunk.actions[0]):
            raise ValueError("Expected one valid native benchmark action")

    return rv.CallablePolicyAdapter(predict, policy_id=name, action_validator=validate)


def native_episode(native_predict, seed):
    """Reference evaluation using Gymnasium directly, with no ReVa wrapper."""
    env = gym.make(BENCHMARK)
    try:
        observation, _ = env.reset(seed=seed)
        total_reward, steps = 0.0, 0
        while True:
            observation, reward, terminated, truncated, _ = env.step(native_predict(observation))
            total_reward += reward
            steps += 1
            if terminated or truncated:
                return bool(terminated), steps, total_reward
    finally:
        env.close()


def evaluate(name, native_predict, output):
    env = gym.wrappers.RecordEpisodeStatistics(gym.make(BENCHMARK), buffer_length=EPISODES)
    config = rv.RunConfig(
        task_id=BENCHMARK,
        environment_id=f"gymnasium-{gym.__version__}",
        seed=SEED,
        episodes=EPISODES,
        action_prefix=1,
        denoising_steps=None,
        max_episode_steps=env.spec.max_episode_steps,
    )
    result = rv.run_episodes(
        make_policy(name, native_predict, env),
        GymnasiumSimulator(env=env, success_fn=benchmark_success),
        config,
        output,
    )
    if result["campaign_status"] != "completed":
        raise RuntimeError(f"Check {output / 'summary.json'}")

    # The benchmark owns rewards and termination; ReVa supplies run evidence.
    returns = [float(value) for value in env.return_queue]
    if len(returns) != EPISODES:
        raise RuntimeError("Native benchmark did not record every episode")
    episodes = []
    for index, (row, total_reward) in enumerate(zip(result["episodes"], returns)):
        seed = SEED + index
        native = native_episode(native_predict, seed)
        adapted = (row["success"], row["steps"], total_reward)
        if adapted != native:
            raise RuntimeError(f"Native/ReVa outcome mismatch for {name}, seed {seed}")
        episodes.append(
            {
                "seed": seed,
                "success": row["success"],
                "steps": row["steps"],
                "native_return": total_reward,
            }
        )
    return episodes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runs/benchmark"))
    args = parser.parse_args()
    output = args.output
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        output = output.with_name(f"{output.name}-{stamp}")

    report = {"benchmark": BENCHMARK, "gymnasium_version": gym.__version__, "policies": {}}
    print(f"{BENCHMARK} | Gymnasium {gym.__version__}")
    for name, native_predict in POLICIES.items():
        episodes = evaluate(name, native_predict, output / name)
        report["policies"][name] = episodes
        successes = sum(row["success"] for row in episodes)
        mean_return = sum(row["native_return"] for row in episodes) / EPISODES
        print(f"{name:15} | {successes}/{EPISODES} successes | mean return {mean_return:.1f}")
    (output / "benchmark.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Native and ReVa outcomes, step counts and returns agree for all episodes.")
    print(f"Results: {output / 'benchmark.json'}")


if __name__ == "__main__":
    main()
