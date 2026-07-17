# User Guide

CLI - Task Completion Sound is a GUI tool for adding completion sounds to AI coding tools and terminal workflows.

## Who It Is For

- People who run Codex tasks and want to know when the session stops.
- People who run long builds, tests, data jobs, or AI agent workflows.
- People who want terminal completion sounds without manually editing shell config files.

## Recommended Audio

Use a short sound, ideally 1-3 seconds.

Avoid full songs or long music clips. Completion sounds may play often, and long audio quickly becomes disruptive.

## Setup Flow

1. Open the app.
2. Use the `EN` / `中文` buttons to choose English or Traditional Chinese.
3. Click `Browse`.
4. Choose an audio file such as mp3, wav, m4a, aac, aiff, or flac.
5. Select the targets you want to configure.
6. If you enable terminal long-task notifications, choose a duration threshold. 30 seconds is a good default.
7. Click `Install / Update`.

## Targets

### Codex Hooks

This edits:

```text
~/.codex/hooks.json
```

Codex notifications are added for:

- `Stop`
- `PermissionRequest`

### Terminal Long Tasks

This plays a sound only when a command runs longer than your threshold.

Windows edits the PowerShell profile:

```text
%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1
```

macOS edits:

```text
~/.bashrc
~/.zshrc
```

Restart the terminal after changing shell settings.

### notify-run

This creates a manual wrapper for any command.

Windows example:

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.codex\notify\notify-run.ps1" npm run build
```

macOS example:

```bash
~/.codex/notify/notify-run npm run build
```

## Remove Settings

Click `Remove Settings` to remove:

- Codex hooks managed by this app
- Shell config blocks managed by this app

Other user settings are kept. The app creates backups before changing existing files.

## Common Questions

### Windows SmartScreen appears. What should I do?

The Windows executable is built locally with PyInstaller and is not code-signed. If SmartScreen appears, choose `More info`, then `Run anyway`.

### macOS blocks the app. What should I do?

Right-click the app in Finder, choose `Open`, then confirm.

### I installed terminal notifications but nothing plays.

Restart the terminal. Shell configuration changes usually apply to new sessions.

### Can I use a full song?

You can, but it is not recommended. Short sounds are better for completion alerts.
