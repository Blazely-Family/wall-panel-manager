"""Wall Panel Manager: per-panel mode and navigation for dashboard wall panels.

In:  the hub config entry, with one sub-entry per panel
Out: a PanelController per panel (pipeline.py) and its entities, plus a
     RestartReloader per panel (restart_reload.py)

Adding, changing or removing a panel reloads the entry, so every panel always
runs with the settings shown in Configure.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import SUBENTRY_PANEL
from .pipeline import PanelController
from .restart_reload import RestartReloader

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.SWITCH]

type WallPanelConfigEntry = ConfigEntry[dict[str, PanelController]]


async def async_setup_entry(hass: HomeAssistant, entry: WallPanelConfigEntry) -> bool:
    """Start one controller per panel, then the entities."""
    hub = dict(entry.options or entry.data)
    controllers: dict[str, PanelController] = {}
    for subentry_id, sub in entry.subentries.items():
        if sub.subentry_type != SUBENTRY_PANEL:
            continue
        controllers[subentry_id] = PanelController(
            hass, subentry_id, sub.title, dict(sub.data), hub
        )
    entry.runtime_data = controllers

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for controller in controllers.values():
        controller.start()
        reloader = RestartReloader(hass, controller)
        reloader.start()
        entry.async_on_unload(reloader.stop)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WallPanelConfigEntry) -> bool:
    """Stop the controllers and unload the entities."""
    for controller in entry.runtime_data.values():
        controller.stop()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _reload(hass: HomeAssistant, entry: WallPanelConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
