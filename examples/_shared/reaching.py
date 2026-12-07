"""Model and environment shared by the numbered tutorials."""

import reva as rv

TARGET = 4


class LineSimulator:
    """A tiny simulated robot moving toward a target on a line."""

    simulator_id = "line-simulator"

    def __init__(self, target=TARGET):
        self.target = target

    def reset(self, *, seed):
        self.position = seed % 3
        self.steps = 0
        return self.observe()

    def observe(self):
        return rv.Observation(
            sequence=self.steps,
            sim_time_s=self.steps * 0.1,
            payload={"position": self.position, "target": self.target},
        )

    def step(self, action):
        self.position += action
        self.steps += 1
        return self.observe()

    def is_success(self):
        return self.position == self.target

    def is_done(self):
        return self.is_success()

    def close(self):
        pass


def predict(payload, denoising_steps, seed):
    """Predict two moves from the current observation."""
    distance = payload["target"] - payload["position"]
    return [min(1, max(0, distance - i)) for i in range(2)]
