import unittest
from reva.conformance.task_conditioning import conditioning_evidence


class TaskConditioningTest(unittest.TestCase):
    def test_same_observation_different_condition(self):
        a = {"state": [0, 1], "goal": "pick cup"}
        b = {**a, "goal": "pick bowl"}
        self.assertNotEqual(conditioning_evidence(a, ("goal",)), conditioning_evidence(b, ("goal",)))
        self.assertEqual(conditioning_evidence(a, ("goal",)), conditioning_evidence(dict(a), ("goal",)))

    def test_generic_keys_and_buffer(self):
        from array import array
        self.assertEqual(set(conditioning_evidence({"id": 0, "embedding": array("f", [1, 2])},
                                                   ("id", "embedding"))), {"id", "embedding"})
        self.assertNotEqual(conditioning_evidence({"goal": array("f", [1])}, ("goal",)),
                            conditioning_evidence({"goal": array("d", [1])}, ("goal",)))

    def test_invalid_and_legacy(self):
        for payload in ({}, {"goal": None}, {"goal": " "}, {"goal": []}, {"goal": float("nan")}):
            with self.assertRaises(ValueError):
                conditioning_evidence(payload, ("goal",))
        self.assertEqual(conditioning_evidence({}, ()), {})
