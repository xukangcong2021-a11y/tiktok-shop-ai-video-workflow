#!/usr/bin/env python3
"""Cross-platform environment checker for TikTok Shop AI Video Workflow (DeepSeek Harness & Antigravity)."""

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
    print("-" * 64)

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

    # Optional agent CLI detection
    dsh_ok, dsh_path = check_cmd("dsh")
    print(f"{'✅' if dsh_ok else 'ℹ️'} {'DeepSeek dsh':<16} {dsh_path if dsh_ok else '未在 PATH 检测到（如用 Antigravity 可忽略）'}")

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

    # Skills check across DeepSeek Harness (~/.dsh/skills, ~/.agents/skills) and Antigravity (~/.gemini/config/skills)
    print("-" * 64)
    roots = [
        ("DeepSeek Harness (~/.dsh/skills)", Path.home() / ".dsh" / "skills"),
        ("Shared Agents (~/.agents/skills)", Path.home() / ".agents" / "skills"),
        ("Antigravity (~/.gemini/config/skills)", Path.home() / ".gemini" / "config" / "skills"),
    ]
    required_skills = ("product-video-vault", "product-intel-template", "viral-video-pool")
    any_root_complete = False
    for label, root in roots:
        found = [sk for sk in required_skills if (root / sk / "SKILL.md").is_file()]
        if len(found) == len(required_skills):
            any_root_complete = True
            print(f"✅ {label}: 3/3 Skills 就绪")
        else:
            print(f"ℹ️ {label}: {len(found)}/3 Skills")

    if not any_root_complete:
        all_ok = False
        print("❌ 尚未在任何 Agent Skills 目录检测到完整的 3 个核心 Skills，请先运行 install_mac.sh / install_win.ps1")

    print("-" * 64)
    print("🎉 所有核心依赖已就绪！" if all_ok else "⚠️ 存在缺失项，请按上方提示补装后再运行工作流。")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
