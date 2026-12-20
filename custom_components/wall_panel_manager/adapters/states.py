"""Adapter: reading entity states as plain values.

In:  hass + an entity id
Out: a float, a bool or a number of seconds - never an HA State object, so the
     nodes only ever see plain values.
"""

from __future__ import annotations

from datetime import datetime

from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant


def as_float(hass: HomeAssistant, entity_id: str | None) -> float | None:
    """The entity's state as a number, or None when it has none."""
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
        return None
    try:
        return float(state.state)
    except ValueError:
        return None


def is_on(hass: HomeAssistant, entity_id: str | None) -> bool:
    """True when the entity is on (or, for an alarm panel, armed for night).

    Any state named in the house night setting counts: "on" for switches and
    binary sensors, "armed_night" for alarm panels.
    """
    if not entity_id:
        return False
    state = hass.states.get(entity_id)
    return state is not None and state.state in (STATE_ON, "armed_night")


def as_text(hass: HomeAssistant, entity_id: str | None) -> str | None:
    """The entity's state as text, or None when it has none."""
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
        return None
    return state.state


def seconds_since_change(
    hass: HomeAssistant, entity_id: str | None, now: datetime
) -> float:
    """Seconds since the entity last changed state; 0 if it can't be read."""
    if not entity_id:
        return 0.0
    state = hass.states.get(entity_id)
    if state is None:
        return 0.0
    return max(0.0, (now - state.last_changed).total_seconds())


def last_changed(hass: HomeAssistant, entity_id: str | None) -> datetime | None:
    """When the entity last changed state, or None if it can't be read."""
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    return state.last_changed if state is not None else None
