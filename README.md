# Porsche Desktop Pet

A lightweight Windows desktop companion built with Python (`tkinter` and Pillow) that drives a Porsche across the bottom of your screen in response to your mouse cursor, complete with visual effects, selectable road environments, ghost replays, and run statistics.

## Features

- **Cursor-Reactive Driving:** Move your mouse within 70 px of the car to launch and accelerate across the screen; move away to brake to a stop.
- **Selectable Environments:** Switch between **Garage**, **Highway**, **Track** (animated scrolling markings), and **Off**.
- **Visual Effects:** Toggleable **Headlights**, **Tire Smoke**, **Exhaust Flame**, **Speed Effects**, and **Ghost Porsche** overlay.
- **Ghost Replay & Run Telemetry:** Records your fastest edge-to-edge run and replays a semi-transparent Ghost Porsche alongside cumulative stats (distance, edge turns, launches, and best run time).
- **Windows Startup Integration:** Optionally enable **Start with Windows** from the right-click menu (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).
- **Console-Free Launcher:** Launch silently via `start_porsche.vbs` using `pythonw.exe`.

## Project Structure

```text
porsche_desktop_pet_ultimate/
├── main.py            # Main Tkinter desktop overlay, physics, effects, menu, and stats
├── porsche.png        # Active car sprite loaded by main.py
├── porsche12.png      # Alternate Porsche image asset
├── start_porsche.vbs  # Silent Windows launcher (runs main.py with pythonw.exe)
├── README.md          # Project documentation
└── .gitignore         # Ignores __pycache__/ and runtime-generated settings.json
```

> **Note:** `settings.json` is created automatically at runtime by `main.py` to store preferences and statistics (`environment`, effect toggles, startup state, distance, launches, edge turns, and best run).

## Requirements

- **OS:** Windows (uses `tkinter` `-transparentcolor` and `winreg` for optional startup registration)
- **Python:** Python 3 with `tkinter`
- **Package:** `Pillow`

Install `Pillow` if it is not already installed:

```powershell
pip install pillow
```

## Getting Started

1. Clone the repository:

   ```powershell
   git clone https://github.com/gurugokul-afk/desktopMatePorsche.git
   cd desktopMatePorsche
   ```

2. Run from PowerShell / terminal:

   ```powershell
   python main.py
   ```

3. Or launch silently without a console window by double-clicking `start_porsche.vbs` (it checks `%LocalAppData%\Programs\Python\Python314\pythonw.exe` and falls back to `pythonw.exe` on `PATH`).

## Controls

### Mouse

- **Hover near the Porsche:** Accelerates the car forward.
- **Move cursor away:** Gently brakes the car to a stop.
- **Right-click the Porsche:** Opens the **Porsche Menu** to switch environments, toggle effects, view or reset statistics, toggle **Start with Windows**, or exit.

### Keyboard

| Key | Action |
| --- | --- |
| `E` | Cycle environment (`Garage` → `Highway` → `Track` → `Off`) |
| `G` | Toggle **Ghost Porsche** ON/OFF |
| `Esc` | Exit the application |
