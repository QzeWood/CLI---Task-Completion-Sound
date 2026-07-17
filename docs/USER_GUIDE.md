# 使用指南

這個工具是「AI 工具 / 終端機完成提示音設定器」。你可以選擇一個音效，讓 Codex、PowerShell、Bash、Zsh 或任意命令在完成時播放提示音。

## 適合誰使用

- 常常讓 Codex 跑任務，想知道它什麼時候停下來的人。
- 常常執行 build、test、data processing、AI agent 等長任務的人。
- 不想手動改 shell 設定檔的人。

## 建議音效

建議使用 1-3 秒的短音效。

不建議使用太長的音樂，因為任務完成時會播放，太長會打斷工作節奏。

## GUI 選項說明

### Codex

設定 `~/.codex/hooks.json`。

啟用後，Codex 在以下事件會播放提示音：

- `Stop`
- `PermissionRequest`

### 終端機長任務

讓 shell 指令執行超過門檻秒數才播放提示音。

預設建議 30 秒，避免 `cd`、`ls` 這類短命令一直播放。

Windows 會設定 PowerShell profile。

macOS 會設定：

```text
~/.bashrc
~/.zshrc
```

### notify-run

產生一個手動 wrapper。

Windows 範例：

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\.codex\notify\notify-run.ps1" npm run build
```

macOS 範例：

```bash
~/.codex/notify/notify-run npm run build
```

## 一鍵移除

點「一鍵移除本工具設定」會移除：

- 本工具加入的 Codex hooks
- 本工具加入到 shell 設定檔的 marker block

其他非本工具加入的設定會保留。

## 常見問題

### Windows 跳出 SmartScreen 怎麼辦？

這個 exe 是本機用 PyInstaller 打包的，沒有程式碼簽章。若 SmartScreen 提示未知發行者，可以選「其他資訊」再選「仍要執行」。

### macOS 打不開 app 怎麼辦？

在 Finder 中對 app 按右鍵，選「打開」，再確認一次。

### 設定後終端機沒有聲音？

重開終端機。Shell 設定檔通常要新開 session 才會生效。

### 可以用完整歌曲嗎？

可以，但不建議。短音效更適合完成提示。
