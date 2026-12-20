"""Tests for the band node."""

from datetime import time

from band import DAY, EVENING, band_for

DAY_START, EVENING_START = time(7), time(20)


def test_daytime_is_day():
    assert band_for(time(12), DAY_START, EVENING_START) == DAY


def test_day_starts_on_the_minute():
    assert band_for(time(7), DAY_START, EVENING_START) == DAY
    assert band_for(time(6, 59), DAY_START, EVENING_START) == EVENING


def test_evening_runs_through_midnight():
    assert band_for(time(20), DAY_START, EVENING_START) == EVENING
    assert band_for(time(2), DAY_START, EVENING_START) == EVENING
