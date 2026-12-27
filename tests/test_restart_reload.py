"""Tests for the reload-after-restart node."""

from restart_reload import should_reload

READY = dict(
    enabled=True,
    already_reloaded=False,
    since_start=90.0,
    connected=True,
    connected_for=30.0,
    touched=False,
)


def test_reloads_when_ready():
    assert should_reload(**READY)


def test_only_once_per_start():
    assert not should_reload(**{**READY, "already_reloaded": True})


def test_not_after_a_configure_reload():
    assert not should_reload(**{**READY, "since_start": None})


def test_waits_for_home_assistant_to_settle():
    assert not should_reload(**{**READY, "since_start": 59.0})
    assert should_reload(**{**READY, "since_start": 60.0})


def test_waits_for_the_browser():
    assert not should_reload(**{**READY, "connected": False})
    assert not should_reload(**{**READY, "connected_for": 9.0})
    assert should_reload(**{**READY, "connected_for": 10.0})


def test_late_panel_still_reloaded():
    assert should_reload(**{**READY, "since_start": 8 * 3600.0})


def test_not_while_touched_or_switched_off():
    assert not should_reload(**{**READY, "touched": True})
    assert not should_reload(**{**READY, "enabled": False})
