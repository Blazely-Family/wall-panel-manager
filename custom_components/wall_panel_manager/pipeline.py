"""Wiring: one PanelController per panel.

In:  the hub's options (day/evening start) and one panel sub-entry's data
Out: the panel's Mode, Dark, Screensaver profile and live WallPanel settings
     (read by its entities), navigation actions, and starting the
     screensaver at night

This file only connects things: it gathers inputs through the adapters, runs
them through the nodes in order, and hands the results to the entities and
the Browser Mod adapter. The rules themselves live in nodes/.

    lux ----------------> dark ----+
    clock --> band ---------------+|
    clock --> night_window -------+|
    activity, house night -------> mode --+--> navigation --------> Browser Mod
    camera profile entity ----------------+--> screensaver_profile -> entity
    photos at night switch ---------------+--> wallpanel_settings --> entity
                                          +--> screensaver_start --> Browser Mod
"""

from __future__ import annotations

import logging
from datetime import datetime, time, timedelta
from typing import Any, Callable

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util

from .adapters import browser_mod, states
from .const import (
    CONF_BROWSER_DEVICE,
    CONF_CAMERA_PROFILE_ENTITY,
    CONF_DAY_START,
    CONF_ENDS_BY,
    CONF_ENTER_LUX,
    CONF_EVENING_START,
    CONF_EXIT_HOLD,
    CONF_EXIT_LUX,
    CONF_HOME_PATH,
    CONF_HOUSE_NIGHT,
    CONF_IDLE_RETURN,
    CONF_LEAVE_ALONE,
    CONF_LUX_ENTITY,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_PATH,
    CONF_NIGHT_PROFILE,
    CONF_NIGHT_SHOWS,
    CONF_NOT_BEFORE,
    CONF_STOP_SCREENSAVER,
    CONF_UNTOUCHED,
    DEFAULT_DAY_START,
    DEFAULT_EVENING_START,
    DEFAULTS,
    DOMAIN,
    SHOWS_SCREENSAVER,
    TICK_SECONDS,
)
from .nodes.band import band_for
from .nodes.dark import next_dark
from .nodes.mode import NIGHT, ModeInputs, next_mode
from .nodes.navigation import NavInputs, target_path
from .nodes.night_window import night_allowed
from .nodes.screensaver_profile import profile_for
from .nodes.screensaver_start import should_start
from .nodes.wallpanel_settings import settings_for

_LOGGER = logging.getLogger(__name__)

# Don't send the same navigation twice while the browser catches up.
_RESEND_AFTER = timedelta(seconds=20)


def signal_update(subentry_id: str) -> str:
    """Dispatcher signal the panel's entities listen on."""
    return f"{DOMAIN}_{subentry_id}_update"


def parse_time(value: Any, fallback: str | None = None) -> time | None:
    """'HH:MM[:SS]' text from a time selector -> time, or None."""
    text = value or fallback
    if not text:
        return None
    parts = [int(p) for p in str(text).split(":")]
    while len(parts) < 3:
        parts.append(0)
    return time(parts[0], parts[1], parts[2])


def flatten(data: dict[str, Any]) -> dict[str, Any]:
    """Merge the form's sections into one flat dict of settings."""
    flat: dict[str, Any] = dict(DEFAULTS)
    for key, value in data.items():
        if isinstance(value, dict):
            flat.update(value)
        else:
            flat[key] = value
    return flat


class PanelController:
    """Keeps one panel's mode up to date and moves it between views."""

    def __init__(
        self,
        hass: HomeAssistant,
        subentry_id: str,
        title: str,
        panel: dict[str, Any],
        hub: dict[str, Any],
    ) -> None:
        self.hass = hass
        self.subentry_id = subentry_id
        self.title = title
        self.cfg = flatten(panel)
        self.day_start = parse_time(hub.get(CONF_DAY_START), DEFAULT_DAY_START)
        self.evening_start = parse_time(
            hub.get(CONF_EVENING_START), DEFAULT_EVENING_START
        )
        self.links = browser_mod.resolve(hass, self.cfg[CONF_BROWSER_DEVICE])

        # Outputs, read by the entities.
        self.mode: str = band_for(
            dt_util.now().time(), self.day_start, self.evening_start
        )
        self.dark: bool = False
        self.lux: float | None = None
        self.profile: str = profile_for(self.mode, "", "", None)
        # Live WallPanel options for config_entity (see nodes/wallpanel_settings).
        self.wallpanel: dict[str, Any] = {}
        # Per-panel setting switches write these (see switch.py).
        self.night_knock: bool = False
        self.night_photos: bool = False
        self.reload_after_restart: bool = True

        self._bright_since: datetime | None = None
        self._last_sent: tuple[str, datetime] | None = None
        # Which touch we last started the screensaver after: ("after", the
        # activity entity's last_changed), or None when not started this night.
        self._started_after: tuple[str, datetime | None] | None = None
        self._unsubs: list[Callable[[], None]] = []

    # ---- lifecycle -------------------------------------------------------

    @callback
    def start(self) -> None:
        """Begin watching the panel's inputs."""
        if self.links is None:
            _LOGGER.warning(
                "%s: the picked Browser Mod device wasn't found", self.title
            )
        watched = [
            e
            for e in (
                self.cfg.get(CONF_LUX_ENTITY),
                self.cfg.get(CONF_HOUSE_NIGHT),
                self.cfg.get(CONF_CAMERA_PROFILE_ENTITY),
                self.links.activity_entity if self.links else None,
                self.links.path_entity if self.links else None,
            )
            if e
        ]
        if watched:
            self._unsubs.append(
                async_track_state_change_event(self.hass, watched, self._on_change)
            )
        self._unsubs.append(
            async_track_time_interval(
                self.hass, self._on_tick, timedelta(seconds=TICK_SECONDS)
            )
        )
        self.hass.async_create_task(self.evaluate())

    @callback
    def stop(self) -> None:
        """Stop watching."""
        while self._unsubs:
            self._unsubs.pop()()

    @callback
    def refresh(self) -> None:
        """Re-run the graph now, e.g. after a setting switch is flipped."""
        self.hass.async_create_task(self.evaluate())

    @callback
    def _on_change(self, _event: Event) -> None:
        self.hass.async_create_task(self.evaluate())

    @callback
    def _on_tick(self, _now: datetime) -> None:
        self.hass.async_create_task(self.evaluate())

    # ---- one pass through the graph ---------------------------------------

    async def evaluate(self) -> None:
        """Gather inputs, run the nodes, publish and act on the results."""
        now = dt_util.now()
        clock = now.time()
        cfg = self.cfg
        links = self.links

        # lux -> dark
        lux = states.as_float(self.hass, cfg.get(CONF_LUX_ENTITY))
        exit_above = float(cfg[CONF_EXIT_LUX])
        if lux is not None and lux >= exit_above:
            self._bright_since = self._bright_since or now
        else:
            self._bright_since = None
        bright_for = (
            (now - self._bright_since).total_seconds() if self._bright_since else None
        )
        dark = next_dark(
            self.dark,
            lux,
            float(cfg[CONF_ENTER_LUX]),
            exit_above,
            bright_for,
            float(cfg[CONF_EXIT_HOLD]),
        )

        # touch -> untouched_for
        activity = links.activity_entity if links else None
        active = states.is_on(self.hass, activity)
        untouched_for = (
            0.0 if active else states.seconds_since_change(self.hass, activity, now)
        )
        if activity is None:
            untouched_for = float("inf")

        # clock + inputs -> mode
        mode = next_mode(
            ModeInputs(
                band=band_for(clock, self.day_start, self.evening_start),
                night_enabled=bool(cfg[CONF_NIGHT_ENABLED]),
                night_allowed=night_allowed(
                    clock,
                    parse_time(cfg.get(CONF_NOT_BEFORE)),
                    parse_time(cfg.get(CONF_ENDS_BY)),
                    self.day_start,
                    self.evening_start,
                ),
                was_night=self.mode == NIGHT,
                dark=dark,
                untouched_for=untouched_for,
                untouched_wait=float(cfg[CONF_UNTOUCHED]),
                house_night=states.is_on(self.hass, cfg.get(CONF_HOUSE_NIGHT)),
            )
        )

        # mode + camera -> screensaver profile
        night_shows = cfg.get(CONF_NIGHT_SHOWS)
        camera = states.as_text(self.hass, cfg.get(CONF_CAMERA_PROFILE_ENTITY))
        profile = profile_for(
            mode,
            night_shows,
            str(cfg.get(CONF_NIGHT_PROFILE) or ""),
            camera,
        )

        # mode + camera + panel settings -> live WallPanel settings
        wallpanel = settings_for(mode, night_shows, camera, self.night_photos)

        changed = (mode, dark, lux, profile, wallpanel) != (
            self.mode,
            self.dark,
            self.lux,
            self.profile,
            self.wallpanel,
        )
        self.mode, self.dark, self.lux = mode, dark, lux
        self.profile, self.wallpanel = profile, wallpanel
        if changed:
            async_dispatcher_send(self.hass, signal_update(self.subentry_id))

        # mode + touch -> start the screensaver (night shows the screensaver)
        if links is not None:
            touch = ("after", states.last_changed(self.hass, activity))
            if mode != NIGHT:
                self._started_after = None
            started = self._started_after == touch
            if should_start(
                mode,
                night_shows,
                untouched_for,
                float(cfg[CONF_UNTOUCHED]),
                started,
            ):
                self._started_after = touch
                await browser_mod.start_screensaver(self.hass, links.browser_id)

        # mode + path -> navigation
        if links is None or not cfg.get(CONF_HOME_PATH):
            return
        path_entity = links.path_entity
        target = target_path(
            NavInputs(
                mode=mode,
                path=states.as_text(self.hass, path_entity),
                home_path=cfg[CONF_HOME_PATH],
                night_path=cfg.get(CONF_NIGHT_PATH) or "",
                untouched_for=untouched_for,
                path_age=states.seconds_since_change(self.hass, path_entity, now),
                night_wait=float(cfg[CONF_UNTOUCHED]),
                idle_return=float(cfg[CONF_IDLE_RETURN]) * 60,
                night_uses_view=night_shows != SHOWS_SCREENSAVER,
                leave_alone=tuple(
                    p.strip()
                    for p in str(cfg.get(CONF_LEAVE_ALONE) or "").split(",")
                    if p.strip()
                ),
            )
        )
        if target is None:
            return
        if self._last_sent and self._last_sent[0] == target:
            if now - self._last_sent[1] < _RESEND_AFTER:
                return
        self._last_sent = (target, now)
        if cfg.get(CONF_STOP_SCREENSAVER):
            await browser_mod.stop_screensaver(self.hass, links.browser_id)
        await browser_mod.navigate(self.hass, links.browser_id, target)
