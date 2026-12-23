"""Node: mode, camera and the panel's own settings -> live WallPanel settings.

In:  mode, what night mode shows, the camera profile currently asked for
     (empty when no camera is showing), and the panel's "Photos at night"
     setting
Out: a dict of WallPanel options, published as the `wallpanel` attribute of
     the panel's Screensaver profile sensor

WallPanel reads this through its config_entity setting and applies it on top
of everything else (dashboard config and every profile), live, without a
reload. That is why this node must stay out of the way while a camera is
showing: anything it returned would also beat the camera profile.

Rules:
- A camera is showing: nothing (the camera profile decides).
- Night mode on a panel whose night shows the screensaver: show_images
  follows "Photos at night".
- Otherwise: nothing (the panel's normal dashboard settings).
"""

from __future__ import annotations

NIGHT = "night"
SCREENSAVER = "screensaver"


def settings_for(
    mode: str, night_shows: str, camera: str | None, night_photos: bool
) -> dict[str, object]:
    """Return the WallPanel options this panel should have on top right now."""
    if camera:
        return {}
    if mode == NIGHT and night_shows == SCREENSAVER:
        return {"show_images": bool(night_photos)}
    return {}
