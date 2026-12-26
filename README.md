<p align="center">
  <img src="assets/icon.png" alt="ALX Scrcpy Icon" width="96" height="96" />
</p>

<h1 align="center">ALX Scrcpy</h1>

<p align="center">
  A lightweight visual crop & quick-launch GUI for <a href="https://github.com/Genymobile/scrcpy">scrcpy</a> built with Python and PySide6.<br/>
  Capture your Android screen, draw a crop box visually, and mirror only that exact region with one click.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52?logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" />
</p>

## Why I Built This

`scrcpy --crop width:height:x:y` is incredibly useful when you only want to mirror a specific region of your phone (such as a QR code, a live widget, or a specific app panel) while keeping the phone screen off (`-S`). Calculating exact pixel coordinates manually every time, however, is slow and tedious.

**ALX Scrcpy** gives you an instant visual workflow: grab a live screenshot directly into memory via `adb`, drag a rectangle over the exact area you want, preview it zoomed in, and launch `scrcpy` cropped to those coordinates.

## Features

- **Visual Drag-to-Crop**: Draw a selection rectangle directly on your captured Android screen with a real-time zoomed preview pane.
- **Zero Temp Files**: Captures screenshots in memory via `adb exec-out screencap -p` — leaves no leftover files on your phone or PC.
- **One-Click Modes**: Launch **Selected Crop** (with phone screen off `-S`), **Full Screen**, or **QR Mode** (auto-centered square crop).
- **Auto-Detection**: Automatically finds `scrcpy` and `adb` from a local `scrcpy/` folder or your system `PATH` (works on Windows, macOS, and Linux).
- **Clean Dark UI**: Distraction-free dark interface with live coordinate readout in the status bar.

## Screenshot

<!-- Replace assets/screenshot.png with a fresh screenshot of ALX Scrcpy before pushing -->
![ALX Scrcpy Screenshot](assets/screenshot.png)

## Prerequisites

- An Android device with **USB Debugging** enabled.
- [**scrcpy**](https://github.com/Genymobile/scrcpy/releases) (includes `adb`).

## Download (Windows)

1. Go to the [**Releases**](https://github.com/yousefasamir71/alx-scrcpy/releases) page.
2. Download `ALX_Scrcpy.exe` from the latest release.
3. Connect your phone via USB and run the app.

## Run from Source (Windows / macOS / Linux)

```bash
git clone https://github.com/yousefasamir71/alx-scrcpy.git
cd alx-scrcpy
pip install -r requirements.txt
```

Make sure `scrcpy` and `adb` are either in your system `PATH` or extracted into a `scrcpy/` folder inside the project directory, then run:

```bash
python alx_scrcpy.py
```

## Build Standalone Executable (Windows)

1. Extract the official Windows release of `scrcpy` into a `scrcpy/` folder inside the project root (optional — `ALX_Scrcpy.spec` will bundle it automatically if present).
2. Run PyInstaller:

```bash
pip install pyinstaller
pyinstaller ALX_Scrcpy.spec
```

The executable will be generated in `dist/ALX_Scrcpy.exe`.

## Credits & License

- **ALX Scrcpy** is licensed under the [MIT License](LICENSE).
- Powered by [scrcpy](https://github.com/Genymobile/scrcpy) by Genymobile (licensed under the Apache License 2.0).

---

Built by [Yousef Ahmed Samir](https://github.com/yousefasamir71) · More free tools at [yousef.alxfff.com/app-store](https://yousef.alxfff.com/app-store)
