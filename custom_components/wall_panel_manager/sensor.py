"""Sensor platform: each panel's Mode and Screensaver profile.

Mode: day, evening or night.
Screensaver profile: the WallPanel profile the panel should use right now
(a camera, the night profile, or "none"). Point WallPanel's profile_entity
at it. Its `wallpanel` attribute holds live WallPanel options (see
nodes/wallpanel_settings.py); point WallPanel's config_entity at the same
sensor to use them.
"""

from __future__ import annotations

from typing import Any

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
            [ModeSensor(controller), ProfileSensor(controller)],
            config_subentry_id=subentry_id,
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


class ProfileSensor(PanelEntity, SensorEntity):
    """The WallPanel profile this panel should be showing, plus live options."""

    # Live options change with every mode flip; no need to keep them in history.
    _unrecorded_attributes = frozenset({"wallpanel"})

    def __init__(self, controller) -> None:
        super().__init__(controller, "screensaver_profile")

    @property
    def native_value(self) -> str:
        return self.controller.profile

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"wallpanel": dict(self.controller.wallpanel)}
