#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_MODE="${1:-auto}" # auto | all | claude | codex | cursor | dsh | antigravity | gemini | opencode | windsurf | openclaw | codebuddy

echo "=================================================================="
echo " TikTok Shop AI Video Workflow - macOS 全主流 Agent 一键部署"
echo " 当前模式: $TARGET_MODE"
echo " 可选模式: auto(默认自动识别) | all | claude | codex | cursor | dsh"
echo "           antigravity | gemini | opencode | windsurf | openclaw | codebuddy"
echo "=================================================================="

install_skills_to() {
  local label="$1"
  local dest_dir="$2"
  mkdir -p "$dest_dir"
  for skill in product-video-vault product-intel-template viral-video-pool lingtu-ai-publish; do
    rm -rf "$dest_dir/$skill"
    cp -R "$REPO_DIR/skills/$skill" "$dest_dir/$skill"
  done
  echo "  ✅ [$label] 已部署 4 个核心 Skills → $dest_dir"
}

echo "[1/4] 正在部署核心 Skills..."
# 始终安装到通用跨 Agent 标准目录 ~/.agents/skills（Codex / OpenCode / dsh / Cursor / CodeBuddy 通用）
install_skills_to "Universal (~/.agents)" "$HOME/.agents/skills"

case "$TARGET_MODE" in
  auto)
    [[ -d "$HOME/.claude" ]] || command -v claude >/dev/null 2>&1 && install_skills_to "Claude Code" "$HOME/.claude/skills"
    [[ -d "$HOME/.codex" ]] || command -v codex >/dev/null 2>&1 && install_skills_to "OpenAI Codex" "$HOME/.codex/skills"
    [[ -d "$HOME/.cursor" ]] && install_skills_to "Cursor" "$HOME/.cursor/skills"
    [[ -d "$HOME/.dsh" ]] || command -v dsh >/dev/null 2>&1 && install_skills_to "DeepSeek Harness" "$HOME/.dsh/skills"
    [[ -d "$HOME/.gemini/antigravity" || -d "$HOME/.gemini/config" ]] && install_skills_to "Antigravity" "$HOME/.gemini/config/skills"
    [[ -d "$HOME/.gemini" ]] && command -v gemini >/dev/null 2>&1 && install_skills_to "Gemini CLI" "$HOME/.gemini/skills"
    [[ -d "$HOME/.config/opencode" ]] || command -v opencode >/dev/null 2>&1 && install_skills_to "OpenCode" "$HOME/.config/opencode/skills"
    [[ -d "$HOME/.codeium/windsurf" ]] && install_skills_to "Windsurf" "$HOME/.codeium/windsurf/skills"
    [[ -d "$HOME/.openclaw" ]] || command -v openclaw >/dev/null 2>&1 && install_skills_to "OpenClaw" "$HOME/.openclaw/skills"
    [[ -d "$HOME/.codebuddy" ]] || command -v codebuddy >/dev/null 2>&1 && install_skills_to "WorkBuddy/CodeBuddy" "$HOME/.codebuddy/skills"
    ;;
  all)
    install_skills_to "Claude Code" "$HOME/.claude/skills"
    install_skills_to "OpenAI Codex" "$HOME/.codex/skills"
    install_skills_to "Cursor" "$HOME/.cursor/skills"
    install_skills_to "DeepSeek Harness" "$HOME/.dsh/skills"
    install_skills_to "Antigravity" "$HOME/.gemini/config/skills"
    install_skills_to "Gemini CLI" "$HOME/.gemini/skills"
    install_skills_to "OpenCode" "$HOME/.config/opencode/skills"
    install_skills_to "Windsurf" "$HOME/.codeium/windsurf/skills"
    install_skills_to "OpenClaw" "$HOME/.openclaw/skills"
    install_skills_to "WorkBuddy/CodeBuddy" "$HOME/.codebuddy/skills"
    ;;
  claude)      install_skills_to "Claude Code" "$HOME/.claude/skills" ;;
  codex)       install_skills_to "OpenAI Codex" "$HOME/.codex/skills" ;;
  cursor)      install_skills_to "Cursor" "$HOME/.cursor/skills" ;;
  dsh)         install_skills_to "DeepSeek Harness" "$HOME/.dsh/skills" ;;
  antigravity) install_skills_to "Antigravity" "$HOME/.gemini/config/skills" ;;
  gemini)      install_skills_to "Gemini CLI" "$HOME/.gemini/skills" ;;
  opencode)    install_skills_to "OpenCode" "$HOME/.config/opencode/skills" ;;
  windsurf)    install_skills_to "Windsurf" "$HOME/.codeium/windsurf/skills" ;;
  openclaw)    install_skills_to "OpenClaw" "$HOME/.openclaw/skills" ;;
  codebuddy)   install_skills_to "WorkBuddy/CodeBuddy" "$HOME/.codebuddy/skills" ;;
  *)
    echo "❌ 未知参数: $TARGET_MODE"
    exit 1
    ;;
esac

echo "[2/4] 检查媒体依赖 (ffmpeg / yt-dlp)..."
if command -v brew >/dev/null 2>&1; then
  command -v ffmpeg >/dev/null 2>&1 || brew install ffmpeg
  command -v yt-dlp >/dev/null 2>&1 || brew install yt-dlp
else
  echo "  ⚠️ 未检测到 Homebrew，请手动安装 ffmpeg 与 yt-dlp（https://brew.sh）"
fi

echo "[3/4] 检查离线转写引擎 (mlx-whisper)..."
if python3 -c "import mlx_whisper" 2>/dev/null; then
  echo "  ✅ mlx_whisper 已就绪"
else
  echo "  正在安装 mlx-whisper..."
  python3 -m pip install --user -U mlx-whisper || echo "  ⚠️ mlx-whisper 安装失败（若为 Intel Mac，请改用 pip install faster-whisper）"
fi

echo "[4/4] 检查 FastMoss CLI..."
if command -v fastmoss >/dev/null 2>&1; then
  echo "  ✅ fastmoss CLI 已安装 ($(fastmoss --version 2>/dev/null || true))"
else
  if command -v npm >/dev/null 2>&1; then
    npm install -g @fastmoss/cli@latest
  else
    echo "  ⚠️ 未检测到 npm，请先安装 Node.js (>=18) 后执行: npm install -g @fastmoss/cli@latest"
  fi
fi

echo ""
echo "=================================================================="
echo " 部署完成！正在运行环境自检..."
echo "=================================================================="
python3 "$REPO_DIR/scripts/doctor.py"
echo ""
echo "下一步（仅首次需要）："
echo "  1. 登录 FastMoss CLI:  fastmoss login --oauth"
echo "  2. 安装并在 ego-browser 中登录以下两个后台："
echo "     - TikTok 广告户 AI 出片后台: https://ads.tiktok.com/creative/creativestudio/create"
echo "     - 灵途 AI 矩阵发布后台:      https://app.ailingtu.com/video-post （授权多个带货账号）"
echo "  3. （可选）按你使用的 Agent 配置 MCP（详见 README.md 的主流 Agent 对照表与 config/ 目录）"
echo "  4. 复制 prompts/universal-3stage-workflow.md 替换站点/类目参数，发给任意 Agent 即可运行！"
echo "  5. 看片选定成片后，直接对 Agent 说：『用灵途AI发布，商品ID xxxxxx，发到账号 xxx』即可自动定时发布。"
