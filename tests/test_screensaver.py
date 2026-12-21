"""Tests for the screensaver profile and start nodes."""

from screensaver_profile import profile_for
from screensaver_start import should_start


def test_camera_wins_day_and_night():
    assert profile_for("day", "view", "night", "camera_yard") == "camera_yard"
    assert profile_for("night", "screensaver", "night", "camera_yard") == "camera_yard"


def test_night_profile_only_when_night_shows_screensaver():
    assert profile_for("night", "screensaver", "night", None) == "night"
    assert profile_for("night", "view", "night", None) == "none"
    assert profile_for("evening", "screensaver", "night", "") == "none"


def test_blank_night_profile_means_none():
    assert profile_for("night", "screensaver", "", None) == "none"


def test_start_once_untouched_at_night():
    assert not should_start("night", "screensaver", 10, 30, False)
    assert should_start("night", "screensaver", 30, 30, False)
    assert not should_start("night", "screensaver", 60, 30, True)


def test_no_start_outside_night_or_on_view():
    assert not should_start("evening", "screensaver", 60, 30, False)
    assert not should_start("night", "view", 60, 30, False)
