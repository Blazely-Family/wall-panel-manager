"""Node: time of day -> band.

In:  now (datetime.time), day_start (time), evening_start (time)
Out: "day" or "evening"

Day runs from day_start up to evening_start. Everything else (including
after midnight until day_start) is evening. Night is not a time band: it is
decided per panel by the mode node.
"""

from __future__ import annotations

from datetime import time

DAY = "day"
EVENING = "evening"


def band_for(now: time, day_start: time, evening_start: time) -> str:
    """Return the band the clock is in."""
    if day_start <= evening_start:
        return DAY if day_start <= now < evening_start else EVENING
    # Odd setup where "day" wraps past midnight.
    return DAY if (now >= day_start or now < evening_start) else EVENING
