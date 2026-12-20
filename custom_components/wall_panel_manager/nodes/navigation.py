"""Node: mode and where the panel is -> where it should go.

In:  NavInputs (below)
Out: a path to navigate to, or None to leave the panel where it is

Rules:
- Panels on a "leave alone" path (lock screen, arm page) are never moved.
- Night: go to the night view once the panel has been untouched, and on
  its current path, for night_wait seconds (so someone using the panel at
  night isn't pulled away mid-tap).
- Leaving night while still on the night view: go home now.
- When night mode shows the screensaver instead of a view (night_uses_view
  False), night is treated like any other time: no night view, and a panel
  left on the night view goes home.
- Not night, off the home view, untouched for idle_return seconds and on
  that path for idle_return seconds: go home.
"""

from __future__ import annotations

from dataclasses import dataclass, field

NIGHT = "night"


@dataclass(frozen=True)
class NavInputs:
    """Everything the navigation decision needs, as plain values."""

    mode: str
    path: str | None
    home_path: str
    night_path: str
    untouched_for: float
    path_age: float
    night_wait: float  # seconds untouched before moving to the night view
    idle_return: float  # seconds; 0 turns idle return off
    leave_alone: tuple[str, ...] = field(default_factory=tuple)
    night_uses_view: bool = True


def _same(a: str, b: str) -> bool:
    return a.rstrip("/") == b.rstrip("/")


def target_path(i: NavInputs) -> str | None:
    """Return the path the panel should be sent to, or None."""
    if not i.path or not i.path.startswith("/"):
        return None
    if any(i.path.startswith(p) for p in i.leave_alone if p):
        return None
    on_night = bool(i.night_path) and _same(i.path, i.night_path)
    if i.mode == NIGHT and i.night_uses_view and i.night_path:
        if on_night:
            return None
        if i.untouched_for >= i.night_wait and i.path_age >= i.night_wait:
            return i.night_path
        return None
    if on_night:
        return i.home_path
    if (
        i.idle_return > 0
        and not _same(i.path, i.home_path)
        and i.untouched_for >= i.idle_return
        and i.path_age >= i.idle_return
    ):
        return i.home_path
    return None
