"""Two tiny native policies to demonstrate model-independent evaluation."""

import reva as rv


class FixedSpeed:
    def predict_chunk(self, position, target):
        return [2, 2]


class GoalAware:
    def predict_chunk(self, position, target):
        distance = max(0, target - position)
        return [min(2, max(0, distance - 2 * i)) for i in range(2)]


def make_policy(name):
    """Keep model-specific inference and action validation at the boundary."""
    model = {"fixed-speed": FixedSpeed, "goal-aware": GoalAware}[name]()

    def predict(payload, denoising_steps, seed):
        return model.predict_chunk(payload["position"], payload["target"])

    def validate(chunk):
        if len(chunk.actions) != 2 or any(
            type(action) is not int or action not in (0, 1, 2) for action in chunk.actions
        ):
            raise ValueError("Expected two integer moves in [0, 2]")

    return rv.CallablePolicyAdapter(predict, policy_id=name, action_validator=validate)
