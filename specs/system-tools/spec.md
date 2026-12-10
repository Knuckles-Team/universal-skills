# US-SYSTEM-TOOLS — Screenshots, webcam photos, Bluetooth, remote tmux sessions

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/system-tools/`
Part: skills.library — Skill library
Depends-on: tmux.py/tmux.sh, take_screenshot.py, webcam.py, bluetooth.py, find-sessions.sh, wait-for-text.sh (scripts).
Code: `tests/test_system_tools.py`

## User Scanners & Testing

### User Story 1 - Control tmux sessions, take screenshots, webcam, Bluetooth (Priority: P1)

An operator needs hardware and OS-level operations: capture screenshots, take webcam photos, manage Bluetooth, and remotely control tmux sessions (list sessions, send keystrokes, scrape pane output, wait for text patterns).

**Acceptance Scenarios**.

1. **Given** a system tool task, **When** the operator loads system-tools, ** Then** it picks the capability (tmux, screenshot, webcam, or Bluetooth), confirms the script exists (ls scripts/), runs the script (find-sessions.sh for tmux, take_screenshot.py --path --mode temp for screenshots, webcam.py for photos, bluetooth.py for Bluetooth), and inspects the result (tmux capture-pane -p, ls -l for screenshot, etc.).

## Edge Cases

- Script not found: check scripts/ directory.
- tmux socket wrong: pass -L or -S socket path.
- Wait-for-text timeout: raise -T or widen -l.
- Screenshot blank: run in graphical session or use platform script.
- macOS screen recording denied: run ensure_macos_permissions.sh.

## Requirements

- **FR-001**: The workflow supports four capabilities. Rows: `US-SYSTEM-TOOLS-R001`, `US-SYSTEM-TOOLS-R001.1` to `.4`.
- **FR-002**: The workflow has four failure recovery cases. Rows: `US-SYSTEM-TOOLS-R002`.
- **FR-003**: The workflow verifies output before claiming success. Rows: `US-SYSTEM-TOOLS-R003`.

## Success Criteria

- **SC-001**: The workflow supports tmux, screenshot, webcam, and Bluetooth. Rows: `US-SYSTEM-TOOLS-R001.1` through `.4`.
- **SC-002**: Output is verified before claiming success. Rows: `US-SYSTEM-TOOLS-R003`.

## Assumptions

- The scripts/ directory contains the needed tool scripts.

## Why a new spec

No spec owns the system-tools skill that provides screenshots, webcam, Bluetooth, and tmux control.

## Scope and interfaces

In scope: the system-tools skill and its four capabilities.

Out of scope: the individual scripts, the OS-level tools, and the screenshot/webcam/Bluetooth implementations.
