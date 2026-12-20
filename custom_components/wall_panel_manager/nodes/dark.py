"""Node: light level -> Dark, with hysteresis and an exit hold.

In:  was_dark (bool), lux (float | None), enter_below (float),
     exit_above (float), bright_for (seconds the lux has been at or above
     exit_above, or None if it isn't), exit_hold (seconds)
Out: is_dark (bool)

Dark turns on at or below enter_below straight away. It turns off only once
the lux has stayed at or above exit_above for exit_hold seconds, so a
passing headlight or phone screen doesn't wake the panel. In between, the
previous value holds. An unknown lux keeps the previous value.
"""

from __future__ import annotations


def next_dark(
    was_dark: bool,
    lux: float | None,
    enter_below: float,
    exit_above: float,
    bright_for: float | None,
    exit_hold: float,
) -> bool:
    """Return whether the room counts as dark now."""
    if lux is None:
        return was_dark
    if lux <= enter_below:
        return True
    if was_dark and lux >= exit_above:
        return not (bright_for is not None and bright_for >= exit_hold)
    return was_dark
