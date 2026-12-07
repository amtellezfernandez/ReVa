# Connect your model

You can use an existing Python model without writing an evaluation loop.
ReVa calls your prediction function whenever it needs a new action chunk.

## 1. Start with a function

```python
import reva as rv

def predict(payload, denoising_steps, seed):
    distance = payload["target"] - payload["position"]
    return [min(1, max(0, distance - i)) for i in range(2)]

policy = rv.CallablePolicyAdapter(predict, policy_id="line-policy")
```

This is the policy used in the runnable
[first evaluation](../examples/01_first_evaluation.py). Its scalar actions are
for the example line simulator only.

## 2. Compare two native models

Run `uv run examples/03_compare_policies.py` to see the same adapter pattern
with two native prediction classes. The complete wrappers and output checks
are in [native_models.py](../examples/_shared/native_models.py).

## 3. Replace the prediction with your model

Inside the function, read the observation from `payload`, apply your model's
usual preprocessing, generate the full chunk, and convert each action into
the representation expected by your simulator. For example, a model may need
camera images and robot joint positions. The payload keys depend on your
simulator; ReVa does not prescribe them.

Try changing the prediction function in [the shared reaching model](../examples/_shared/reaching.py) to
`return [0, 0]` and run it again. The policy now stays in place, so
all three episodes should fail at the step limit. Restore the original
function before continuing the tutorial. This shows that success is
determined by the simulator, not by the adapter.

Return a sequence of actions for one observation, without a batch dimension.
Let ReVa decide how many actions to execute before requesting the next chunk.

## 4. Connect your simulator

The [shared reaching model](../examples/_shared/reaching.py) contains
`LineSimulator`, a complete simulator adapter. It implements six methods:

| Method | What your simulator does |
| --- | --- |
| `reset(seed=...)` | Reset to the initial state and return an observation. |
| `observe()` | Return the current observation. |
| `step(action)` | Apply one action and return the new observation. |
| `is_done()` | Say whether the episode has ended. |
| `is_success()` | Return the task-specific success flag. |
| `close()` | Release simulator resources. |

ReVa accepts these objects directly in `rv.run_episodes`. There is no registry
or configuration file required for a local Python experiment. If you already
use a benchmark, follow the [benchmark adaptation guide](benchmark-adapter.md)
to preserve its native scoring and termination.

## 5. Declare which settings your model supports

For a model without denoising, use:

```python
config = rv.RunConfig(denoising_steps=None, action_prefix=2)
```

Here ReVa executes up to two actions before replanning. The adapter rejects
non-null denoising requests by default.

If your model supports configurable denoising, pass the requested value to
the native model inside your prediction function. Then set
`supports_denoising_steps=True` and, if appropriate,
`supported_denoising_steps={2, 5}` when constructing the adapter.
Only declare values that actually change the native computation.

## 6. Reset and validate

For a stateful or stochastic model, provide a `resetter(seed)` function that
resets its history, cached actions and random generators as appropriate.
The optional hook runs at the start of each episode. Receiving a seed alone
does not guarantee reproducibility.

Provide an `action_validator(chunk)` function that raises an error if the
returned actions have incorrect dimensions, units, coordinate frames or
gripper conventions. It receives an `ActionChunk` with an `actions` sequence.
ReVa cannot infer these model-specific semantics. For the line simulator,
a suitable validator is:

```python
def validate(chunk):
    if any(action not in (0, 1) for action in chunk.actions):
        raise ValueError("Expected a scalar move of 0 or 1")

policy = rv.CallablePolicyAdapter(
    predict, policy_id="line-policy", action_validator=validate
)
```

For a real model, validate the vector shape and the actual action convention
required by its simulator.

Optionally pass `capabilities=rv.ModelCapabilityProfile(...)` to record the
model's supported controls, observation and action specifications, and
checkpoint identity in the run metadata. See the
[capability definition](../src/reva/contracts.py) for its fields.

## 7. Check before running a study

Compare your adapter's output with the native model on identical observations.
Check that resets and executed prefixes behave as intended, and confirm that
the simulator uses the expected action representation and task success rule.

When the model requires a separate environment, use the
[persistent external runtime](workflows.md#cross-backend-and-external-runtimes).
See [example processes](../examples/advanced/external_runtime/) for the message format.
