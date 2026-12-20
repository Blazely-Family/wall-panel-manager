"""Sensor platform: each panel's Mode (day, evening or night)."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WallPanelConfigEntry
from .const import MODES
from .entity import PanelEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WallPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    for subentry_id, controller in entry.runtime_data.items():
        async_add_entities(
            [ModeSensor(controller)], config_subentry_id=subentry_id
        )


class ModeSensor(PanelEntity, SensorEntity):
    """The panel's current mode."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = MODES

    def __init__(self, controller) -> None:
        super().__init__(controller, "mode")

    @property
    def native_value(self) -> str:
        return self.controller.mode
