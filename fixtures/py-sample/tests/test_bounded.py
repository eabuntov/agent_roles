"""Starter suite for py_sample.bounded (kept deliberately passing)."""

from py_sample import clamp, is_adult


def test_is_adult_below_threshold():
    assert is_adult(17) is False


def test_is_adult_above_threshold():
    assert is_adult(19) is True


def test_clamp_inside_passthrough():
    assert clamp(5, 0, 10) == 5


def test_clamp_below_low():
    assert clamp(-1, 0, 10) == 0


def test_clamp_above_high():
    assert clamp(11, 0, 10) == 10
