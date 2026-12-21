"""Shared names: the domain, config keys and defaults. No logic lives here."""

from __future__ import annotations

DOMAIN = "wall_panel_manager"

SUBENTRY_PANEL = "panel"

# Hub settings
CONF_DAY_START = "day_start"
CONF_EVENING_START = "evening_start"
DEFAULT_DAY_START = "07:00:00"
DEFAULT_EVENING_START = "20:00:00"

# Panel settings
CONF_BROWSER_DEVICE = "browser_device"
CONF_HOME_PATH = "home_path"
CONF_NIGHT_PATH = "night_path"
CONF_LEAVE_ALONE = "leave_alone_paths"
CONF_LUX_ENTITY = "lux_entity"
CONF_NIGHT_ENABLED = "night_enabled"
CONF_ENTER_LUX = "enter_below_lux"
CONF_EXIT_LUX = "exit_above_lux"
CONF_EXIT_HOLD = "exit_hold_seconds"
CONF_UNTOUCHED = "untouched_seconds"
CONF_NOT_BEFORE = "night_not_before"
CONF_ENDS_BY = "night_ends_by"
CONF_HOUSE_NIGHT = "house_night_entity"
CONF_IDLE_RETURN = "idle_return_minutes"
CONF_STOP_SCREENSAVER = "stop_screensaver_on_move"
CONF_NIGHT_SHOWS = "night_shows"
CONF_NIGHT_PROFILE = "night_profile"
CONF_CAMERA_PROFILE_ENTITY = "camera_profile_entity"

# What the panel shows in night mode
SHOWS_VIEW = "view"  # navigate to the night view
SHOWS_SCREENSAVER = "screensaver"  # start WallPanel with the night profile
NIGHT_SHOWS_OPTIONS = [SHOWS_VIEW, SHOWS_SCREENSAVER]

# Screensaver profile sensor value when no profile applies
NO_PROFILE = "none"

SECTION_PANEL = "panel"
SECTION_NIGHT = "night"
SECTION_NAVIGATION = "navigation"
SECTION_SCREENSAVER = "screensaver"

DEFAULTS = {
    CONF_NIGHT_ENABLED: True,
    CONF_ENTER_LUX: 5,
    CONF_EXIT_LUX: 10,
    CONF_EXIT_HOLD: 15,
    CONF_UNTOUCHED: 30,
    CONF_IDLE_RETURN: 5,
    CONF_STOP_SCREENSAVER: True,
    CONF_LEAVE_ALONE: "",
    CONF_NIGHT_SHOWS: SHOWS_VIEW,
    CONF_NIGHT_PROFILE: "night",
}

# How often each panel is re-checked even without a state change, so
# "untouched for N seconds" timers fire on time.
TICK_SECONDS = 15

MODES = ["day", "evening", "night"]
