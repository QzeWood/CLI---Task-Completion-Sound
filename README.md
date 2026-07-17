# CLI - Task Completion Sound

CLI - Task Completion Sound is a small cross-platform GUI tool that adds completion sounds to AI coding tools and terminal workflows.

It started as a Codex notification helper and grew into a general utility for:

- Codex session notifications
- Windows PowerShell long-running command notifications
- macOS Bash/Zsh long-running command notifications
- Manual `notify-run` wrappers for any command

The app is designed for non-technical users: choose an audio file, select what you want to configure, and click one button.

## Downloads

Versioned release packages are in [`releases/`](./releases):

### v2 Recommended

- Windows: [`cli-task-completion-sound-v2-windows-app.zip`](./releases/v2/cli-task-completion-sound-v2-windows-app.zip)
- macOS: [`cli-task-completion-sound-v2-mac-app.tar.gz`](./releases/v2/cli-task-completion-sound-v2-mac-app.tar.gz)
- Source: [`cli-task-completion-sound-v2-source.zip`](./releases/v2/cli-task-completion-sound-v2-source.zip)

### v1 Initial Release

- Windows: [`cli-task-completion-sound-v1-windows-app.zip`](./releases/v1/cli-task-completion-sound-v1-windows-app.zip)
- macOS: [`cli-task-completion-sound-v1-mac-app.tar.gz`](./releases/v1/cli-task-completion-sound-v1-mac-app.tar.gz)
- Source: [`cli-task-completion-sound-v1-source.zip`](./releases/v1/cli-task-completion-sound-v1-source.zip)

Legacy unversioned packages are also kept in [`dist/`](./dist):

- Windows: [`universal-ai-terminal-notify-windows-app.zip`](./dist/universal-ai-terminal-notify-windows-app.zip)
- macOS: [`universal-ai-terminal-notify-mac-app.tar.gz`](./dist/universal-ai-terminal-notify-mac-app.tar.gz)
- Source package: [`universal-ai-terminal-notify-source.zip`](./dist/universal-ai-terminal-notify-source.zip)

## Quick Start

### Windows

1. Download `universal-ai-terminal-notify-windows-app.zip`.
2. Extract it.
3. Double-click `UniversalNotifyGUI.exe`.
4. Choose a short audio file.
5. Select the targets you want to configure.
6. Click `Install / Update`.

### macOS

1. Download `universal-ai-terminal-notify-mac-app.tar.gz`.
2. Extract it.
3. Double-click `Universal Notify GUI.app`.
4. If macOS blocks the app, right-click it and choose `Open`.
5. Choose a short audio file.
6. Select the targets you want to configure.
7. Click `Install / Update`.

The macOS app bundle uses the local system `python3` to run the GUI.

## What It Configures

The tool can configure these targets:

- `Codex`: plays a sound on `Stop` and `PermissionRequest` hooks.
- `Terminal long tasks`: plays a sound only when a terminal command runs longer than the threshold you set.
- `notify-run`: creates a helper command so you can manually wrap any command and play a sound when it finishes.

Examples:

```bash
~/.codex/notify/notify-run npm run build
```

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.codex\notify\notify-run.ps1" npm run build
```

## Audio Recommendation

Use a short sound, ideally 1-3 seconds.

Avoid long music tracks. Long audio gets annoying quickly because it may play every time a long task or AI session completes.

## Files Modified

The app stores its runtime files in:

```text
~/.codex/notify/
```

Depending on your selections, it may modify:

```text
~/.codex/hooks.json
```

Windows PowerShell:

```text
%USERPROFILE%\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1
```

macOS:

```text
~/.bashrc
~/.zshrc
```

Before modifying a file, the app creates a timestamped backup.

## Remove Settings

Open the app and click:

```text
Remove Settings
```

This removes only the settings added by this tool and keeps unrelated user settings.

## v2 UI Direction

Version 2 refreshes the GUI with:

- A cleaner two-column layout
- `EN` / `中文` buttons for English and Traditional Chinese UI
- Clear step-by-step setup panels
- More professional spacing, typography, and status display
- Clear guidance that completion sounds should be short, ideally 1-3 seconds

## Privacy

The tool runs locally. It does not upload your audio file, shell configuration, or Codex settings anywhere.

## Build From Source

Run the Python GUI directly:

```bash
python src/universal_notify_gui.py
```

On macOS, use:

```bash
python3 src/universal_notify_gui.py
```

Windows executable builds are produced with PyInstaller:

```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --name UniversalNotifyGUI src\universal_notify_gui.py
```

## Status

Current version: `2.0.0`

Supported platforms:

- Windows
- macOS

Linux support is not included yet.
