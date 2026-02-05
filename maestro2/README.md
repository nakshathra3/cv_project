# Maestro2: Hand Gesture Music Controller (Python)

This mini app uses your webcam + hand gestures to control music playback system-wide.

## Gestures
- **Open palm (5 fingers)** → Play/Pause
- **Index finger only** → Next track
- **Index + middle fingers** → Previous track
- **Thumb up only** → Volume up
- **Thumb down only** → Volume down

> Tip: keep your hand centered and well-lit for better tracking.

## Setup
```bash
cd maestro2
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
python app.py
```

Press **q** in the video window to quit.

## Notes
- The app sends media keys using `pyautogui`, so your OS/media player must support them.
- On Linux, media key support can vary by desktop environment.
- If webcam doesn't open, check camera permissions.
