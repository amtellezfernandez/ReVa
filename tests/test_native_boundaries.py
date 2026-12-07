import unittest
from dataclasses import replace
from reva.analysis.parity import compare_native_boundaries
from reva.conformance.action_semantics import ActionSpec, validate_action_chunk


class NativeBoundariesTest(unittest.TestCase):
    def setUp(self):
        self.spec = ActionSpec("arm", "joint_position", "rad", 2, labels=("a", "b"),
                               reference_frame="base", ordering_id="arm-v1")

    def report(self, inputs, actions, spec=None):
        return compare_native_boundaries({"image": [[0., 1.]], "state": [0., 1.]}, inputs,
            [[.1, .2], [.3, .4]], actions, reference_action_spec=self.spec,
            candidate_action_spec=spec or self.spec, atol=0, rtol=0)

    def test_match_and_preprocessing_difference(self):
        self.assertTrue(self.report({"image": [[0., 1.]], "state": [0., 1.]},
                                    [[.1,.2],[.3,.4]])["within_tolerance"])
        self.assertFalse(self.report({"image": [[1., 0.]], "state": [0., 1.]},
                                     [[.1,.2],[.3,.4]])["within_tolerance"])

    def test_action_semantics_reject_equal_numbers(self):
        for spec in (replace(self.spec, units="deg"), replace(self.spec, labels=("b","a")),
                     replace(self.spec, reference_frame="tool")):
            with self.assertRaises(ValueError):
                self.report({"image": [[0., 1.]], "state": [0., 1.]}, [[.1,.2],[.3,.4]], spec)

    def test_shape_and_missing_inputs(self):
        with self.assertRaises(ValueError):
            self.report({"state": [0.,1.]}, [[.1,.2],[.3,.4]])
        with self.assertRaises(ValueError):
            self.report({"image": [[0., 1.]], "state": [0., 1.]}, [[.1,.2]])

    def test_dispatch_vectors(self):
        self.assertEqual(validate_action_chunk([[0.1,0.2],[0.3,0.4]], self.spec), [])
        self.assertTrue(validate_action_chunk([0.1,0.2], self.spec))
        self.assertTrue(validate_action_chunk([[0.1,0.2],[0.3]], self.spec))
