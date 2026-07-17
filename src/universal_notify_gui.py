#!/usr/bin/env python3
import json
import platform
import shutil
import subprocess
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


APP_NAME = "Universal AI Terminal Notify"
CODEX_EVENTS = ("Stop", "PermissionRequest")
MARKER_BEGIN = "# >>> universal-ai-terminal-notify >>>"
MARKER_END = "# <<< universal-ai-terminal-notify <<<"
SUPPORTED_AUDIO = (
    ("Audio files", "*.mp3 *.wav *.m4a *.aac *.aiff *.aif *.flac"),
    ("All files", "*.*"),
)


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
            raise RuntimeError("請選擇存在的音訊檔。")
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
        raise RuntimeError("目前只支援 Windows 和 macOS。")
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
        raise RuntimeError(f"hooks.json 不是有效 JSON：{exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError("hooks.json 內容不是 JSON object。")
    data.setdefault("hooks", {})
    if not isinstance(data["hooks"], dict):
        raise RuntimeError("hooks.json 的 hooks 欄位不是 JSON object。")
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
            raise RuntimeError(f"hooks.{event} 不是 array，請先手動檢查 hooks.json。")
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
$global:UniversalNotifyLastPrompt = Get-Date
$global:UniversalNotifyThresholdSeconds = {threshold}
$global:UniversalNotifyPlayer = "{player}"
function global:prompt {{
    $now = Get-Date
    $elapsed = ($now - $global:UniversalNotifyLastPrompt).TotalSeconds
    if ($elapsed -ge $global:UniversalNotifyThresholdSeconds) {{
        $sound = Get-ChildItem -LiteralPath "$HOME\\.codex\\notify" -Filter "notify-sound.*" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($sound) {{
            powershell -NoProfile -ExecutionPolicy Bypass -Sta -File $global:UniversalNotifyPlayer $sound.FullName | Out-Null
        }}
    }}
    $global:UniversalNotifyLastPrompt = Get-Date
    "PS $($executionContext.SessionState.Path.CurrentLocation)$('>' * ($nestedPromptLevel + 1)) "
}}
{MARKER_END}
'''


def bash_block(threshold: int) -> str:
    player = quote_posix(player_script_path())
    return f'''
{MARKER_BEGIN}
__universal_notify_threshold={threshold}
__universal_notify_started=$SECONDS
__universal_notify_precmd() {{
  local exit_code=$?
  local now=$SECONDS
  local elapsed=$((now - __universal_notify_started))
  if [ "$elapsed" -ge "$__universal_notify_threshold" ]; then
    local sound
    sound="$(find "$HOME/.codex/notify" -maxdepth 1 -type f -name 'notify-sound.*' 2>/dev/null | head -n 1)"
    if [ -n "$sound" ]; then {player} "$sound"; fi
  fi
  __universal_notify_started=$SECONDS
  return "$exit_code"
}}
case "$PROMPT_COMMAND" in
  *__universal_notify_precmd*) ;;
  "") PROMPT_COMMAND="__universal_notify_precmd" ;;
  *) PROMPT_COMMAND="__universal_notify_precmd;$PROMPT_COMMAND" ;;
esac
{MARKER_END}
'''


def zsh_block(threshold: int) -> str:
    player = quote_posix(player_script_path())
    return f'''
{MARKER_BEGIN}
autoload -Uz add-zsh-hook
__universal_notify_threshold={threshold}
__universal_notify_started=$SECONDS
__universal_notify_preexec() {{
  __universal_notify_started=$SECONDS
}}
__universal_notify_precmd() {{
  local elapsed=$((SECONDS - __universal_notify_started))
  if [ "$elapsed" -ge "$__universal_notify_threshold" ]; then
    local sound
    sound="$(find "$HOME/.codex/notify" -maxdepth 1 -type f -name 'notify-sound.*' 2>/dev/null | head -n 1)"
    if [ -n "$sound" ]; then {player} "$sound"; fi
  fi
}}
add-zsh-hook preexec __universal_notify_preexec
add-zsh-hook precmd __universal_notify_precmd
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
        raise RuntimeError("尚未安裝通知音，請先選擇音檔並安裝。")
    if is_windows():
        subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Sta",
                          "-File", str(player_script_path()), str(sound)])
    else:
        subprocess.Popen([str(player_script_path()), str(sound)])


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("760x600")
        self.minsize(700, 560)
        self.selected_file = tk.StringVar()
        self.status = tk.StringVar(value=f"偵測到系統：{os_label()}")
        self.codex_var = tk.BooleanVar(value=True)
        self.terminal_var = tk.BooleanVar(value=False)
        self.wrapper_var = tk.BooleanVar(value=True)
        self.threshold_var = tk.IntVar(value=30)
        self.build_ui()
        self.refresh_status()

    def build_ui(self) -> None:
        frame = ttk.Frame(self, padding=18)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="通用 AI / 終端機完成提示音設定器", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            frame,
            text="選一個短音效，勾選要套用的位置，一鍵設定。建議使用 1-3 秒音效，不建議使用太長的音樂，避免每次完成任務都被完整播放打斷。",
            wraplength=700,
        ).pack(anchor="w", pady=(8, 14))

        file_row = ttk.Frame(frame)
        file_row.pack(fill="x")
        ttk.Entry(file_row, textvariable=self.selected_file).pack(side="left", fill="x", expand=True)
        ttk.Button(file_row, text="選擇音檔", command=self.choose_file).pack(side="left", padx=(10, 0))

        options = ttk.LabelFrame(frame, text="要設定的方向")
        options.pack(fill="x", pady=14)
        ttk.Checkbutton(options, text="Codex：Stop / PermissionRequest 時播放", variable=self.codex_var).pack(anchor="w", padx=10, pady=(8, 2))
        ttk.Checkbutton(options, text="終端機長任務：PowerShell 或 Bash/Zsh 指令超過門檻秒數才播放", variable=self.terminal_var).pack(anchor="w", padx=10, pady=2)
        ttk.Checkbutton(options, text="notify-run：產生手動包指令工具，用來執行任何命令後播放", variable=self.wrapper_var).pack(anchor="w", padx=10, pady=(2, 8))

        threshold_row = ttk.Frame(frame)
        threshold_row.pack(fill="x")
        ttk.Label(threshold_row, text="長任務門檻秒數：").pack(side="left")
        ttk.Spinbox(threshold_row, from_=5, to=3600, textvariable=self.threshold_var, width=8).pack(side="left")
        ttk.Label(threshold_row, text="預設 30 秒，避免短命令一直播放。").pack(side="left", padx=(8, 0))

        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=14)
        ttk.Button(actions, text="一鍵安裝 / 更新", command=self.on_install).pack(side="left")
        ttk.Button(actions, text="測試播放", command=self.on_test).pack(side="left", padx=8)
        ttk.Button(actions, text="一鍵移除本工具設定", command=self.on_uninstall).pack(side="left")

        info_box = ttk.LabelFrame(frame, text="目前狀態")
        info_box.pack(fill="both", expand=True)
        self.info_text = tk.Text(info_box, height=12, wrap="word")
        self.info_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.info_text.configure(state="disabled")

        ttk.Label(frame, textvariable=self.status).pack(anchor="w", pady=(10, 0))

    def choose_file(self) -> None:
        path = filedialog.askopenfilename(title="選擇通知音檔", filetypes=SUPPORTED_AUDIO)
        if path:
            self.selected_file.set(path)

    def set_info(self, text: str) -> None:
        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", text)
        self.info_text.configure(state="disabled")

    def refresh_status(self) -> None:
        lines = [
            f"系統：{os_label()}",
            f"通知工具位置：{notify_dir()}",
            f"目前通知音：{current_sound() or '尚未安裝'}",
            f"Codex hooks：{hooks_file()}",
            "",
            "notify-run 使用方式：",
        ]
        if is_windows():
            lines.append(f'powershell -ExecutionPolicy Bypass -File "{notify_run_path()}" <command> [args...]')
            lines.append(f"PowerShell profile：{windows_profile_path()}")
        else:
            lines.append(f'{notify_run_path()} <command> [args...]')
            lines.append(f"Bash 設定：{bashrc_path()}")
            lines.append(f"Zsh 設定：{zshrc_path()}")
        try:
            existing = find_codex_notify_hooks(load_codex_hooks())
            lines.append("")
            lines.append("偵測到通知相關 Codex hook：" if existing else "目前沒有偵測到通知相關 Codex hook。")
            lines.extend(f"- {item}" for item in existing)
        except Exception as exc:
            lines.append(f"讀取 Codex hooks 時發生問題：{exc}")
        self.set_info("\n".join(lines))

    def on_install(self) -> None:
        if not self.selected_file.get():
            messagebox.showwarning(APP_NAME, "請先選擇一個音訊檔。")
            return
        if not (self.codex_var.get() or self.terminal_var.get() or self.wrapper_var.get()):
            messagebox.showwarning(APP_NAME, "請至少勾選一個要設定的方向。")
            return

        replace_codex = True
        try:
            existing = find_codex_notify_hooks(load_codex_hooks())
            if self.codex_var.get() and existing:
                answer = messagebox.askyesnocancel(
                    APP_NAME,
                    "偵測到原本已經有 Codex 通知相關設定。\n\n"
                    "選「是」：替換本工具管理的舊 Codex 通知設定，並保留其他 hook。\n"
                    "選「否」：保留既有設定，另外新增這次的 Codex 通知設定。\n"
                    "選「取消」：不做任何變更。",
                )
                if answer is None:
                    self.status.set("已取消，沒有變更設定。")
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
            msg = f"已完成設定。\n\n通知音：{sound}\n通知工具：{notify_dir()}"
            if backup_lines:
                msg += "\n\n已備份：\n" + "\n".join(backup_lines)
            messagebox.showinfo(APP_NAME, msg)
            self.status.set("已完成安裝 / 更新。")
            self.refresh_status()
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set("安裝失敗。")

    def on_uninstall(self) -> None:
        if not messagebox.askyesno(APP_NAME, "確定要一鍵移除本工具加入的 Codex hook 和終端機設定嗎？\n\n其他非本工具加入的設定會保留。"):
            return
        try:
            backups = uninstall_all(remove_sound=False)
            backup_lines = [str(b) for b in backups if b]
            msg = "已移除本工具加入的 Codex hook 和終端機 marker block。"
            if backup_lines:
                msg += "\n\n已備份：\n" + "\n".join(backup_lines)
            messagebox.showinfo(APP_NAME, msg)
            self.status.set("已完成一鍵移除。")
            self.refresh_status()
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set("移除失敗。")

    def on_test(self) -> None:
        try:
            test_sound()
            self.status.set("已送出測試播放。")
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            self.status.set("測試播放失敗。")


def main() -> int:
    if not (is_windows() or is_macos()):
        messagebox.showerror(APP_NAME, "目前只支援 Windows 和 macOS。")
        return 1
    app = App()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
