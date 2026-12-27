"""Node: should the panel's page be reloaded after Home Assistant restarted?

In:  whether the setting is on, whether it was already reloaded since this
     start, seconds since Home Assistant started (None when the integration
     was set up while Home Assistant was already running, e.g. after
     Configure), whether the browser is connected, how long it has been
     connected, and whether someone is touching the panel
Out: True when the page should be reloaded now

Why: after a Home Assistant restart a panel's page reconnects by itself, but
parts of it (for example the intercom) stay dead until the page is reloaded.
So each panel is reloaded once per start, once Home Assistant has been up for
a minute and the browser has been connected for a few seconds. A panel that
is asleep or offline during the restart is reloaded when it next connects.
"""

from __future__ import annotations

# Home Assistant must have been running this long, so integrations the page
# needs (cameras, media sources) have loaded.
SETTLE_AFTER_START = 60.0
# The browser must have been connected this long, so a reconnect has finished.
SETTLE_AFTER_CONNECT = 10.0


def should_reload(
    enabled: bool,
    already_reloaded: bool,
    since_start: float | None,
    connected: bool,
    connected_for: float,
    touched: bool,
) -> bool:
    """True once per Home Assistant start, when the panel is ready for it."""
    return (
        enabled
        and not already_reloaded
        and since_start is not None
        and since_start >= SETTLE_AFTER_START
        and connected
        and connected_for >= SETTLE_AFTER_CONNECT
        and not touched
    )
