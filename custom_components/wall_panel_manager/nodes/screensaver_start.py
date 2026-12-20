"""Node: should the panel's screensaver be started now?

In:  mode, what night mode shows, seconds untouched, the wait, and whether
     it was already started since the last touch
Out: True when the screensaver should be started

Only used when night mode shows the screensaver. WallPanel would start it
on its own after its idle time; at night we want it sooner, after the same
"untouched for" wait that night mode uses. It is started once per touch: if
someone wakes the panel, it starts again once they've left it alone.
"""

from __future__ import annotations

NIGHT = "night"
SCREENSAVER = "screensaver"


def should_start(
    mode: str,
    night_shows: str,
    untouched_for: float,
    wait: float,
    started_since_touch: bool,
) -> bool:
    """True when it's night, the panel has been left alone, and not yet started."""
    return (
        mode == NIGHT
        and night_shows == SCREENSAVER
        and untouched_for >= wait
        and not started_since_touch
    )
