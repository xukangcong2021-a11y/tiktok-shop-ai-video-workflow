#Requires -Version 5.1
param(
    [ValidateSet("auto", "all", "claude", "codex", "cursor", "dsh", "antigravity", "gemini", "opencode", "windsurf", "openclaw", "codebuddy")]
    [string]$Target = "auto"
)
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$HomeDir = $env:USERPROFILE

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host " TikTok Shop AI Video Workflow - Windows 全主流 Agent 一键部署" -ForegroundColor Cyan
Write-Host " 当前模式: $Target" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan

function Install-SkillsTo([string]$Label, [string]$DestDir) {
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    foreach ($skill in @("product-video-vault", "product-intel-template", "viral-video-pool", "lingtu-ai-publish")) {
        $dest = Join-Path $DestDir $skill
        if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
        Copy-Item -Recurse -Force (Join-Path $RepoDir "skills\$skill") $dest
    }
    Write-Host "  [OK] [$Label] 已部署 4 个核心 Skills -> $DestDir" -ForegroundColor Green
}

Write-Host "[1/4] 正在部署核心 Skills..."
# 始终安装到跨 Agent 通用标准目录 ~/.agents/skills
Install-SkillsTo "Universal (~/.agents)" (Join-Path $HomeDir ".agents\skills")

$agentMap = @(
    @{ Key="claude";      Label="Claude Code";         Dir=(Join-Path $HomeDir ".claude\skills");           DetectDir=(Join-Path $HomeDir ".claude");          Cmd="claude" },
    @{ Key="codex";       Label="OpenAI Codex";        Dir=(Join-Path $HomeDir ".codex\skills");            DetectDir=(Join-Path $HomeDir ".codex");           Cmd="codex" },
    @{ Key="cursor";      Label="Cursor";              Dir=(Join-Path $HomeDir ".cursor\skills");           DetectDir=(Join-Path $HomeDir ".cursor");          Cmd="" },
    @{ Key="dsh";         Label="DeepSeek Harness";    Dir=(Join-Path $HomeDir ".dsh\skills");              DetectDir=(Join-Path $HomeDir ".dsh");             Cmd="dsh" },
    @{ Key="antigravity"; Label="Antigravity";         Dir=(Join-Path $HomeDir ".gemini\config\skills");    DetectDir=(Join-Path $HomeDir ".gemini\config");   Cmd="agy" },
    @{ Key="gemini";      Label="Gemini CLI";          Dir=(Join-Path $HomeDir ".gemini\skills");           DetectDir=(Join-Path $HomeDir ".gemini");          Cmd="gemini" },
    @{ Key="opencode";    Label="OpenCode";            Dir=(Join-Path $HomeDir ".config\opencode\skills");  DetectDir=(Join-Path $HomeDir ".config\opencode"); Cmd="opencode" },
    @{ Key="windsurf";    Label="Windsurf";            Dir=(Join-Path $HomeDir ".codeium\windsurf\skills"); DetectDir=(Join-Path $HomeDir ".codeium\windsurf");Cmd="" },
    @{ Key="openclaw";    Label="OpenClaw";            Dir=(Join-Path $HomeDir ".openclaw\skills");         DetectDir=(Join-Path $HomeDir ".openclaw");        Cmd="openclaw" },
    @{ Key="codebuddy";   Label="WorkBuddy/CodeBuddy"; Dir=(Join-Path $HomeDir ".codebuddy\skills");        DetectDir=(Join-Path $HomeDir ".codebuddy");       Cmd="codebuddy" }
)

foreach ($a in $agentMap) {
    $shouldInstall = $false
    if ($Target -eq "all" -or $Target -eq $a.Key) {
        $shouldInstall = $true
    } elseif ($Target -eq "auto") {
        $hasDir = Test-Path $a.DetectDir
        $hasCmd = ($a.Cmd -ne "") -and [bool](Get-Command $a.Cmd -ErrorAction SilentlyContinue)
        if ($hasDir -or $hasCmd) { $shouldInstall = $true }
    }
    if ($shouldInstall) {
        Install-SkillsTo $a.Label $a.Dir
    }
}

Write-Host "[2/4] 检查媒体依赖 (ffmpeg / yt-dlp)..."
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --id Gyan.FFmpeg -e --silent
    } else {
        Write-Host "  [WARN] 请手动安装 ffmpeg 并加入 PATH" -ForegroundColor Yellow
    }
}
if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) {
    python -m pip install --user -U yt-dlp
}

Write-Host "[3/4] 检查离线转写引擎 (faster-whisper)..."
python -c "import faster_whisper" 2>$null
if ($LASTEXITCODE -ne 0) {
    python -m pip install --user -U faster-whisper
} else {
    Write-Host "  [OK] faster-whisper 已就绪" -ForegroundColor Green
}

Write-Host "[4/4] 检查 FastMoss CLI..."
if (-not (Get-Command fastmoss -ErrorAction SilentlyContinue)) {
    if (Get-Command npm -ErrorAction SilentlyContinue) {
        npm install -g @fastmoss/cli@latest
    } else {
        Write-Host "  [WARN] 未检测到 npm，请先安装 Node.js (>=18) 后运行: npm install -g @fastmoss/cli@latest" -ForegroundColor Yellow
    }
} else {
    Write-Host "  [OK] fastmoss CLI 已安装" -ForegroundColor Green
}

Write-Host ""
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host " 部署完成！正在运行环境自检..." -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
python (Join-Path $RepoDir "scripts\doctor.py")

Write-Host ""
Write-Host "下一步（仅首次需要）：" -ForegroundColor Yellow
Write-Host "  1. 登录 FastMoss CLI:  fastmoss login --oauth"
Write-Host "  2. 安装 Ego Lite (ego-browser) 并登录以下两个后台："
Write-Host "     - TikTok 广告户 AI 出片后台: https://ads.tiktok.com/creative/creativestudio/create"
Write-Host "     - 灵途 AI 矩阵发布后台:      https://app.ailingtu.com/video-post （授权多个带货账号）"
Write-Host "  3. （可选）按你使用的 Agent 配置 MCP（详见 README.md 的主流 Agent 对照表与 config\ 目录）"
Write-Host "  4. 复制 prompts\universal-3stage-workflow.md 替换站点/类目参数，发给任意 Agent 即可运行！"
Write-Host "  5. 看片选定成片后，直接对 Agent 说：『用灵途AI发布，商品ID xxxxxx，发到账号 xxx』即可自动定时发布。"
