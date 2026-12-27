"""Wiring: reload each panel's page once after Home Assistant restarts.

In:  one panel's PanelController (its Browser Mod links and its
     "Reload after restart" switch) and Home Assistant's start
Out: one Browser Mod page reload per panel per Home Assistant start

This file only connects things: it notes when Home Assistant started, checks
the panel every few seconds, asks the restart_reload node whether to reload,
and hands the reload to the Browser Mod adapter. It stops checking once the
panel has been reloaded. Set up while Home Assistant is already running
(e.g. after Configure), it does nothing.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Callable

from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .adapters import browser_mod, states
from .nodes.restart_reload import should_reload
from .pipeline import PanelController

_LOGGER = logging.getLogger(__name__)

CHECK_EVERY = timedelta(seconds=5)


class RestartReloader:
    """Reloads one panel's page once, after Home Assistant has started."""

    def __init__(self, hass: HomeAssistant, controller: PanelController) -> None:
        self.hass = hass
        self.controller = controller
        self._started_at: datetime | None = None
        self._reloaded = False
        self._unsubs: list[Callable[[], None]] = []

    @callback
    def start(self) -> None:
        """Begin, unless Home Assistant was already running (a Configure reload)."""
        if self.hass.state is CoreState.running or self.controller.links is None:
            return
        self._unsubs.append(async_at_started(self.hass, self._on_started))

    @callback
    def stop(self) -> None:
        """Stop checking."""
        while self._unsubs:
            self._unsubs.pop()()

    async def _on_started(self, _hass: HomeAssistant) -> None:
        self._started_at = dt_util.now()
        self._unsubs.append(
            async_track_time_interval(self.hass, self._on_check, CHECK_EVERY)
        )

    @callback
    def _on_check(self, now: datetime) -> None:
        links = self.controller.links
        if links is None or self._started_at is None:
            return
        path_entity = links.path_entity
        if not should_reload(
            enabled=self.controller.reload_after_restart,
            already_reloaded=self._reloaded,
            since_start=(now - self._started_at).total_seconds(),
            connected=states.as_text(self.hass, path_entity) is not None,
            connected_for=states.seconds_since_change(self.hass, path_entity, now),
            touched=states.is_on(self.hass, links.activity_entity),
        ):
            return
        self._reloaded = True
        self.stop()
        _LOGGER.info("%s: reloading the page after the restart", self.controller.title)
        self.hass.async_create_task(
            browser_mod.reload_page(self.hass, links.browser_id)
        )
