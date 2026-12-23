"""Tests for the live WallPanel settings node."""

from wallpanel_settings import settings_for


def test_camera_showing_means_nothing():
    assert settings_for("night", "screensaver", "camera_yard", False) == {}
    assert settings_for("day", "screensaver", "camera_yard", True) == {}


def test_night_on_screensaver_follows_photos_at_night():
    assert settings_for("night", "screensaver", None, False) == {"show_images": False}
    assert settings_for("night", "screensaver", "", True) == {"show_images": True}


def test_nothing_outside_night_or_on_night_view():
    assert settings_for("evening", "screensaver", None, False) == {}
    assert settings_for("day", "screensaver", None, False) == {}
    assert settings_for("night", "view", None, False) == {}
