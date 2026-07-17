# Technical Notes

Project name: `CLI - Task Completion Sound`

## Runtime Directory

The app writes managed runtime files to:

```text
~/.codex/notify/
```

This directory may contain:

- `notify-sound.*`
- `play-notify.ps1`
- `play-notify.sh`
- `notify-run.ps1`
- `notify-run`

## Codex Integration

Codex integration edits:

```text
~/.codex/hooks.json
```

It adds command hooks for:

- `Stop`
- `PermissionRequest`

The hook command points to the managed playback script in `~/.codex/notify/`.

## Shell Integration

Shell integration is marker-based. Blocks are wrapped in:

```text
# >>> cli-task-completion-sound >>>
# <<< cli-task-completion-sound <<<
```

Uninstall removes only content inside this marker block.

## Windows Playback

Windows playback uses PowerShell and .NET `System.Windows.Media.MediaPlayer`.

## macOS Playback

macOS playback uses the built-in `afplay` command.

## Backups

Before editing an existing config file, the tool creates a timestamped backup next to the original file.

Example:

```text
hooks.json.backup.20260717-115234
```

## Known Limits

- Linux is not supported yet.
- macOS app bundle requires local `python3`.
- Claude Code does not yet have a dedicated integration in this tool. Users can use `notify-run` for Claude or terminal commands.
