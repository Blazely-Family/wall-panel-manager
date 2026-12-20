"""Tests for the dark node."""

from dark import next_dark

ENTER, EXIT, HOLD = 5.0, 10.0, 15.0


def test_goes_dark_at_threshold():
    assert next_dark(False, 5, ENTER, EXIT, None, HOLD) is True


def test_stays_light_in_the_gap():
    assert next_dark(False, 7, ENTER, EXIT, None, HOLD) is False


def test_stays_dark_in_the_gap():
    assert next_dark(True, 7, ENTER, EXIT, None, HOLD) is True


def test_needs_hold_before_going_light():
    assert next_dark(True, 50, ENTER, EXIT, 3, HOLD) is True
    assert next_dark(True, 50, ENTER, EXIT, 15, HOLD) is False


def test_unknown_lux_keeps_previous():
    assert next_dark(True, None, ENTER, EXIT, None, HOLD) is True
    assert next_dark(False, None, ENTER, EXIT, None, HOLD) is False
