# Connect a model or simulator

```text
your model  ──predict(observation)──▶  ReVa  ──step(action)──▶  your benchmark
     ▲                                      │                         │
     └──────────── reset(seed) ◀───────────┴──── outcome + evidence ──┘
```

Replace the two ends of this line, not the evaluation loop:

1. wrap the model's native prediction function;
2. wrap the benchmark's native reset/step/success functions;
3. run the same comparison and verify it against the native path.

**Start with a working comparison:**

```bash
uv run examples/03_compare_policies.py
```

Two policies run on the same three initial positions. The fixed-speed
policy succeeds in 2/3 episodes; the goal-aware policy succeeds in 3/3.
Open [the native model adapters](../examples/_shared/native_models.py)
to see the two pieces you replace: prediction and action validation.

## Connect your policy

For a complete local example, save this as `my_policy.py` in the repository
root and run `uv run my_policy.py`:

```python
from pathlib import Path

import reva as rv

from examples._shared.reaching import LineSimulator


def predict(payload, denoising_steps, seed):
    # Replace this with your model's native prediction.
    distance = payload["target"] - payload["position"]
    return [min(1, max(0, distance - i)) for i in range(2)]


policy = rv.CallablePolicyAdapter(predict, policy_id="my-policy")

result = rv.run_episodes(
    policy,
    LineSimulator(),
    rv.RunConfig(episodes=3, denoising_steps=None, action_prefix=2),
    Path("runs/my-policy"),
)
print(f"{result['success_count']}/3 successes")
```

Expect `3/3 successes`. Try returning `[0, 0]` and writing to a new
output directory: the policy should now reach the step limit without
succeeding. Read [the results guide](results.md) to check why.

When replacing the policy:

- Read native observations from `payload`. Return one sequence of actions,
  without a batch dimension, in the simulator's expected representation.
- Use `denoising_steps=None` for policies without that setting. For a model
  that implements it, pass the value to the model and declare support through
  `supports_denoising_steps=True` and, if needed, `supported_denoising_steps`.
- Pass `resetter(seed)` if the model needs its history, action cache or random
  generators reset before each episode.
- Pass `action_validator(chunk)` to check the shape, units, coordinate frame
  and action range your environment expects. The validator should raise on
  invalid actions. See the [complete example](../examples/_shared/native_models.py).

## Connect your simulator

Use the [benchmark guide](benchmark-adapter.md) if you already have an
evaluator. For a custom environment, implement the same methods as
[LineSimulator](../examples/_shared/reaching.py):

| Method | Responsibility |
| --- | --- |
| `reset(seed=...)` | Restore the initial state and return an observation. |
| `observe()` | Return the current observation. |
| `step(action)` | Apply one action and return the new observation. |
| `is_done()` | Report termination or truncation. |
| `is_success()` | Report the native task outcome, independently of stopping. |
| `close()` | Release simulator resources. |

See the [contracts](../src/reva/contracts.py) for return types and optional
`ModelCapabilityProfile` metadata. The policy and simulator can be passed
directly to `run_episodes` without a registry or configuration file.

## Check before scaling up

Run a few matched episodes through the native and adapted paths. Compare
initial observations, actions, resets and termination. Once they agree,
reuse your adapters in the [multi-task study](../examples/04_design_a_study.py).
If the model needs separate dependencies, use the
[external runtime example](../examples/advanced/external_runtime/).

## Task-conditioned policies

Keep model-native goal values in `Observation.payload`. Declare required keys
in `ModelCapabilityProfile(task_conditioning_keys=("instruction",))` (or use
keys for task IDs, goal images, target states or embeddings). ReVa's policy
session checks presence and records a SHA-256 of the exact value before
prediction or recurrent ingest. JSON-compatible values and buffer-protocol
arrays are supported; other native tensor objects need an explicit canonical
representation at the observation boundary. Missing, empty or unsupported
condition values are rejected. An empty declaration preserves legacy behavior.

The trace field `task_conditioning_sha256` binds input identity without
recording the raw condition. It proves availability at the policy boundary,
not that a model actually used it. Validate native preprocessing and compare
matched observations with changed conditions separately before making a
conditioning-effect claim. No encoder, tokenization or task vocabulary is
imposed by ReVa.
