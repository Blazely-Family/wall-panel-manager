"""Node: a panel's inputs -> its mode.

In:  PanelInputs (below)
Out: "day", "evening" or "night"

Rules, in order:
1. Night mode off for this panel, or night not allowed at this time
   (night_window node): the time band.
2. Already in night: stays night while the room is still dark or the house
   night entity is on.
3. Not yet in night: goes to night when the house night entity is on, or the
   room is dark and the panel has been untouched for untouched_wait seconds.
4. Otherwise the time band.
"""

from __future__ import annotations

from dataclasses import dataclass

NIGHT = "night"


@dataclass(frozen=True)
class ModeInputs:
    """Everything the mode decision needs, as plain values."""

    band: str  # "day" or "evening", from the band node
    night_enabled: bool
    night_allowed: bool  # from the night_window node
    was_night: bool
    dark: bool  # from the dark node
    untouched_for: float  # seconds since the panel was last touched
    untouched_wait: float  # seconds required before night starts
    house_night: bool  # optional house-wide night entity is on


def next_mode(i: ModeInputs) -> str:
    """Return the panel's mode."""
    if not i.night_enabled or not i.night_allowed:
        return i.band
    if i.was_night:
        return NIGHT if (i.dark or i.house_night) else i.band
    if i.house_night:
        return NIGHT
    if i.dark and i.untouched_for >= i.untouched_wait:
        return NIGHT
    return i.band
