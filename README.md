# Tekken 3 AI Fighter — Background Starter

Windows 11 Python project for offline Tekken 3 experimentation.

## Important current capabilities

- Runs without OpenCV preview windows.
- Searches for a game window whose title contains `Tekken` (including `Tekken AI`).
- Captures only that window rectangle.
- Measures basic visual activity.
- Stores observations in SQLite.
- Prevents accidental duplicate instances.
- Keyboard input is disabled by default.

## Important limitation

This is a calibrated starter foundation, not a finished winning AI. The current
analyzer does not identify characters, health bars, attacks, blocks, rounds, or
the opponent's exact position. The current brain deliberately chooses no
combat input until screenshots and the exact game's controls are calibrated.
A generic pixel heuristic cannot reliably infer those states across different
Tekken 3 PC releases.

## Requirements

- Windows 10/11
- Python 3.11 (64-bit recommended)
- Tekken 3 PC version running in a visible window

## Install

1. Extract the ZIP.
2. Double-click `install.bat`.
3. Open Tekken 3 and leave it at the gameplay screen.
4. Run `run_background.bat`.

Or from PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
python main.py
```

## Configuration

Edit `config.py`. Your supplied settings and key mapping are included.
`DRY_RUN = True` is intentionally the safe default. The program will not send
game keys in this mode.

The window title hint may need to be changed if your game's title bar differs.

## Calibration steps

1. Run the bot in dry-run mode.
2. Confirm the log says the correct Tekken 3 window was found.
3. Capture and share a screenshot of the actual gameplay screen (including
   health bars and both fighters).
4. Confirm the game's in-game keyboard mapping.
5. Build and test the game-specific detector before enabling controller input.

## Stop

Press `Ctrl+C` in the terminal. The controller releases any keys it holds.

## Notes

- The `character: random` setting is retained as a target preference. Character
  selection is not automated yet because menus differ between game builds.
- `difficulty: adaptive` and `learning: true` are configuration targets. The
  database stores observations, but a trained adaptive policy is not included.
- Do not change `DRY_RUN` to `False` until the target window and key mapping are
  confirmed. The `--live` flag is also required to enable input.
