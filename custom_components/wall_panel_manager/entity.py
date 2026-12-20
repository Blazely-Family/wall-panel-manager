"""Base entity: puts each panel's entities on that panel's own device.

In:  a PanelController
Out: device info (linked to the panel's Browser Mod device) and a refresh
     whenever the controller publishes new values
"""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .adapters.browser_mod import BROWSER_MOD
from .const import DOMAIN
from .pipeline import PanelController, signal_update


class PanelEntity(Entity):
    """An entity that belongs to one panel."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller: PanelController, key: str) -> None:
        self.controller = controller
        self._attr_unique_id = f"{controller.subentry_id}_{key}"
        self._attr_translation_key = key
        via = (
            (BROWSER_MOD, controller.links.browser_id) if controller.links else None
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, controller.subentry_id)},
            name=controller.title,
            manufacturer="Wall Panel Manager",
            model="Wall panel",
            via_device=via,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                signal_update(self.controller.subentry_id),
                self.async_write_ha_state,
            )
        )
