"""Binary sensor platform: each panel's Dark (room counts as dark)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WallPanelConfigEntry
from .entity import PanelEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WallPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    for subentry_id, controller in entry.runtime_data.items():
        async_add_entities([DarkSensor(controller)], config_subentry_id=subentry_id)


class DarkSensor(PanelEntity, BinarySensorEntity):
    """On while the panel's room counts as dark."""

    def __init__(self, controller) -> None:
        super().__init__(controller, "dark")

    @property
    def is_on(self) -> bool:
        return self.controller.dark

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"lux": self.controller.lux}
