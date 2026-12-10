"""Create a new portable project from the bundled resources."""

import importlib.util
import shutil
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = "viral-video-pool"
RESOURCE_DIRS = ("script", "下载工具", "备用渠道", "html模板")
OUTPUT_DIRS = ("对标视频原文件", "html报告库")


def create_project(args):
    parent = args.parent.expanduser().resolve()
    name = args.name.strip()
    if not parent.is_dir():
        raise ValueError("请选择现有的父目录")
    if not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise ValueError("项目名需要是单个文件夹名")
    destination = parent / name
    if destination.exists() or destination.is_symlink():
        raise ValueError(f"项目已存在 {destination}")

    source_skill = ROOT / "skill" / SKILL
    if not (source_skill / "SKILL.md").is_file():
        source_skill = ROOT
    ignore = shutil.ignore_patterns("__pycache__", ".DS_Store", "工作区")
    with tempfile.TemporaryDirectory(prefix=".video-pool-", dir=parent) as staging:
        project = Path(staging) / "project"
        skill = project / "skill" / SKILL
        skill.mkdir(parents=True)
        shutil.copy2(source_skill / "SKILL.md", skill / "SKILL.md")
        for name in ("agents", "references"):
            shutil.copytree(source_skill / name, skill / name, ignore=ignore)
        for name in RESOURCE_DIRS:
            shutil.copytree(ROOT / name, project / name, ignore=ignore)
        for name in ("README.md", "SKILL-README.md"):
            shutil.copy2(ROOT / name, project / name)
        for name in OUTPUT_DIRS:
            (project / name).mkdir()
        (project / "script" / "工作区").mkdir()
        project.rename(destination)
    print(destination)


def doctor(_args):
    mandatory = ("ffmpeg", "ffprobe")
    optional = ("yt-dlp", "curl")
    for name in (*mandatory, *optional):
        print(f"{name}  {'可用' if shutil.which(name) else '缺少'}")
    for module in ("playwright", "mlx_whisper"):
        print(f"{module}  {'可用' if importlib.util.find_spec(module) else '未安装（可选）'}")
    for relative in ("下载工具/README.md", "备用渠道/sites.json", "html模板/index.html"):
        print(f"{relative}  {'就绪' if (ROOT / relative).is_file() else '缺少'}")
    if any(not shutil.which(name) for name in mandatory):
        raise ValueError("本地视频处理需要 FFmpeg 和 ffprobe")
