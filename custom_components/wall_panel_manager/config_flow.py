"""Config flows: the hub, its options, and the "Add panel" sub-entry.

In:  what the person fills in on HA's standard forms
Out: the hub entry (day and evening start) and one sub-entry per panel

Forms are built from HA's own selectors so they look like any other
integration. Each form's fields are listed once, in a schema builder, and
reused for both adding and reconfiguring.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import selector

from .const import (
    CONF_BROWSER_DEVICE,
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
    CONF_NOT_BEFORE,
    CONF_STOP_SCREENSAVER,
    CONF_UNTOUCHED,
    DEFAULT_DAY_START,
    DEFAULT_EVENING_START,
    DEFAULTS,
    DOMAIN,
    SECTION_NAVIGATION,
    SECTION_NIGHT,
    SECTION_PANEL,
    SUBENTRY_PANEL,
)

_TIME = selector.TimeSelector()
_TEXT = selector.TextSelector()


def _number(minimum: float, maximum: float, step: float, unit: str):
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=minimum,
            max=maximum,
            step=step,
            unit_of_measurement=unit,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _opt(key: str, current: dict[str, Any]) -> vol.Optional:
    """An optional field that keeps its current value when reconfiguring."""
    if current.get(key) not in (None, ""):
        return vol.Optional(key, description={"suggested_value": current[key]})
    return vol.Optional(key)


# ---- hub -----------------------------------------------------------------


def _hub_schema(current: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(
                CONF_DAY_START, default=current.get(CONF_DAY_START, DEFAULT_DAY_START)
            ): _TIME,
            vol.Required(
                CONF_EVENING_START,
                default=current.get(CONF_EVENING_START, DEFAULT_EVENING_START),
            ): _TIME,
        }
    )


class WallPanelManagerFlow(ConfigFlow, domain=DOMAIN):
    """Sets up the one hub."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Wall Panel Manager", data=user_input)
        return self.async_show_form(step_id="user", data_schema=_hub_schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HubOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        return {SUBENTRY_PANEL: PanelSubentryFlow}


class HubOptionsFlow(OptionsFlow):
    """Configure on the hub: day and evening start."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = dict(self.config_entry.options or self.config_entry.data)
        return self.async_show_form(step_id="init", data_schema=_hub_schema(current))


# ---- panel ---------------------------------------------------------------


def _panel_schema(data: dict[str, Any]) -> vol.Schema:
    """The Add panel / Configure form, in three sections."""
    p = data.get(SECTION_PANEL, {})
    n = data.get(SECTION_NIGHT, {})
    g = data.get(SECTION_NAVIGATION, {})

    def d(sec: dict[str, Any], key: str) -> Any:
        return sec.get(key, DEFAULTS.get(key))

    panel = vol.Schema(
        {
            vol.Required(
                CONF_BROWSER_DEVICE, default=p.get(CONF_BROWSER_DEVICE, vol.UNDEFINED)
            ): selector.DeviceSelector(
                selector.DeviceSelectorConfig(integration="browser_mod")
            ),
            vol.Required(
                CONF_HOME_PATH, default=p.get(CONF_HOME_PATH, vol.UNDEFINED)
            ): _TEXT,
            _opt(CONF_LUX_ENTITY, p): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor")
            ),
        }
    )
    night = vol.Schema(
        {
            vol.Required(CONF_NIGHT_ENABLED, default=d(n, CONF_NIGHT_ENABLED)): (
                selector.BooleanSelector()
            ),
            _opt(CONF_NIGHT_PATH, n): _TEXT,
            vol.Required(CONF_ENTER_LUX, default=d(n, CONF_ENTER_LUX)): _number(
                0, 500, 0.5, "lx"
            ),
            vol.Required(CONF_EXIT_LUX, default=d(n, CONF_EXIT_LUX)): _number(
                0, 500, 0.5, "lx"
            ),
            vol.Required(CONF_EXIT_HOLD, default=d(n, CONF_EXIT_HOLD)): _number(
                0, 600, 1, "s"
            ),
            vol.Required(CONF_UNTOUCHED, default=d(n, CONF_UNTOUCHED)): _number(
                0, 3600, 1, "s"
            ),
            _opt(CONF_NOT_BEFORE, n): _TIME,
            _opt(CONF_ENDS_BY, n): _TIME,
            _opt(CONF_HOUSE_NIGHT, n): selector.EntitySelector(
                selector.EntitySelectorConfig(
                    domain=["binary_sensor", "input_boolean", "switch", "alarm_control_panel"]
                )
            ),
        }
    )
    navigation = vol.Schema(
        {
            vol.Required(CONF_IDLE_RETURN, default=d(g, CONF_IDLE_RETURN)): _number(
                0, 240, 1, "min"
            ),
            vol.Optional(
                CONF_LEAVE_ALONE, default=d(g, CONF_LEAVE_ALONE)
            ): _TEXT,
            vol.Required(
                CONF_STOP_SCREENSAVER, default=d(g, CONF_STOP_SCREENSAVER)
            ): selector.BooleanSelector(),
        }
    )
    return vol.Schema(
        {
            vol.Required(SECTION_PANEL): section(panel, {"collapsed": False}),
            vol.Required(SECTION_NIGHT): section(night, {"collapsed": False}),
            vol.Required(SECTION_NAVIGATION): section(navigation, {"collapsed": True}),
        }
    )


def _validate(user_input: dict[str, Any]) -> dict[str, str]:
    """Field errors, keyed by section."""
    errors: dict[str, str] = {}
    night = user_input.get(SECTION_NIGHT, {})
    if night.get(CONF_EXIT_LUX, 0) < night.get(CONF_ENTER_LUX, 0):
        errors[SECTION_NIGHT] = "exit_below_enter"
    if night.get(CONF_NIGHT_ENABLED) and not night.get(CONF_NIGHT_PATH):
        errors[SECTION_NIGHT] = "night_path_needed"
    if not str(user_input.get(SECTION_PANEL, {}).get(CONF_HOME_PATH, "")).startswith("/"):
        errors[SECTION_PANEL] = "path_must_start_with_slash"
    return errors


class PanelSubentryFlow(ConfigSubentryFlow):
    """Add panel, and Configure on an existing panel."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(
                    title=self._title(user_input), data=user_input
                )
        return self.async_show_form(
            step_id="user",
            data_schema=_panel_schema(user_input or {}),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        subentry = self._get_reconfigure_subentry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_update_and_abort(
                    self._get_entry(),
                    subentry,
                    title=self._title(user_input),
                    data=user_input,
                )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_panel_schema(user_input or dict(subentry.data)),
            errors=errors,
        )

    def _title(self, user_input: dict[str, Any]) -> str:
        """Name the panel after its Browser Mod device."""
        device_id = user_input.get(SECTION_PANEL, {}).get(CONF_BROWSER_DEVICE)
        device = dr.async_get(self.hass).async_get(device_id) if device_id else None
        if device is None:
            return "Wall panel"
        return device.name_by_user or device.name or "Wall panel"
