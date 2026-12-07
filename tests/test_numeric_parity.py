import json
from array import array

import pytest

import reva as rv
from reva.analysis import compare_numeric_arrays
from reva.analysis.refinement_protocol import compare_arrays


def test_numeric_agreement_is_not_exact_identity():
    report = rv.compare_numeric_arrays([[0.0, 1.0]], [[0.125, 1.0]], atol=0.125, rtol=0)
    assert isinstance(report, rv.NumericParityReport)
    assert report.shape == (1, 2)
    assert report.compared_components == 2
    assert report.different_components == 1
    assert report.outside_tolerance_components == 0
    assert report.max_absolute_error == 0.125
    assert not report.exact_equal
    assert report.within_tolerance
    assert json.loads(json.dumps(report.to_dict(), allow_nan=False)) == {
        "schema": "reva_numeric_parity_report_v1",
        "shape": [1, 2],
        "compared_components": 2,
        "different_components": 1,
        "outside_tolerance_components": 0,
        "max_absolute_error": 0.125,
        "exact_equal": False,
        "within_tolerance": True,
        "atol": 0.125,
        "rtol": 0.0,
        "relative_to": "reference",
    }


def test_reference_relative_error_is_explicit_and_asymmetric():
    report = compare_numeric_arrays([1.0], [1.125], atol=0, rtol=0.12)
    reverse = compare_numeric_arrays([1.125], [1.0], atol=0, rtol=0.12)
    assert not report.within_tolerance
    assert reverse.within_tolerance


def test_counts_exact_values_and_failures():
    report = compare_numeric_arrays([0.0, -2.0, 4.0], [0.125, -2.0, 5.0], atol=0.125, rtol=0)
    assert report.different_components == 2
    assert report.outside_tolerance_components == 1
    assert report.max_absolute_error == 1.0
    assert not report.within_tolerance


def test_zero_tolerance_and_scalar_support():
    report = compare_numeric_arrays(0, -0.0, atol=0, rtol=0)
    assert report.shape == ()
    assert report.compared_components == 1
    assert report.exact_equal and report.within_tolerance
    assert not compare_numeric_arrays(1.0, 1.0000000000000002, atol=0, rtol=0).within_tolerance


def test_standard_numeric_sequences():
    report = compare_numeric_arrays(array("d", [0.5, 1.0]), (0.5, 1), atol=0, rtol=0)
    assert report.shape == (2,)
    assert report.exact_equal


@pytest.mark.parametrize("reference,candidate", [
    ([1, 2], [[1, 2]]),
    ([1], [1, 2]),
    (1, [1]),
    ([[1], [2, 3]], [[1], [2, 3]]),
    ([], []),
    ([[]], [[]]),
    ([float("nan")], [0]),
    ([0], [float("inf")]),
    ([float("-inf")], [0]),
    ([True], [1]),
    (["1"], [1]),
    ([1 + 0j], [1]),
    ({"value": 1}, {"value": 1}),
    ([2**53 + 1], [2**53]),
    ([10**400], [0]),
    ([1e308], [-1e308]),
])
def test_invalid_or_noncomparable_arrays_fail_closed(reference, candidate):
    with pytest.raises(ValueError):
        compare_numeric_arrays(reference, candidate, atol=0, rtol=0)


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), True, "0.1", None])
def test_invalid_tolerances_fail_closed(bad):
    with pytest.raises(ValueError):
        compare_numeric_arrays([0], [0], atol=bad, rtol=0)
    with pytest.raises(ValueError):
        compare_numeric_arrays([0], [0], atol=0, rtol=bad)


def test_tolerance_overflow_fails_closed():
    with pytest.raises(ValueError, match="finite arithmetic range"):
        compare_numeric_arrays([1e308], [1e308], atol=0, rtol=2)


def test_tolerances_must_be_explicit():
    with pytest.raises(TypeError):
        compare_numeric_arrays([0], [0])


def test_legacy_array_comparator_keeps_existing_relative_convention():
    # Historical reports use NumPy's second-operand denominator. The new API
    # deliberately does not change or silently reinterpret those reports.
    assert compare_arrays([1.0], [1.125], atol=0, rtol=0.12)["allclose"]
    assert not compare_numeric_arrays([1.0], [1.125], atol=0, rtol=0.12).within_tolerance
