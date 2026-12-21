"""Switch platform: each panel's "Knock at night" setting.

In:  the person flipping it (dashboard or device page)
Out: PanelController.night_knock, plus the switch state that alert
     automations can read until the knock itself moves into this integration

Kept as a switch rather than a Configure field so it can be flipped from a
dashboard without reloading the integration. It remembers its state across
restarts and starts off.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import WallPanelConfigEntry
from .entity import PanelEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WallPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    for subentry_id, controller in entry.runtime_data.items():
        async_add_entities(
            [NightKnockSwitch(controller)], config_subentry_id=subentry_id
        )


class NightKnockSwitch(PanelEntity, SwitchEntity, RestoreEntity):
    """On: this panel knocks for camera alerts in night mode too."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller) -> None:
        super().__init__(controller, "night_knock")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self.controller.night_knock = last is not None and last.state == STATE_ON

    @property
    def is_on(self) -> bool:
        return self.controller.night_knock

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.controller.night_knock = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.controller.night_knock = False
        self.async_write_ha_state()
