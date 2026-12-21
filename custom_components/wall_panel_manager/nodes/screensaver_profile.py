"""Node: mode and camera -> which WallPanel profile the panel should use.

In:  mode, what night mode shows, the night profile name, and the camera
     profile currently asked for (empty when no camera is showing)
Out: a WallPanel profile name, or "none" for the panel's normal screensaver

WallPanel reads this through its profile_entity setting and applies the
matching profile on top of the panel's own one.

Rules:
- A camera always wins: security comes first, day or night.
- Night mode on a panel whose night shows the screensaver: the night profile.
- Otherwise: none (normal photos).
"""

from __future__ import annotations

NIGHT = "night"
SCREENSAVER = "screensaver"
NONE = "none"


def profile_for(
    mode: str, night_shows: str, night_profile: str, camera: str | None
) -> str:
    """Return the WallPanel profile name the panel should be using."""
    if camera:
        return camera
    if mode == NIGHT and night_shows == SCREENSAVER and night_profile:
        return night_profile
    return NONE
