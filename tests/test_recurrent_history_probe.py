import unittest
from reva.analysis.parity import probe_recurrent_history
from reva.contracts import Observation, ActionChunk


class HistoryPolicy:
    def __init__(self, *, leak=False, memory=True):
        self.total = 0
        self.leak = leak
        self.memory = memory

    def reset(self, *, seed):
        if not self.leak:
            self.total = 0

    def ingest(self, obs):
        if self.memory:
            self.total += obs.payload["x"]
        else:
            self.total = obs.payload["x"]

    def predict(self, obs, *, denoising_steps):
        return ActionChunk(([self.total],))


class HistoryProbeTest(unittest.TestCase):
    def run_probe(self, policy):
        return probe_recurrent_history(policy,
            [Observation(0, 0., {"x": 1})],
            [Observation(0, 0., {"x": 2})],
            Observation(1, .1, {"x": 0}), seed=7, atol=0, rtol=0)

    def test_persistent_state(self):
        result = self.run_probe(HistoryPolicy())
        self.assertTrue(result["reset_reproducible"])
        self.assertTrue(result["history_effect_observed"])

    def test_no_history_effect(self):
        result = self.run_probe(HistoryPolicy(memory=False))
        self.assertTrue(result["reset_reproducible"])
        self.assertFalse(result["history_effect_observed"])

    def test_reset_leak_is_not_evidence_of_history_effect(self):
        result = self.run_probe(HistoryPolicy(leak=True))
        self.assertFalse(result["reset_reproducible"])
        self.assertIsNone(result["history_effect_observed"])

    def test_prediction_driven_history(self):
        class PredictionPolicy(HistoryPolicy):
            def predict(self, obs, *, denoising_steps):
                self.ingest(obs)
                return super().predict(obs, denoising_steps=denoising_steps)
        result = probe_recurrent_history(PredictionPolicy(), [Observation(0, 0., {"x": 1})],
            [Observation(0, 0., {"x": 2})], Observation(1, .1, {"x": 0}),
            seed=7, atol=0, rtol=0, state_update_mode="prediction")
        self.assertTrue(result["history_effect_observed"])


    def test_persistent_mode_rejects_cache_and_preserves_legacy_profile(self):
        from reva.contracts import ModelCapabilityProfile
        from reva.conformance.policy_session import PolicySession
        from dataclasses import replace
        legacy = ModelCapabilityProfile("test", "custom", ("state",), "action_chunk",
                                         True, True, ("success",))
        self.assertNotIn("state_update_mode", legacy.to_dict())
        profile = replace(legacy, state_update_mode="prediction", supports_cached_predictions=True)
        self.assertTrue(profile.validate())
        policy = HistoryPolicy()
        policy.__reva_capabilities__ = profile
        with self.assertRaises(ValueError):
            PolicySession("cached", policy, execution_strategy="cached")

    def test_chunk_local_cannot_ingest(self):
        from reva.contracts import ModelCapabilityProfile
        from reva.conformance.policy_session import PolicySession
        policy = HistoryPolicy()
        policy.__reva_capabilities__ = ModelCapabilityProfile(
            "test", "custom", ("state",), "action_chunk", True, True, ("success",),
            state_update_mode="chunk_local")
        session = PolicySession("chunk-local", policy)
        session.initialize(seed=1)
        session.start()
        with self.assertRaises(ValueError):
            session.ingest(Observation(0, 0., {"x": 1}))
        self.assertEqual(policy.total, 0)
        session.stop()
