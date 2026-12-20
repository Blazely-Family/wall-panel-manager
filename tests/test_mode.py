"""Tests for the mode node."""

from dataclasses import replace

from mode import NIGHT, ModeInputs, next_mode

BASE = ModeInputs(
    band="evening",
    night_enabled=True,
    night_allowed=True,
    was_night=False,
    dark=False,
    untouched_for=0,
    untouched_wait=30,
    house_night=False,
)


def test_light_room_follows_band():
    assert next_mode(BASE) == "evening"


def test_dark_room_waits_for_untouched():
    assert next_mode(replace(BASE, dark=True, untouched_for=10)) == "evening"
    assert next_mode(replace(BASE, dark=True, untouched_for=30)) == NIGHT


def test_night_holds_while_dark_even_if_touched():
    assert next_mode(replace(BASE, was_night=True, dark=True)) == NIGHT


def test_night_ends_when_light():
    assert next_mode(replace(BASE, was_night=True)) == "evening"


def test_house_night_counts():
    assert next_mode(replace(BASE, house_night=True)) == NIGHT


def test_disabled_or_blocked_never_night():
    assert next_mode(replace(BASE, night_enabled=False, house_night=True)) == "evening"
    assert next_mode(replace(BASE, night_allowed=False, was_night=True, dark=True)) == "evening"
