# Connect your model

You can use an existing Python model without writing an evaluation loop.
ReVa calls your prediction function whenever it needs a new action chunk.

## 1. Start with a function

```python
import reva as rv

def predict(payload, denoising_steps, seed):
    return [1, 1]

policy = rv.CallablePolicyAdapter(predict, policy_id="toy-policy")
```

This is the policy used in the runnable
[first evaluation](../examples/first_evaluation.py). Its scalar actions are
for the mock simulator only.

## 2. Replace the prediction with your model

Inside the function, read the observation from `payload`, apply your model's
usual preprocessing, generate the full chunk, and convert each action into
the representation expected by your simulator. For example, a model may need
camera images and robot joint positions. The payload keys depend on your
simulator; ReVa does not prescribe them.

Return a sequence of actions for one observation, without a batch dimension.
Let ReVa decide how many actions to execute before requesting the next chunk.

## 3. Declare which settings your model supports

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

## 4. Reset and validate

For a stateful or stochastic model, provide a `resetter(seed)` function that
resets its history, cached actions and random generators as appropriate.
The optional hook runs at the start of each episode. Receiving a seed alone
does not guarantee reproducibility.

Provide an `action_validator(chunk)` function that raises an error if the
returned actions have incorrect dimensions, units, coordinate frames or
gripper conventions. It receives an `ActionChunk` with an `actions` sequence.
ReVa cannot infer these model-specific semantics.

Optionally pass `capabilities=rv.ModelCapabilityProfile(...)` to record the
model's supported controls, observation and action specifications, and
checkpoint identity in the run metadata. See the
[capability definition](../src/reva/contracts.py) for its fields.

## 5. Check before running a study

Compare your adapter's output with the native model on identical observations.
Check that resets and executed prefixes behave as intended, and confirm that
the simulator uses the expected action representation and task success rule.

When the model requires a separate environment, use the
[persistent external runtime](workflows.md#cross-backend-and-external-runtimes).
See [example processes](../examples/external_runtime/) for the message format.
