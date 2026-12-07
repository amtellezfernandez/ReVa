import unittest
from reva.conformance.chunk_schedule import validate_chunk_schedule


class ChunkScheduleTest(unittest.TestCase):
    def test_fixed_schedule(self):
        self.assertEqual(validate_chunk_schedule(predicted_length=10, action_prefix=5,
                                                max_chunk_length=10, variable_horizon=False), 5)

    def test_fixed_short_and_out_of_bound(self):
        for predicted, prefix in ((2, 5), (11, 5), (10, 11), (0, 1)):
            with self.assertRaises(ValueError):
                validate_chunk_schedule(predicted_length=predicted, action_prefix=prefix,
                                        max_chunk_length=10, variable_horizon=False)

    def test_variable_and_legacy(self):
        self.assertEqual(validate_chunk_schedule(predicted_length=2, action_prefix=5,
                                                max_chunk_length=10, variable_horizon=True), 2)
        self.assertEqual(validate_chunk_schedule(predicted_length=2, action_prefix=5,
                                                max_chunk_length=None, variable_horizon=False), 2)
