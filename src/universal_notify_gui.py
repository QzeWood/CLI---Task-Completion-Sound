#!/usr/bin/env python3
import json
import platform
import shutil
import subprocess
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


APP_NAME = "CLI - Task Completion Sound"
APP_VERSION = "2.0.0"
CODEX_EVENTS = ("Stop", "PermissionRequest")
MARKER_BEGIN = "# >>> cli-task-completion-sound >>>"
MARKER_END = "# <<< cli-task-completion-sound <<<"
SUPPORTED_AUDIO = (
    ("Audio files", "*.mp3 *.wav *.m4a *.aac *.aiff *.aif *.flac"),
    ("All files", "*.*"),
)

TEXT = {
    "en": {
        "ready": "Ready - detected {os}",
        "title": "CLI - Task Completion Sound",
        "subtitle": "Add clean completion sounds to Codex, long-running terminal commands, and manual command wrappers.",
        "step1": "1. Choose a sound",
        "sound_hint": "Use a short 1-3 second sound. Long music tracks are not recommended for task completion alerts.",
        "browse": "Browse",
        "step2": "2. Select targets",
        "codex": "Codex hooks: Stop and PermissionRequest",
        "codex_hint": "Best for AI agent sessions that may finish while you are away.",
        "terminal": "Terminal long tasks: PowerShell or Bash/Zsh",
        "terminal_hint": "Only plays after commands exceed the duration threshold.",
        "wrapper": "notify-run helper for any command",
        "wrapper_hint": "Adds a manual wrapper without changing every terminal command.",
        "threshold": "Long-task threshold",
        "seconds": "seconds",
        "step3": "3. Apply changes",
        "apply_hint": "The app backs up existing config files before editing them. Uninstall removes only this app's managed blocks.",
        "install": "Install / Update",
        "test": "Test Sound",
        "remove": "Remove Settings",
        "config": "Configuration",
        "choose_title": "Choose notification sound",
        "choose_first": "Choose an audio file first.",
        "select_target": "Select at least one target.",
        "existing_hooks": (
            "Existing Codex notification hooks were detected.\n\n"
            "Yes: replace this app's managed Codex hooks and keep other hooks.\n"
            "No: keep existing hooks and add another notification hook.\n"
            "Cancel: make no changes."
        ),
        "cancelled": "Cancelled - no changes were made.",
        "setup_complete": "Setup complete.\n\nSound:\n{sound}\n\nRuntime:\n{runtime}",
        "backups": "Backups:",
        "install_done": "Install / update complete.",
        "install_failed": "Install failed.",
        "remove_confirm": "Remove this app's Codex hooks and terminal config blocks?\n\nUnrelated user settings will be kept.",
        "remove_done_msg": "Managed Codex hooks and terminal config blocks were removed.",
        "remove_done": "Managed settings removed.",
        "remove_failed": "Remove failed.",
        "test_requested": "Test playback requested.",
        "test_failed": "Test playback failed.",
        "unsupported": "Only Windows and macOS are currently supported.",
        "status_system": "System",
        "status_runtime": "Runtime",
        "status_sound": "Sound",
        "status_not_installed": "Not installed",
        "status_codex": "Codex hooks",
        "status_detected": "Detected Codex notification hooks:",
        "status_none": "No Codex notification hooks detected.",
        "status_read_fail": "Could not read Codex hooks: {error}",
        "ps_profile": "PowerShell profile",
        "bash_config": "Bash config",
        "zsh_config": "Zsh config",
    },
    "zh": {
        "ready": "就緒 - 偵測到 {os}",
        "title": "CLI - Task Completion Sound",
        "subtitle": "為 Codex、長時間終端機指令與手動包裝命令加入清爽的完成提示音。",
        "step1": "1. 選擇提示音",
        "sound_hint": "建議使用 1-3 秒短音效。不建議使用太長的音樂，避免任務完成時被打斷。",
        "browse": "選擇音檔",
        "step2": "2. 選擇套用目標",
        "codex": "Codex hooks：Stop 與 PermissionRequest",
        "codex_hint": "適合會在背景執行、完成時你可能不在電腦前的 AI agent 任務。",
        "terminal": "終端機長任務：PowerShell 或 Bash/Zsh",
        "terminal_hint": "只有指令執行時間超過門檻秒數才會播放。",
        "wrapper": "notify-run：手動包裝任何命令",
        "wrapper_hint": "提供手動 wrapper，不會讓每一個終端機指令都播放提示音。",
        "threshold": "長任務門檻",
        "seconds": "秒",
        "step3": "3. 套用設定",
        "apply_hint": "修改設定前會自動備份。移除時只會移除本工具管理的設定區塊。",
        "install": "安裝 / 更新",
        "test": "測試播放",
        "remove": "移除設定",
        "config": "目前設定",
        "choose_title": "選擇提示音檔",
        "choose_first": "請先選擇一個音訊檔。",
        "select_target": "請至少選擇一個套用目標。",
        "existing_hooks": (
            "偵測到既有 Codex 通知 hook。\n\n"
            "是：替換本工具管理的 Codex hook，並保留其他 hook。\n"
            "否：保留既有 hook，另外新增這次的通知 hook。\n"
            "取消：不做任何變更。"
        ),
        "cancelled": "已取消，沒有變更設定。",
        "setup_complete": "設定完成。\n\n提示音：\n{sound}\n\n工具位置：\n{runtime}",
        "backups": "備份：",
        "install_done": "安裝 / 更新完成。",
        "install_failed": "安裝失敗。",
        "remove_confirm": "確定要移除本工具加入的 Codex hooks 與終端機設定區塊嗎？\n\n其他使用者設定會保留。",
        "remove_done_msg": "已移除本工具管理的 Codex hooks 與終端機設定區塊。",
        "remove_done": "已移除本工具設定。",
        "remove_failed": "移除失敗。",
        "test_requested": "已送出測試播放。",
        "test_failed": "測試播放失敗。",
        "unsupported": "目前只支援 Windows 與 macOS。",
        "status_system": "系統",
        "status_runtime": "工具位置",
        "status_sound": "提示音",
        "status_not_installed": "尚未安裝",
        "status_codex": "Codex hooks",
        "status_detected": "偵測到 Codex 通知 hooks：",
        "status_none": "目前沒有偵測到 Codex 通知 hook。",
        "status_read_fail": "無法讀取 Codex hooks：{error}",
        "ps_profile": "PowerShell profile",
        "bash_config": "Bash 設定",
        "zsh_config": "Zsh 設定",
    },
}


def is_windows() -> bool:
    return platform.system().lower() == "windows"


def is_macos() -> bool:
    return platform.system().lower() == "darwin"


def os_label() -> str:
    if is_windows():
        return "Windows"
    if is_macos():
        return "macOS"
    return platform.system() or "Unknown"


def codex_dir() -> Path:
    return Path.home() / ".codex"


def notify_dir() -> Path:
    return codex_dir() / "notify"


def hooks_file() -> Path:
    return codex_dir() / "hooks.json"


def managed_sound_path(source: Path) -> Path:
    suffix = source.suffix.lower() or ".mp3"
    return notify_dir() / f"notify-sound{suffix}"


def player_script_path() -> Path:
    return notify_dir() / ("play-notify.ps1" if is_windows() else "play-notify.sh")


def notify_run_path() -> Path:
    return notify_dir() / ("notify-run.ps1" if is_windows() else "notify-run")


def windows_profile_path() -> Path:
    return Path.home() / "Documents" / "WindowsPowerShell" / "Microsoft.PowerShell_profile.ps1"


def bashrc_path() -> Path:
    return Path.home() / ".bashrc"


def zshrc_path() -> Path:
    return Path.home() / ".zshrc"


def quote_posix(path: Path) -> str:
    return "'" + str(path).replace("'", "'\"'\"'") + "'"


def hook_command(sound: Path) -> str:
    script = player_script_path()
    if is_windows():
        return f'powershell -NoProfile -ExecutionPolicy Bypass -Sta -File "{script}" "{sound}"'
    return f'{quote_posix(script)} {quote_posix(sound)}'


def backup_file(path: Path) -> Path | None:
    if not path.exists():
        return None
    backup = path.with_name(f"{path.name}.backup.{time.strftime('%Y%m%d-%H%M%S')}")
    shutil.copy2(path, backup)
    return backup


def windows_player_script() -> str:
    return r'''param(
    [string]$Path,
    [switch]$Internal
)

if (-not (Test-Path -LiteralPath $Path)) { exit 0 }

if (-not $Internal) {
    $arguments = @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-Sta",
        "-File", "`"$PSCommandPath`"",
        "-Path", "`"$Path`"",
        "-Internal"
    )
    Start-Process -FilePath "powershell" -ArgumentList $arguments -WindowStyle Hidden | Out-Null
    exit 0
}

Add-Type -AssemblyName PresentationCore
$player = New-Object System.Windows.Media.MediaPlayer
$done = $false
$player.Open([Uri]::new((Resolve-Path -LiteralPath $Path).Path))
$player.add_MediaEnded({ $script:done = $true })
$player.add_MediaFailed({ $script:done = $true })
Start-Sleep -Milliseconds 300
$player.Play()
$timeout = (Get-Date).AddSeconds(15)
while (-not $done -and (Get-Date) -lt $timeout) { Start-Sleep -Milliseconds 100 }
$player.Close()
'''


def mac_player_script() -> str:
    return r'''#!/usr/bin/env bash
set -euo pipefail
sound_path="${1:-}"
if [[ -z "$sound_path" || ! -f "$sound_path" ]]; then exit 0; fi
if command -v afplay >/dev/null 2>&1; then
  nohup afplay "$sound_path" >/dev/null 2>&1 &
fi
'''


def windows_notify_run_script() -> str:
    return r'''param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Command
)

if (-not $Command -or $Command.Count -eq 0) {
    Write-Host "Usage: notify-run.ps1 <command> [args...]"
    exit 2
}

$notifyDir = Split-Path -Parent $PSCommandPath
$player = Join-Path $notifyDir "play-notify.ps1"
$sound = Get-ChildItem -LiteralPath $notifyDir -Filter "notify-sound.*" | Select-Object -First 1

& $Command[0] @($Command | Select-Object -Skip 1)
$exitCode = $LASTEXITCODE

if ($sound) {
    powershell -NoProfile -ExecutionPolicy Bypass -Sta -File $player $sound.FullName | Out-Null
}

exit $exitCode
'''


def posix_notify_run_script() -> str:
    return r'''#!/usr/bin/env bash
set -o pipefail

if [[ $# -eq 0 ]]; then
  echo "Usage: notify-run <command> [args...]" >&2
  exit 2
fi

notify_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sound="$(find "$notify_dir" -maxdepth 1 -type f -name 'notify-sound.*' | head -n 1)"

"$@"
code=$?

if [[ -n "$sound" ]]; then
  "$notify_dir/play-notify.sh" "$sound"
fi

exit "$code"
'''


def write_runtime_files(sound_source: Path | None = None) -> Path | None:
    notify_dir().mkdir(parents=True, exist_ok=True)
    sound = None
    if sound_source:
        if not sound_source.exists() or not sound_source.is_file():
            raise RuntimeError("Please choose an existing audio file.")
        sound = managed_sound_path(sound_source)
        for old_sound in notify_dir().glob("notify-sound.*"):
            if old_sound != sound:
                old_sound.unlink(missing_ok=True)
        shutil.copy2(sound_source, sound)

    if is_windows():
        player_script_path().write_text(windows_player_script(), encoding="utf-8")
        notify_run_path().write_text(windows_notify_run_script(), encoding="utf-8")
    elif is_macos():
        player_script_path().write_text(mac_player_script(), encoding="utf-8")
        notify_run_path().write_text(posix_notify_run_script(), encoding="utf-8")
        player_script_path().chmod(0o755)
        notify_run_path().chmod(0o755)
    else:
        raise RuntimeError("Only Windows and macOS are currently supported.")
    return sound


def current_sound() -> Path | None:
    candidates = sorted(notify_dir().glob("notify-sound.*"))
    return candidates[0] if candidates else None


def load_codex_hooks() -> dict:
    path = hooks_file()
    if not path.exists():
        return {"hooks": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"hooks.json is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError("hooks.json must contain a JSON object.")
    data.setdefault("hooks", {})
    if not isinstance(data["hooks"], dict):
        raise RuntimeError("hooks.json field 'hooks' must be a JSON object.")
    return data


def save_codex_hooks(data: dict) -> None:
    codex_dir().mkdir(parents=True, exist_ok=True)
    hooks_file().write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def is_managed_codex_command(command: str) -> bool:
    normalized = command.replace("\\", "/")
    return "/.codex/notify/play-notify" in normalized


def find_codex_notify_hooks(data: dict) -> list[str]:
    found = []
    for event in CODEX_EVENTS:
        groups = data.get("hooks", {}).get(event, [])
        if not isinstance(groups, list):
            continue
        for group in groups:
            if not isinstance(group, dict):
                continue
            for hook in group.get("hooks", []):
                if isinstance(hook, dict) and hook.get("type") == "command":
                    command = str(hook.get("command", ""))
                    if "play-notify" in command or "huh" in command.lower():
                        found.append(f"{event}: {command}")
    return found


def remove_managed_codex_hooks(data: dict) -> None:
    hooks = data.setdefault("hooks", {})
    for event in CODEX_EVENTS:
        groups = hooks.get(event, [])
        if not isinstance(groups, list):
            continue
        kept_groups = []
        for group in groups:
            if not isinstance(group, dict):
                kept_groups.append(group)
                continue
            kept_hooks = []
            for hook in group.get("hooks", []):
                command = str(hook.get("command", "")) if isinstance(hook, dict) else ""
                if not (isinstance(hook, dict) and hook.get("type") == "command" and is_managed_codex_command(command)):
                    kept_hooks.append(hook)
            if kept_hooks:
                group["hooks"] = kept_hooks
                kept_groups.append(group)
        if kept_groups:
            hooks[event] = kept_groups
        else:
            hooks.pop(event, None)


def add_codex_hooks(sound: Path, replace_existing: bool) -> Path | None:
    data = load_codex_hooks()
    backup = backup_file(hooks_file())
    if replace_existing:
        remove_managed_codex_hooks(data)
    command = hook_command(sound)
    hooks = data.setdefault("hooks", {})
    for event in CODEX_EVENTS:
        groups = hooks.setdefault(event, [])
        if not isinstance(groups, list):
            raise RuntimeError(f"hooks.{event} must be an array. Please inspect hooks.json manually.")
        if not any(
            isinstance(group, dict)
            and any(isinstance(hook, dict) and hook.get("command") == command for hook in group.get("hooks", []))
            for group in groups
        ):
            groups.append({"hooks": [{"type": "command", "command": command, "timeout": 20}]})
    save_codex_hooks(data)
    return backup


def remove_codex_hooks() -> Path | None:
    data = load_codex_hooks()
    backup = backup_file(hooks_file())
    remove_managed_codex_hooks(data)
    save_codex_hooks(data)
    return backup


def strip_marker_block(text: str) -> str:
    lines = text.splitlines()
    output = []
    skipping = False
    for line in lines:
        if line.strip() == MARKER_BEGIN:
            skipping = True
            continue
        if line.strip() == MARKER_END:
            skipping = False
            continue
        if not skipping:
            output.append(line)
    return "\n".join(output).rstrip() + ("\n" if output else "")


def append_marker_block(path: Path, block: str) -> Path | None:
    path.parent.mkdir(parents=True, exist_ok=True)
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    backup = backup_file(path)
    cleaned = strip_marker_block(original)
    path.write_text(cleaned.rstrip() + "\n\n" + block.strip() + "\n", encoding="utf-8")
    return backup


def remove_marker_block(path: Path) -> Path | None:
    if not path.exists():
        return None
    original = path.read_text(encoding="utf-8")
    if MARKER_BEGIN not in original:
        return None
    backup = backup_file(path)
    path.write_text(strip_marker_block(original), encoding="utf-8")
    return backup


def powershell_block(threshold: int) -> str:
    player = str(player_script_path())
    return f'''
{MARKER_BEGIN}
$global:CliCompletionSoundLastPrompt = Get-Date
$global:CliCompletionSoundThresholdSeconds = {threshold}
$global:CliCompletionSoundPlayer = "{player}"
function global:prompt {{
    $now = Get-Date
    $elapsed = ($now - $global:CliCompletionSoundLastPrompt).TotalSeconds
    if ($elapsed -ge $global:CliCompletionSoundThresholdSeconds) {{
        $sound = Get-ChildItem -LiteralPath "$HOME\\.codex\\notify" -Filter "notify-sound.*" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($sound) {{
            powershell -NoProfile -ExecutionPolicy Bypass -Sta -File $global:CliCompletionSoundPlayer $sound.FullName | Out-Null
        }}
    }}
    $global:CliCompletionSoundLastPrompt = Get-Date
    "PS $($executionContext.SessionState.Path.CurrentLocation)$('>' * ($nestedPromptLevel + 1)) "
}}
{MARKER_END}
'''


def bash_block(threshold: int) -> str:
    player = quote_posix(player_script_path())
    return f'''
{MARKER_BEGIN}
__cli_completion_sound_threshold={threshold}
__cli_completion_sound_started=$SECONDS
__cli_completion_sound_precmd() {{
  local exit_code=$?
  local now=$SECONDS
  local elapsed=$((now - __cli_completion_sound_started))
  if [ "$elapsed" -ge "$__cli_completion_sound_threshold" ]; then
    local sound
    sound="$(find "$HOME/.codex/notify" -maxdepth 1 -type f -name 'notify-sound.*' 2>/dev/null | head -n 1)"
    if [ -n "$sound" ]; then {player} "$sound"; fi
  fi
  __cli_completion_sound_started=$SECONDS
  return "$exit_code"
}}
case "$PROMPT_COMMAND" in
  *__cli_completion_sound_precmd*) ;;
  "") PROMPT_COMMAND="__cli_completion_sound_precmd" ;;
  *) PROMPT_COMMAND="__cli_completion_sound_precmd;$PROMPT_COMMAND" ;;
esac
{MARKER_END}
'''


def zsh_block(threshold: int) -> str:
    player = quote_posix(player_script_path())
    return f'''
{MARKER_BEGIN}
autoload -Uz add-zsh-hook
__cli_completion_sound_threshold={threshold}
__cli_completion_sound_started=$SECONDS
__cli_completion_sound_preexec() {{
  __cli_completion_sound_started=$SECONDS
}}
__cli_completion_sound_precmd() {{
  local elapsed=$((SECONDS - __cli_completion_sound_started))
  if [ "$elapsed" -ge "$__cli_completion_sound_threshold" ]; then
    local sound
    sound="$(find "$HOME/.codex/notify" -maxdepth 1 -type f -name 'notify-sound.*' 2>/dev/null | head -n 1)"
    if [ -n "$sound" ]; then {player} "$sound"; fi
  fi
}}
add-zsh-hook preexec __cli_completion_sound_preexec
add-zsh-hook precmd __cli_completion_sound_precmd
{MARKER_END}
'''


def install_terminal_hooks(threshold: int) -> list[Path | None]:
    backups = []
    if is_windows():
        backups.append(append_marker_block(windows_profile_path(), powershell_block(threshold)))
    elif is_macos():
        backups.append(append_marker_block(bashrc_path(), bash_block(threshold)))
        backups.append(append_marker_block(zshrc_path(), zsh_block(threshold)))
    return backups


def remove_terminal_hooks() -> list[Path | None]:
    if is_windows():
        return [remove_marker_block(windows_profile_path())]
    if is_macos():
        return [remove_marker_block(bashrc_path()), remove_marker_block(zshrc_path())]
    return []


def install_all(source: Path, install_codex: bool, install_terminal: bool, install_wrapper: bool,
                threshold: int, replace_codex: bool) -> tuple[Path, list[Path | None]]:
    sound = write_runtime_files(source)
    backups = []
    if install_codex:
        backups.append(add_codex_hooks(sound, replace_existing=replace_codex))
    if install_terminal:
        backups.extend(install_terminal_hooks(threshold))
    if install_wrapper:
        write_runtime_files(None)
    return sound, backups


def uninstall_all(remove_sound: bool = False) -> list[Path | None]:
    backups = [remove_codex_hooks()]
    backups.extend(remove_terminal_hooks())
    if remove_sound and notify_dir().exists():
        for path in notify_dir().glob("notify-sound.*"):
            path.unlink(missing_ok=True)
    return backups


def test_sound() -> None:
    sound = current_sound()
    if not sound:
        raise RuntimeError("No notification sound is installed yet. Choose an audio file and install first.")
    if is_windows():
        subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Sta",
                          "-File", str(player_script_path()), str(sound)])
    else:
        subprocess.Popen([str(player_script_path()), str(sound)])


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("900x640")
        self.minsize(820, 600)

        self.lang = "en"
        self.selected_file = tk.StringVar()
        self.status = tk.StringVar(value=self.t("ready", os=os_label()))
        self.codex_var = tk.BooleanVar(value=True)
        self.terminal_var = tk.BooleanVar(value=False)
        self.wrapper_var = tk.BooleanVar(value=True)
        self.threshold_var = tk.IntVar(value=30)

        self.configure_style()
        self.build_ui()
        self.refresh_status()

    def t(self, key: str, **kwargs: object) -> str:
        value = TEXT[self.lang][key]
        return value.format(**kwargs) if kwargs else value

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.status.set(self.t("ready", os=os_label()))
        self.build_ui()
        self.refresh_status()

    def configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.configure(bg="#f5f7fb")
        style.configure(".", font=("Segoe UI", 10))
        style.configure("App.TFrame", background="#f5f7fb")
        style.configure("Panel.TFrame", background="#ffffff", relief="flat")
        style.configure("Title.TLabel", background="#f5f7fb", foreground="#101828", font=("Segoe UI", 20, "bold"))
        style.configure("Subtitle.TLabel", background="#f5f7fb", foreground="#475467", font=("Segoe UI", 10))
        style.configure("PanelTitle.TLabel", background="#ffffff", foreground="#101828", font=("Segoe UI", 11, "bold"))
        style.configure("Body.TLabel", background="#ffffff", foreground="#475467", font=("Segoe UI", 9))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#667085", font=("Segoe UI", 9))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(16, 9))
        style.configure("Secondary.TButton", padding=(14, 9))
        style.configure("Danger.TButton", padding=(14, 9))
        style.configure("TCheckbutton", background="#ffffff", foreground="#344054", font=("Segoe UI", 10))
        style.configure("TEntry", padding=6)
        style.configure("TSpinbox", padding=5)

    def build_ui(self) -> None:
        for child in self.winfo_children():
            child.destroy()

        root = ttk.Frame(self, style="App.TFrame", padding=24)
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root, style="App.TFrame")
        header.pack(fill="x")
        header.columnconfigure(0, weight=1)
        title_area = ttk.Frame(header, style="App.TFrame")
        title_area.grid(row=0, column=0, sticky="ew")
        ttk.Label(title_area, text=self.t("title"), style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            title_area,
            text=self.t("subtitle"),
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(6, 0))
        lang_area = ttk.Frame(header, style="App.TFrame")
        lang_area.grid(row=0, column=1, sticky="ne")
        ttk.Button(lang_area, text="EN", command=lambda: self.set_language("en"), style="Secondary.TButton").pack(side="left")
        ttk.Button(lang_area, text="中文", command=lambda: self.set_language("zh"), style="Secondary.TButton").pack(side="left", padx=(6, 0))

        content = ttk.Frame(root, style="App.TFrame")
        content.pack(fill="both", expand=True, pady=(20, 0))
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content, style="App.TFrame")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        right = ttk.Frame(content, style="App.TFrame")
        right.grid(row=0, column=1, sticky="nsew")

        self.build_setup_panel(left)
        self.build_options_panel(left)
        self.build_actions_panel(left)
        self.build_status_panel(right)

        footer = ttk.Frame(root, style="App.TFrame")
        footer.pack(fill="x", pady=(14, 0))
        ttk.Label(footer, textvariable=self.status, style="Subtitle.TLabel").pack(anchor="w")

    def panel(self, parent: ttk.Frame) -> ttk.Frame:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        panel.pack(fill="x", pady=(0, 14))
        return panel

    def build_setup_panel(self, parent: ttk.Frame) -> None:
        panel = self.panel(parent)
        ttk.Label(panel, text=self.t("step1"), style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Label(
            panel,
            text=self.t("sound_hint"),
            style="Body.TLabel",
            wraplength=500,
        ).pack(anchor="w", pady=(4, 12))

        file_row = ttk.Frame(panel, style="Panel.TFrame")
        file_row.pack(fill="x")
        ttk.Entry(file_row, textvariable=self.selected_file).pack(side="left", fill="x", expand=True)
        ttk.Button(file_row, text=self.t("browse"), command=self.choose_file, style="Secondary.TButton").pack(side="left", padx=(10, 0))

    def build_options_panel(self, parent: ttk.Frame) -> None:
        panel = self.panel(parent)
        ttk.Label(panel, text=self.t("step2"), style="PanelTitle.TLabel").pack(anchor="w")

        ttk.Checkbutton(panel, text=self.t("codex"), variable=self.codex_var).pack(anchor="w", pady=(10, 4))
        ttk.Label(panel, text=self.t("codex_hint"), style="Muted.TLabel").pack(anchor="w", padx=(24, 0))

        ttk.Checkbutton(panel, text=self.t("terminal"), variable=self.terminal_var).pack(anchor="w", pady=(12, 4))
        ttk.Label(panel, text=self.t("terminal_hint"), style="Muted.TLabel").pack(anchor="w", padx=(24, 0))

        ttk.Checkbutton(panel, text=self.t("wrapper"), variable=self.wrapper_var).pack(anchor="w", pady=(12, 4))
        ttk.Label(panel, text=self.t("wrapper_hint"), style="Muted.TLabel").pack(anchor="w", padx=(24, 0))

        threshold_row = ttk.Frame(panel, style="Panel.TFrame")
        threshold_row.pack(fill="x", pady=(14, 0))
        ttk.Label(threshold_row, text=self.t("threshold"), style="Body.TLabel").pack(side="left")
        ttk.Spinbox(threshold_row, from_=5, to=3600, textvariable=self.threshold_var, width=8).pack(side="left", padx=(10, 6))
        ttk.Label(threshold_row, text=self.t("seconds"), style="Body.TLabel").pack(side="left")

    def build_actions_panel(self, parent: ttk.Frame) -> None:
        panel = self.panel(parent)
        ttk.Label(panel, text=self.t("step3"), style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Label(
            panel,
            text=self.t("apply_hint"),
            style="Body.TLabel",
            wraplength=500,
        ).pack(anchor="w", pady=(4, 12))

        action_row = ttk.Frame(panel, style="Panel.TFrame")
        action_row.pack(fill="x")
        ttk.Button(action_row, text=self.t("install"), command=self.on_install, style="Primary.TButton").pack(side="left")
        ttk.Button(action_row, text=self.t("test"), command=self.on_test, style="Secondary.TButton").pack(side="left", padx=(10, 0))
        ttk.Button(action_row, text=self.t("remove"), command=self.on_uninstall, style="Danger.TButton").pack(side="left", padx=(10, 0))

    def build_status_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=16)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=self.t("config"), style="PanelTitle.TLabel").pack(anchor="w")
        ttk.Label(panel, text=f"Version {APP_VERSION}", style="Muted.TLabel").pack(anchor="w", pady=(2, 10))

        self.info_text = tk.Text(
            panel,
            height=20,
            wrap="word",
            borderwidth=0,
            background="#f9fafb",
            foreground="#344054",
            insertbackground="#344054",
            font=("Consolas", 9),
            padx=10,
            pady=10,
        )
        self.info_text.pack(fill="both", expand=True)
        self.info_text.configure(state="disabled")

    def choose_file(self) -> None:
        path = filedialog.askopenfilename(title=self.t("choose_title"), filetypes=SUPPORTED_AUDIO)
        if path:
            self.selected_file.set(path)

    def set_info(self, text: str) -> None:
        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", text)
        self.info_text.configure(state="disabled")

    def refresh_status(self) -> None:
        lines = [
            f"{self.t('status_system')}: {os_label()}",
            f"{self.t('status_runtime')}: {notify_dir()}",
            f"{self.t('status_sound')}: {current_sound() or self.t('status_not_installed')}",
            f"{self.t('status_codex')}: {hooks_file()}",
            "",
            "notify-run:",
        ]
        if is_windows():
            lines.append(f'powershell -ExecutionPolicy Bypass -File "{notify_run_path()}" <command> [args...]')
            lines.append(f"{self.t('ps_profile')}: {windows_profile_path()}")
        else:
            lines.append(f'{notify_run_path()} <command> [args...]')
            lines.append(f"{self.t('bash_config')}: {bashrc_path()}")
            lines.append(f"{self.t('zsh_config')}: {zshrc_path()}")
        try:
            existing = find_codex_notify_hooks(load_codex_hooks())
            lines.append("")
            lines.append(self.t("status_detected") if existing else self.t("status_none"))
            lines.extend(f"- {item}" for item in existing)
        except Exception as exc:
            lines.append("")
            lines.append(self.t("status_read_fail", error=exc))
        self.set_info("\n".join(lines))

    def on_install(self) -> None:
        if not self.selected_file.get():
            messagebox.showwarning(APP_NAME, self.t("choose_first"))
            return
        if not (self.codex_var.get() or self.terminal_var.get() or self.wrapper_var.get()):
            messagebox.showwarning(APP_NAME, self.t("select_target"))
            return

        replace_codex = True
        try:
            existing = find_codex_notify_hooks(load_codex_hooks())
            if self.codex_var.get() and existing:
                answer = messagebox.askyesnocancel(
                    APP_NAME,
                    self.t("existing_hooks"),
                )
                if answer is None:
                    self.status.set(self.t("cancelled"))
                    return
                replace_codex = bool(answer)

            sound, backups = install_all(
                Path(self.selected_file.get()).expanduser(),
                install_codex=self.codex_var.get(),
                install_terminal=self.terminal_var.get(),
                install_wrapper=self.wrapper_var.get(),
                threshold=int(self.threshold_var.get()),
                replace_codex=replace_codex,
            )
            backup_lines = [str(b) for b in backups if b]
            msg = self.t("setup_complete", sound=sound, runtime=notify_dir())
            if backup_lines:
                msg += "\n\n" + self.t("backups") + "\n" + "\n".join(backup_lines)
            messagebox.showinfo(APP_NAME, msg)
            self.status.set(self.t("install_done"))
            self.refresh_status()
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set(self.t("install_failed"))

    def on_uninstall(self) -> None:
        if not messagebox.askyesno(
            APP_NAME,
            self.t("remove_confirm"),
        ):
            return
        try:
            backups = uninstall_all(remove_sound=False)
            backup_lines = [str(b) for b in backups if b]
            msg = self.t("remove_done_msg")
            if backup_lines:
                msg += "\n\n" + self.t("backups") + "\n" + "\n".join(backup_lines)
            messagebox.showinfo(APP_NAME, msg)
            self.status.set(self.t("remove_done"))
            self.refresh_status()
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set(self.t("remove_failed"))

    def on_test(self) -> None:
        try:
            test_sound()
            self.status.set(self.t("test_requested"))
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set(self.t("test_failed"))


def main() -> int:
    if not (is_windows() or is_macos()):
        messagebox.showerror(APP_NAME, TEXT["en"]["unsupported"])
        return 1
    app = App()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
