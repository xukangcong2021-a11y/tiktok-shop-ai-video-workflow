#!/usr/bin/env python3
"""Download a single public video into a project directory and test decoding."""

import argparse
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "script"))
from media import download, ffmpeg, probe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    try:
        source = urlsplit(args.url)
        if source.scheme not in {"http", "https"} or not source.hostname or source.username:
            raise ValueError("请输入公开视频链接")
        file, _, note = download(args.url, args.output_dir, enabled=True)
        if file is None:
            raise ValueError(note)
        info = probe(file)
        ffmpeg("-xerror", "-i", str(file), "-map", "0:V:0", "-map", "0:a:0?", "-f", "null", "-", timeout=120)
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"{file}  ·  {info['duration']} 秒  ·  完整解码通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
