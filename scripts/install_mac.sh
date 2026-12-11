#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_MODE="${1:-all}" # all | dsh | antigravity

echo "============================================================"
echo " TikTok Shop AI Video Workflow - macOS 一键部署"
echo " 支持：DeepSeek Harness (dsh) & Antigravity（当前模式: $TARGET_MODE）"
echo "============================================================"

install_skills_to() {
  local dest_dir="$1"
  mkdir -p "$dest_dir"
  for skill in product-video-vault product-intel-template viral-video-pool; do
    rm -rf "$dest_dir/$skill"
    cp -R "$REPO_DIR/skills/$skill" "$dest_dir/$skill"
  done
  echo "  ✅ 已同步 3 个核心 Skills → $dest_dir"
}

# 1. 部署核心 Skills（同时兼容 DeepSeek Harness 与 Antigravity）
echo "[1/4] 正在部署核心 Skills..."
if [[ "$TARGET_MODE" == "all" || "$TARGET_MODE" == "dsh" ]]; then
  install_skills_to "$HOME/.dsh/skills"
  install_skills_to "$HOME/.agents/skills"
fi
if [[ "$TARGET_MODE" == "all" || "$TARGET_MODE" == "antigravity" ]]; then
  install_skills_to "$HOME/.gemini/config/skills"
fi

# 2. 检查/安装基础媒体工具 (ffmpeg, yt-dlp)
echo "[2/4] 检查媒体依赖 (ffmpeg / yt-dlp)..."
if command -v brew >/dev/null 2>&1; then
  command -v ffmpeg >/dev/null 2>&1 || brew install ffmpeg
  command -v yt-dlp >/dev/null 2>&1 || brew install yt-dlp
else
  echo "  ⚠️ 未检测到 Homebrew，请手动安装 ffmpeg 与 yt-dlp（https://brew.sh）"
fi

# 3. 安装离线语音转写 (Apple Silicon 优先 mlx-whisper)
echo "[3/4] 检查离线转写引擎 (mlx-whisper)..."
if python3 -c "import mlx_whisper" 2>/dev/null; then
  echo "  ✅ mlx_whisper 已就绪"
else
  echo "  正在安装 mlx-whisper..."
  python3 -m pip install --user -U mlx-whisper || echo "  ⚠️ mlx-whisper 安装失败（若为 Intel Mac，请改用 pip install faster-whisper）"
fi

# 4. 安装 FastMoss CLI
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
echo "============================================================"
echo " 部署完成！正在运行环境自检..."
echo "============================================================"
python3 "$REPO_DIR/scripts/doctor.py"
echo ""
echo "下一步（仅首次需要）："
echo "  1. 登录 FastMoss CLI:  fastmoss login --oauth"
echo "  2. 安装并在 ego-browser 中登录 TikTok 广告户后台: https://ads.tiktok.com/creative/creativestudio/create"
echo "  3. （可选）配置 MCP："
echo "     - DeepSeek Harness (dsh)：参考 config/dsh_cordis.patch.example.yml 合并到 ~/.dsh/cordis.patch.yml 并重启 dsh"
echo "     - Antigravity：参考 config/mcp_config.example.json 合并到 MCP 配置"
echo "  4. 复制 prompts/universal-3stage-workflow.md 替换市场/类目参数，发给你的 Agent 即可运行！"
