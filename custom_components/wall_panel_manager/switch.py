"""Switch platform: each panel's on/off settings.

In:  the person flipping one (dashboard or device page)
Out: one PanelController attribute per switch, then a fresh pass through the
     graph so anything that depends on it (e.g. live WallPanel settings)
     updates straight away

Each setting is one entry in SETTINGS: adding a setting means adding a line
there, a controller attribute in pipeline.py, and a name in strings.json.
They are switches rather than Configure fields so they can be flipped from a
dashboard without reloading the integration. Each remembers its state across
restarts. Knock and photos start off; reload after restart starts on.

- Knock at night (night_knock): this panel knocks for camera alerts in night
  mode too. Alert automations read the switch state until the knock itself
  moves into this integration.
- Photos at night (night_photos): the screensaver keeps showing photos in
  night mode. Off = black background with the clock and alerts only.
- Reload after restart (reload_after_restart): reload the panel's page once
  after each Home Assistant restart (see restart_reload.py).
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

# Each key is both the translation key and the PanelController attribute;
# the value is the state before it was ever flipped.
SETTINGS = {
    "night_knock": False,
    "night_photos": False,
    "reload_after_restart": True,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WallPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    for subentry_id, controller in entry.runtime_data.items():
        async_add_entities(
            [
                SettingSwitch(controller, key, default)
                for key, default in SETTINGS.items()
            ],
            config_subentry_id=subentry_id,
        )


class SettingSwitch(PanelEntity, SwitchEntity, RestoreEntity):
    """One on/off panel setting, stored on the panel's controller."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller, key: str, default: bool) -> None:
        super().__init__(controller, key)
        self._key = key
        self._default = default

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self._set(self._default if last is None else last.state == STATE_ON)

    @property
    def is_on(self) -> bool:
        return bool(getattr(self.controller, self._key))

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._set(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._set(False)
        self.async_write_ha_state()

    def _set(self, value: bool) -> None:
        setattr(self.controller, self._key, value)
        self.controller.refresh()
