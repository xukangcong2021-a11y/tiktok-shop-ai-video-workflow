#!/usr/bin/env python3
"""Cross-platform environment checker for TikTok Shop AI Video Workflow (all mainstream AI agents)."""

import importlib.util
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def check_cmd(name: str) -> tuple[bool, str]:
    path = shutil.which(name)
    return (True, path) if path else (False, "未安装 / 未加入 PATH")


def check_py_pkg(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def main() -> int:
    system = platform.system()
    print(f"OS: {system} ({platform.machine()}) | Python: {platform.python_version()}")
    print("-" * 68)

    checks = [
        ("ffmpeg", *check_cmd("ffmpeg")),
        ("ffprobe", *check_cmd("ffprobe")),
        ("yt-dlp", *check_cmd("yt-dlp")),
        ("fastmoss CLI", *check_cmd("fastmoss")),
        ("ego-browser", *check_cmd("ego-browser")),
    ]

    all_ok = True
    for label, ok, detail in checks:
        icon = "✅" if ok else "❌"
        print(f"{icon} {label:<16} {detail}")
        if not ok:
            all_ok = False

    # Whisper check
    if system == "Darwin":
        w_ok = check_py_pkg("mlx_whisper") or check_py_pkg("faster_whisper")
        w_name = "mlx_whisper" if check_py_pkg("mlx_whisper") else ("faster_whisper" if check_py_pkg("faster_whisper") else "未安装 (建议 pip install mlx-whisper)")
    else:
        w_ok = check_py_pkg("faster_whisper")
        w_name = "faster_whisper" if w_ok else "未安装 (请运行 pip install faster-whisper)"
    print(f"{'✅' if w_ok else '❌'} {'离线语音转写':<13} {w_name}")
    if not w_ok:
        all_ok = False

    # FastMoss login status
    if shutil.which("fastmoss"):
        try:
            out = subprocess.check_output(["fastmoss", "whoami"], stderr=subprocess.STDOUT, text=True, timeout=10)
            logged = '"authenticated": true' in out or '"logged_in": true' in out
            print(f"{'✅' if logged else '⚠️'} {'FastMoss 登录态':<13} {'已登录' if logged else '未登录，请运行: fastmoss login --oauth'}")
        except Exception:
            print("⚠️ FastMoss 登录态    检测超时或未登录，请运行: fastmoss login --oauth")

    # Skills check across all mainstream AI agents
    print("-" * 68)
    print("已检测到的 Agent Skills 目录：")
    home = Path.home()
    roots = [
        ("Universal (~/.agents/skills)", home / ".agents" / "skills"),
        ("Claude Code (~/.claude/skills)", home / ".claude" / "skills"),
        ("OpenAI Codex (~/.codex/skills)", home / ".codex" / "skills"),
        ("Cursor (~/.cursor/skills)", home / ".cursor" / "skills"),
        ("DeepSeek Harness (~/.dsh/skills)", home / ".dsh" / "skills"),
        ("Antigravity (~/.gemini/config/skills)", home / ".gemini" / "config" / "skills"),
        ("Gemini CLI (~/.gemini/skills)", home / ".gemini" / "skills"),
        ("OpenCode (~/.config/opencode/skills)", home / ".config" / "opencode" / "skills"),
        ("Windsurf (~/.codeium/windsurf/skills)", home / ".codeium" / "windsurf" / "skills"),
        ("OpenClaw (~/.openclaw/skills)", home / ".openclaw" / "skills"),
        ("WorkBuddy/CodeBuddy (~/.codebuddy/skills)", home / ".codebuddy" / "skills"),
    ]
    required_skills = ("product-video-vault", "product-intel-template", "viral-video-pool", "lingtu-ai-publish")
    total_skills = len(required_skills)
    ready_count = 0
    for label, root in roots:
        found = [sk for sk in required_skills if (root / sk / "SKILL.md").is_file()]
        if len(found) == total_skills:
            ready_count += 1
            print(f"  ✅ {label}: {total_skills}/{total_skills} Skills 就绪")
        elif root.parent.exists():
            print(f"  ⚠️ {label}: {len(found)}/{total_skills} Skills（目录存在但未装齐）")

    if ready_count == 0:
        all_ok = False
        print(f"  ❌ 尚未在任何 Agent Skills 目录检测到完整的 {total_skills} 个核心 Skills，请先运行 install_mac.sh / install_win.ps1")

    print("-" * 68)
    print("🎉 所有核心依赖与至少 1 个 Agent 环境已就绪！" if all_ok else "⚠️ 存在缺失项，请按上方提示补装后再运行工作流。")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
