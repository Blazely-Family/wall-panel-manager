"""Node: is night mode allowed at this time of day?

In:  now (time), not_before (time | None), ends_by (time | None),
     day_start (time), evening_start (time)
Out: allowed (bool)

Night is blocked during one daytime window and allowed the rest of the day:

- the block starts at ends_by (the morning cut-off), or at day_start if the
  panel has no cut-off of its own;
- the block ends at not_before (the earliest night may start), or at
  evening_start if the panel has no limit of its own.

With neither set on the panel, night is allowed at any time, so a room that
is dark at noon (blinds down) still goes to night mode.
"""

from __future__ import annotations

from datetime import time


def in_window(now: time, start: time, end: time) -> bool:
    """True when now is in [start, end); the window may wrap past midnight."""
    if start <= end:
        return start <= now < end
    return now >= start or now < end


def night_allowed(
    now: time,
    not_before: time | None,
    ends_by: time | None,
    day_start: time,
    evening_start: time,
) -> bool:
    """Return whether the panel may be in night mode at this time."""
    if not_before is None and ends_by is None:
        return True
    block_start = ends_by if ends_by is not None else day_start
    block_end = not_before if not_before is not None else evening_start
    return not in_window(now, block_start, block_end)
