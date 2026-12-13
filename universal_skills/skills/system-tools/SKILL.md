---
name: system-tools
description: >-
  Hardware and OS-level operations including capturing screenshots, webcam photos,
  Bluetooth management, and remote-controlling tmux sessions.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '90c9f6e1085b6a7ad99b5af76661c7f59f7d97eb96c8205fa506fef3091b8c91'
  version: '1.9.0'
  author: Knuckles-Team
  domain: system
  skill_type: skill
  tags: [os, hardware, screenshot, webcam, bluetooth, tmux, system]
---
# System Tools

## Overview

This skill combines various low-level operating system and hardware interaction tools.

<!-- spec:begin -->
## Goal

Hardware and OS-level operations including capturing screenshots, webcam photos, Bluetooth management, and remote-controlling tmux sessions.

## Steps

1. Pick the capability (tmux, screenshot, webcam or Bluetooth) and confirm its script exists with `ls scripts/`.
   - Run: `ls scripts/`
   - Verify: The named script is listed, such as `find-sessions.sh`, `wait-for-text.sh` or `take_screenshot.py`.
2. For tmux, list sessions with `scripts/find-sessions.sh -q <name>`.
   - Run: `scripts/find-sessions.sh -q <name>`
   - Verify: The target session appears in the output before sending keystrokes.
3. Wait for output instead of sleeping with `scripts/wait-for-text.sh -t <session:window.pane> -p '<pattern>' -T 30`.
   - Run: `scripts/wait-for-text.sh -t <session:window.pane> -p '<pattern>' -T 30`
   - Verify: The script exits 0 on a match.
4. For a screenshot, run `python3 scripts/take_screenshot.py --path /var/tmp/shot.png --mode temp`.
   - Run: `python3 scripts/take_screenshot.py --path /var/tmp/shot.png --mode temp`
   - Verify: With `ls -l /var/tmp/shot.png` that a non-empty PNG was written.
5. Inspect the result with `tmux capture-pane -p -t <session:window.pane>` for a session, or open the saved PNG for a screenshot.
   - Run: `tmux capture-pane -p -t <session:window.pane>`
   - Verify: You read that output before claiming a GUI or session state.

## Outputs

- You read that output before claiming a GUI or session state.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The named script is listed, such as `find-sessions.sh`, `wait-for-text.sh` or `take_screenshot.py` | Pass `-L <socket-name>` or `-S <socket-path>`, or scan with `-A` |
| Step 2 fails | The check did not hold: The target session appears in the output before sending keystrokes | Pass `-L <socket-name>` or `-S <socket-path>`, or scan with `-A` |
| Step 3 fails | The check did not hold: The script exits 0 on a match | Raise `-T`, widen `-l`, or use `-F` for a literal string, after checking the pane text |
| Step 4 fails | The check did not hold: With `ls -l /var/tmp/shot.png` that a non-empty PNG was written | Stop, read the output of `python3 scripts/take_screenshot.py --path /var/tmp/shot.png --mode temp`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: You read that output before claiming a GUI or session state | Stop, read the output of `tmux capture-pane -p -t <session:window.pane>`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `find-sessions.sh` lists nothing | Wrong tmux socket | Pass `-L <socket-name>` or `-S <socket-path>`, or scan with `-A` |
| `wait-for-text.sh` times out | Pattern never appeared in the pane history | Raise `-T`, widen `-l`, or use `-F` for a literal string, after checking the pane text |
| Screenshot is blank or fails on Linux | No display or screenshot tool available | Run it inside a graphical session, or use the platform script (`take_screenshot.ps1` on Windows) |
| macOS capture is denied | Screen recording permission missing | Run `scripts/ensure_macos_permissions.sh` and grant access in system settings |

## Capabilities/Tools

### 1. Tmux Controller (`scripts/tmux.py` or `scripts/tmux.sh`)
Remote-control tmux sessions for interacting with interactive TUIs/CLIs. You can send keystrokes and scrape pane outputs without attaching to the session directly.
- Useful when you need to let a blocking process run in the background while still observing its output.

### 2. Screenshot Utilities
Capture full screen, specific windows, or regions.
- Excellent for visual confirmation of GUI states or debugging headless browser issues when standard Playwright screenshots fail.

### 3. Webcam Snapshot (`scripts/camsnap.sh` or `scripts/camsnap.py`)
Take quick snapshots from connected webcams (video0, etc.) for visual validation of physical environments where required.

### 4. Bluetooth Manager (`scripts/blucli.py` or `scripts/blucli.sh`)
CLI interfaces to pair, connect, and debug Bluetooth peripherals securely.
