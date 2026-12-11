#Requires -Version 5.1
param(
    [ValidateSet("all", "dsh", "antigravity")]
    [string]$Target = "all"
)
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " TikTok Shop AI Video Workflow - Windows 一键部署" -ForegroundColor Cyan
Write-Host " 支持：DeepSeek Harness (dsh) & Antigravity（模式: $Target）" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

function Install-SkillsTo([string]$DestDir) {
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    foreach ($skill in @("product-video-vault", "product-intel-template", "viral-video-pool")) {
        $dest = Join-Path $DestDir $skill
        if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
        Copy-Item -Recurse -Force (Join-Path $RepoDir "skills\$skill") $dest
    }
    Write-Host "  [OK] 已同步 3 个核心 Skills -> $DestDir" -ForegroundColor Green
}

# 1. 部署核心 Skills
Write-Host "[1/4] 正在部署核心 Skills..."
if ($Target -eq "all" -or $Target -eq "dsh") {
    Install-SkillsTo (Join-Path $env:USERPROFILE ".dsh\skills")
    Install-SkillsTo (Join-Path $env:USERPROFILE ".agents\skills")
}
if ($Target -eq "all" -or $Target -eq "antigravity") {
    Install-SkillsTo (Join-Path $env:USERPROFILE ".gemini\config\skills")
}

# 2. 检查/安装 ffmpeg 与 yt-dlp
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

# 3. 安装离线语音转写 (Windows 使用 faster-whisper)
Write-Host "[3/4] 检查离线转写引擎 (faster-whisper)..."
python -c "import faster_whisper" 2>$null
if ($LASTEXITCODE -ne 0) {
    python -m pip install --user -U faster-whisper
} else {
    Write-Host "  [OK] faster-whisper 已就绪" -ForegroundColor Green
}

# 4. 安装 FastMoss CLI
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
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " 部署完成！正在运行环境自检..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
python (Join-Path $RepoDir "scripts\doctor.py")

Write-Host ""
Write-Host "下一步（仅首次需要）：" -ForegroundColor Yellow
Write-Host "  1. 登录 FastMoss CLI:  fastmoss login --oauth"
Write-Host "  2. 安装并在 ego-browser 中登录 TikTok 广告户后台: https://ads.tiktok.com/creative/creativestudio/create"
Write-Host "  3. （可选）配置 MCP："
Write-Host "     - DeepSeek Harness (dsh)：参考 config\dsh_cordis.patch.example.yml 合并到 %USERPROFILE%\.dsh\cordis.patch.yml 并重启 dsh"
Write-Host "     - Antigravity：参考 config\mcp_config.example.json 合并到 MCP 配置"
Write-Host "  4. 复制 prompts\universal-3stage-workflow.md 替换市场/类目参数，发给你的 Agent 即可运行！"
