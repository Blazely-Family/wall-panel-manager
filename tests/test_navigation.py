"""Tests for the navigation node."""

from dataclasses import replace

from navigation import NavInputs, target_path

BASE = NavInputs(
    mode="day",
    path="/panels/hallway",
    home_path="/panels/hallway",
    night_path="/panels/night",
    untouched_for=0,
    path_age=0,
    night_wait=30,
    idle_return=300,
    leave_alone=("/panels/locked",),
)


def test_home_and_awake_stays():
    assert target_path(BASE) is None


def test_night_moves_once_untouched():
    night = replace(BASE, mode="night")
    assert target_path(night) is None
    assert target_path(replace(night, untouched_for=30, path_age=30)) == "/panels/night"


def test_already_on_night_view_stays():
    assert target_path(replace(BASE, mode="night", path="/panels/night")) is None


def test_leaving_night_goes_home_at_once():
    assert target_path(replace(BASE, path="/panels/night")) == "/panels/hallway"


def test_idle_return_home():
    away = replace(BASE, path="/panels/weather")
    assert target_path(away) is None
    assert target_path(replace(away, untouched_for=300, path_age=300)) == "/panels/hallway"


def test_idle_return_off():
    away = replace(BASE, path="/panels/weather", untouched_for=999, path_age=999, idle_return=0)
    assert target_path(away) is None


def test_leave_alone_paths():
    locked = replace(BASE, mode="night", path="/panels/locked-house", untouched_for=99, path_age=99)
    assert target_path(locked) is None


def test_non_dashboard_path_ignored():
    assert target_path(replace(BASE, path=None)) is None


def test_screensaver_night_stays_home():
    night = replace(BASE, mode="night", untouched_for=60, path_age=60, night_uses_view=False)
    assert target_path(night) is None


def test_screensaver_night_leaves_old_night_view():
    night = replace(BASE, mode="night", path="/panels/night", night_uses_view=False)
    assert target_path(night) == "/panels/hallway"


def test_screensaver_night_still_returns_home_when_idle():
    night = replace(
        BASE, mode="night", path="/panels/weather", untouched_for=300, path_age=300,
        night_uses_view=False,
    )
    assert target_path(night) == "/panels/hallway"
