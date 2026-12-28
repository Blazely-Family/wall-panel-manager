"""Adapter: Browser Mod.

In:  a Browser Mod device id (picked in Configure)
Out: BrowserLinks - the browser id and the entities this integration reads
     (activity, path) and later plays sound on (player);
     navigate(), start_screensaver(), stop_screensaver() and reload_page()
     actions on that browser.

Browser Mod's entities are found by their unique id suffix on the device, so
renaming an entity in the UI doesn't break anything.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

_LOGGER = logging.getLogger(__name__)

BROWSER_MOD = "browser_mod"

# Unique id suffixes Browser Mod gives its per-browser entities.
_SUFFIX_ACTIVITY = "-activity"
_SUFFIX_PATH = "-browser_path"
_SUFFIX_PLAYER = "-player"

# Stops WallPanel's screensaver with its usual 3 s fade, if it is running.
_WALLPANEL = (
    'document.querySelector("home-assistant")?.shadowRoot'
    '?.querySelector("home-assistant-main")?.shadowRoot'
    '?.querySelector("wallpanel-view")'
)
_STOP_SCREENSAVER_JS = _WALLPANEL + "?.stopScreensaver(3);"

# Starts WallPanel's screensaver now, if WallPanel is running on this view.
_START_SCREENSAVER_JS = _WALLPANEL + "?.startScreensaver();"

# Reloads the page. Browser Mod's own refresh doesn't reload every browser
# (Firefox ignores it), but this works everywhere.
_RELOAD_PAGE_JS = "location.reload();"


@dataclass(frozen=True)
class BrowserLinks:
    """What one panel's Browser Mod device gives us."""

    device_id: str
    browser_id: str
    activity_entity: str | None
    path_entity: str | None
    player_entity: str | None


def resolve(hass: HomeAssistant, device_id: str) -> BrowserLinks | None:
    """Find the browser id and entities of a Browser Mod device."""
    device = dr.async_get(hass).async_get(device_id)
    if device is None:
        return None
    browser_id = next(
        (ident for (domain, ident) in device.identifiers if domain == BROWSER_MOD),
        None,
    )
    if browser_id is None:
        return None

    found: dict[str, str] = {}
    for entry in er.async_entries_for_device(er.async_get(hass), device_id):
        if entry.platform != BROWSER_MOD:
            continue
        uid = (entry.unique_id or "").lower()
        for suffix in (_SUFFIX_ACTIVITY, _SUFFIX_PATH, _SUFFIX_PLAYER):
            if uid.endswith(suffix):
                found[suffix] = entry.entity_id
    return BrowserLinks(
        device_id=device_id,
        browser_id=browser_id,
        activity_entity=found.get(_SUFFIX_ACTIVITY),
        path_entity=found.get(_SUFFIX_PATH),
        player_entity=found.get(_SUFFIX_PLAYER),
    )


async def navigate(hass: HomeAssistant, browser_id: str, path: str) -> None:
    """Send the browser to a dashboard path."""
    await hass.services.async_call(
        BROWSER_MOD,
        "navigate",
        {"browser_id": [browser_id], "path": path},
        blocking=False,
    )


async def stop_screensaver(hass: HomeAssistant, browser_id: str) -> None:
    """Stop WallPanel's screensaver on the browser, if it is running."""
    await hass.services.async_call(
        BROWSER_MOD,
        "javascript",
        {"browser_id": [browser_id], "code": _STOP_SCREENSAVER_JS},
        blocking=False,
    )


async def start_screensaver(hass: HomeAssistant, browser_id: str) -> None:
    """Start WallPanel's screensaver on the browser now."""
    await hass.services.async_call(
        BROWSER_MOD,
        "javascript",
        {"browser_id": [browser_id], "code": _START_SCREENSAVER_JS},
        blocking=False,
    )


async def reload_page(hass: HomeAssistant, browser_id: str) -> None:
    """Reload the browser's page."""
    await hass.services.async_call(
        BROWSER_MOD,
        "javascript",
        {"browser_id": [browser_id], "code": _RELOAD_PAGE_JS},
        blocking=False,
    )
