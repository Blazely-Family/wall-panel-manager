# Wall Panel Manager

A Home Assistant integration that looks after dashboard wall panels, one panel at a time.

Each panel is added with **Add panel** and gets its own device. The integration decides whether the panel is in **day**, **evening** or **night** mode, and moves it between its home view and a night view.

Release 0.1 covers panels and night mode. Motion camera pop-ups, a pop-up sound, and doorbell/announcement routing per panel are planned for the next releases.

## What you need

- [Browser Mod](https://github.com/thomasloven/hass-browser_mod) on each panel's browser
- A light sensor for each panel's room if you want night mode to follow the room light (any `sensor` reporting lux)
- Optional: [WallPanel](https://github.com/j-a-n/lovelace-wallpanel), whose screensaver is stopped before each move

## Install

1. Add this repository to HACS (or the Marketplace) as a custom **Integration** repository and download it.
2. Restart Home Assistant.
3. **Settings > Devices & services > Add integration > Wall Panel Manager.** Set when day and evening start.
4. On the integration page, press **Add panel** for each panel.

## Settings

**Hub (Configure on the main entry)**

| Setting | Default | What it does |
| --- | --- | --- |
| Day starts | 07:00 | Start of the day band |
| Evening starts | 20:00 | Start of the evening band, which runs until day starts |

**Each panel (Add panel, or Configure on the panel)**

| Section | Setting | Default | What it does |
| --- | --- | --- | --- |
| Panel | Browser Mod device | | The panel's browser; its touch, page and player entities are found from it |
| Panel | Home view | | Dashboard path the panel returns to, e.g. `/panels/hallway` |
| Panel | Light sensor | | Room light level in lux |
| Night mode | Use night mode | on | |
| Night mode | Night shows | Night view | **Night view**: the panel navigates to a night dashboard. **Screensaver**: it stays where it is and WallPanel's screensaver starts with the night profile |
| Night mode | Night view | | Dashboard path shown in night mode, e.g. `/panels/night` (night view only) |
| Night mode | Dark at or below | 5 lx | The room counts as dark at or below this |
| Night mode | Light at or above / Light for | 10 lx / 15 s | It counts as light again once it stays at or above this level for this long |
| Night mode | Untouched for | 30 s | Night mode waits until nobody has touched the panel for this long |
| Night mode | Night not before | none | Earliest time night mode may start |
| Night mode | Night always ends by | none | Morning cut-off |
| Night mode | House night entity | none | When it is on (or an alarm panel is armed for night), the panel goes to night mode too |
| Screensaver | Night profile | `night` | WallPanel profile used in night mode when night shows the screensaver |
| Screensaver | Camera profile from | none | An entity whose state names a WallPanel camera profile while a camera alert is showing; it wins over the night profile |
| Navigation | Return home after | 5 min | Minutes untouched on another view before going home; 0 turns it off |
| Navigation | Leave alone on | | Comma-separated paths the panel is never moved from, e.g. a lock screen |
| Navigation | Stop the screensaver when moving | on | Stops WallPanel's screensaver before each move |

## Entities on each panel's device

| Entity | Type | Meaning |
| --- | --- | --- |
| Mode | sensor (day, evening, night) | The panel's current mode |
| Dark | binary sensor | The room counts as dark; the `lux` attribute shows the reading used |
| Screensaver profile | sensor | The WallPanel profile the panel should use now: a camera, the night profile, or `none`. Set WallPanel's `profile_entity` to it. Its `wallpanel` attribute holds live WallPanel options (see below); set WallPanel's `config_entity` to the same sensor |
| Knock at night | switch (config) | Whether this panel should knock for camera alerts in night mode. Remembers its state; off at first |
| Photos at night | switch (config) | Whether the screensaver keeps showing photos in night mode. Off = black background with the clock and alerts. Remembers its state; off at first |
| Reload after restart | switch (config) | Reload the panel's page once after each Home Assistant restart. Remembers its state; on at first |

## Live WallPanel settings

WallPanel (4.70 or later) can take options from an entity attribute through `config_entity`, on top of the dashboard config and every profile, and it applies them straight away without reloading the panel. Each panel's **Screensaver profile** sensor publishes such an attribute, so a panel's own settings live on its device instead of in a dashboard profile:

```yaml
wallpanel:
  enabled: true
  profile_entity: sensor.hallway_panel_screensaver_profile   # camera profiles
  config_entity: sensor.hallway_panel_screensaver_profile    # live options
```

What the attribute holds today:

| When | `wallpanel` attribute |
| --- | --- |
| A camera profile is showing | `{}` (the camera profile decides) |
| Night mode, *Night shows* = Screensaver | `{"show_images": <Photos at night>}` |
| Otherwise | `{}` (the dashboard's normal settings) |

Because these options beat every profile, the integration publishes nothing while a camera is showing. If the sensor is missing or unavailable, WallPanel ignores it and uses the dashboard config.

## Rules

1. **Dark** turns on at or below *Dark at or below*, and off once the light stays at or above *Light at or above* for *Light for*.
2. **Mode** is night when night mode is on, the time allows it, and either the house night entity is on, or the room is dark and the panel has been untouched for *Untouched for*. It stays night while the room is dark or the house night entity is on. Otherwise it is the time band.
3. **Screensaver profile** is the camera profile while one is set, else the night profile while in night mode with *Night shows* = Screensaver, else `none`. Its **live settings** follow the table above.
4. **Starting the screensaver:** with *Night shows* = Screensaver, the screensaver is started once the panel has been untouched for *Untouched for* in night mode, and again after each touch.
5. **Reload after restart:** after Home Assistant restarts, a panel's page reconnects by itself but parts of it (an intercom card, for example) can stay dead until the page is reloaded. With *Reload after restart* on, each panel's page is reloaded once per start: once Home Assistant has been running for 60 s, the browser has been connected for 10 s and nobody is touching the panel. A panel that is asleep or offline during the restart is reloaded when it next connects. Reloading the integration from Configure does not reload the panels.
6. **Navigation:** in night mode the panel goes to the night view once untouched for *Untouched for*. Leaving night mode on the night view sends it home at once. Off the home view and untouched for *Return home after*, it goes home. Paths in *Leave alone on* are never touched.

## Code layout

The code is a node graph: small single-purpose modules with plain inputs and outputs, wired together in one place.

```
custom_components/wall_panel_manager/
  __init__.py        sets up one controller per panel, then the entities
  config_flow.py     hub form, hub options, Add panel / Configure panel forms
  const.py           names, config keys and defaults (no logic)
  pipeline.py        wiring: gathers inputs, runs the nodes, publishes, acts
  restart_reload.py  wiring: reloads each panel's page once after a restart
  entity.py          base entity: puts entities on the panel's own device
  sensor.py          Mode, Screensaver profile
  switch.py          per-panel on/off settings (Knock, Photos at night, Reload after restart)
  binary_sensor.py   Dark
  nodes/             pure rules, no Home Assistant imports
    band.py          clock -> day / evening
    dark.py          lux -> dark, with hysteresis and an exit hold
    night_window.py  clock -> is night mode allowed now
    mode.py          band + dark + touch + house night -> mode
    navigation.py    mode + where the panel is -> where it should go
    screensaver_profile.py  mode + camera -> WallPanel profile name
    screensaver_start.py    mode + touch -> start the screensaver now?
    wallpanel_settings.py   mode + camera + settings -> live WallPanel options
    restart_reload.py       time since start + browser connected -> reload now?
  adapters/          the only code that talks to Home Assistant
    browser_mod.py   finds a browser's entities; navigate; start/stop screensaver; reload
    states.py        reads entity states as plain values
tests/               one test file per node
```

Run the tests with `pytest tests`.

## Licence

MIT
