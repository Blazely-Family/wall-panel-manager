"""Tests for the night_window node."""

from datetime import time

from night_window import night_allowed

DAY_START, EVENING_START = time(7), time(20)


def test_no_limits_means_any_time():
    assert night_allowed(time(12), None, None, DAY_START, EVENING_START)


def test_morning_cut_off_blocks_daytime():
    assert not night_allowed(time(7, 30), None, time(7), DAY_START, EVENING_START)
    assert night_allowed(time(6, 30), None, time(7), DAY_START, EVENING_START)
    assert night_allowed(time(21), None, time(7), DAY_START, EVENING_START)


def test_not_before_blocks_early_evening():
    assert not night_allowed(time(19), time(21), None, DAY_START, EVENING_START)
    assert night_allowed(time(22), time(21), None, DAY_START, EVENING_START)
    assert night_allowed(time(3), time(21), None, DAY_START, EVENING_START)


def test_both_limits():
    assert night_allowed(time(23), time(21), time(7), DAY_START, EVENING_START)
    assert not night_allowed(time(8), time(21), time(7), DAY_START, EVENING_START)
