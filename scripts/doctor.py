#!/usr/bin/env python3
"""Cross-platform environment checker for TikTok Shop AI Video Workflow."""

import importlib.util
import os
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
    print("-" * 58)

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

    # Skills check
    skills_dir = Path.home() / ".gemini" / "config" / "skills"
    print("-" * 58)
    for sk in ("product-video-vault", "product-intel-template", "viral-video-pool"):
        exists = (skills_dir / sk / "SKILL.md").is_file()
        print(f"{'✅' if exists else '❌'} Skill: {sk:<24} {skills_dir / sk if exists else '未安装'}")
        if not exists:
            all_ok = False

    print("-" * 58)
    print("🎉 所有核心依赖已就绪！" if all_ok else "⚠️ 存在缺失项，请按上方提示补装后再运行工作流。")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
