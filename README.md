# Invisible OBS REC Status Overlay

[![Watch the demo on YouTube](https://img.youtube.com/vi/AyYgFwqb0pY/hqdefault.jpg)](https://youtu.be/AyYgFwqb0pY)

A lightweight overlay showing **OBS Studio** recording status (`RECORDING` / `NOT RECORDING` / `NO OBS`) via **OBS WebSocket**, with optional screen-capture exclusion (`WDA_EXCLUDEFROMCAPTURE`) and automatic exit when OBS closes.

## Compatibility

* **Supported OS:** Windows 10 (version 2004 or newer) and Windows 11 (64-bit), due to the Win32 `SetWindowDisplayAffinity` API (`WDA_EXCLUDEFROMCAPTURE`) and `RegisterHotKey` support.
* **Tested on:** Windows 11 Pro.

## Features

* **Live recording status:** Polls OBS WebSocket and updates text and color based on recording state.
* **Toggleable screen capture exclusion (`capture_overlay`):** Uses Win32 `SetWindowDisplayAffinity` (`WDA_EXCLUDEFROMCAPTURE` when `false`, `WDA_NONE` when `true`). Defaults to `false` so the overlay stays hidden from recordings unless you turn it on (e.g., for recording a tutorial).
* **Top-center placement & optional saved position (`save_position`):** Starts at the top center of the screen with a configurable `top_margin` and can be dragged with the left mouse button. When `save_position` is `true` (default `false`), it saves and restores the last user-set `window_x` and `window_y` coordinates.
* **Opacity cycle & global hotkey:** Cycles opacity (`1.0` → `0.5` → `0.25` → `0.0` → `1.0`) on right-click or via the global hotkey **`Ctrl + Alt + F10`** (works even when the overlay is at `0.0` opacity or another window/game has focus).
* **Auto-exit:** Closes automatically once OBS is unreachable for longer than `grace_seconds`.
* **JSON config with fallback:** Generates `overlay_config.json` on first run and falls back to safe defaults if the file is missing or contains invalid values.

## How to Run

1. **Enable OBS WebSocket:**
   In OBS, open **Tools → WebSocket Server Settings**, enable the server, and note the port (default `4455`) and password.
2. **Install the Python dependency (64-bit):**
   ```bash
   pip install obsws-python
   
3. Configure your password (and optional settings):
Run the script once to generate overlay_config.json, then fill in "obs_password", and optionally adjust "capture_overlay", "save_position", colors, or hotkey settings.

4. Launch via start_obs_overlay.bat:
The batch script starts the overlay in the background (pythonw) along with OBS Studio. You can also point a desktop shortcut to it.