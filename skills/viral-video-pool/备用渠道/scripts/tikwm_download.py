#!/usr/bin/env python3
"""Download a public TikTok video through TikWM and verify the resulting media."""

import argparse
import sys
import tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script"))
from media import best_effort_metadata, ffmpeg, number, probe, process, write_json
from tiktok import is_tiktok, matches_domain, video_id


def download(url, clip, folder):
    if not is_tiktok(url):
        raise ValueError("请输入公开 TikTok 视频链接")
    reply = folder / "api.json"
    result = process(["curl", "-sS", "--max-time", "25", "-o", str(reply), "-w", "%{http_code}",
                      "--data-urlencode", f"url={url}", "--data-urlencode", "hd=1", "https://www.tikwm.com/api/"], 28)
    if result.returncode or result.stdout != "200":
        raise ValueError(f"解析请求 HTTP {result.stdout or '不可达'}")
    payload = best_effort_metadata(reply)
    data = payload.get("data")
    if payload.get("code") != 0 or not isinstance(data, dict):
        raise ValueError(str(payload.get("msg") or "解析响应没有媒体数据")[:180])
    if video_id(url) and str(data.get("id") or "") != video_id(url):
        raise ValueError("返回的视频 ID 与输入不一致")
    hd = bool(data.get("hdplay"))
    media = data.get("hdplay") or data.get("play")
    if not isinstance(media, str) or not media:
        raise ValueError("未取得媒体地址")
    address = urljoin("https://www.tikwm.com/", media)
    cdns = ("tiktokcdn.com", "tiktokcdn-us.com", "tiktokv.com", "byteoversea.com", "muscdn.com", "tikwm.com")
    if urlsplit(address).path in {"", "/"} or not any(matches_domain(address, name) for name in cdns):
        raise ValueError("未取得受支持的媒体链接")
    result = process(["curl", "-fsSL", "--max-time", "75", "--max-redirs", "5", "--proto", "=https",
                      "-H", "Referer: https://www.tiktok.com/", "-o", str(clip), "--", address], 80)
    if result.returncode or not clip.is_file():
        raise ValueError("媒体服务器下载失败")

    actual = probe(clip)
    duration = number(data.get("duration"))
    if duration and abs(actual["duration"] - duration) > max(1, duration * .02):
        raise ValueError("媒体时长与解析信息不一致")
    ffmpeg("-xerror", "-i", str(clip), "-map", "0:V:0", "-map", "0:a:0?", "-f", "null", "-", timeout=55)
    expected = number(data.get("hd_size" if hd else "size"))
    note = "实际媒体大小与解析尺寸有差异，已通过时长和完整解码校验" if expected and clip.stat().st_size != expected else "媒体通过完整解码校验"
    author = data.get("author") if isinstance(data.get("author"), dict) else {}
    return {"id": data.get("id"), "title": data.get("title"), "uploader": author.get("unique_id"),
            "duration": actual["duration"], "view_count": data.get("play_count"),
            "like_count": data.get("digg_count"), "comment_count": data.get("comment_count"),
            "repost_count": data.get("share_count"), "save_count": data.get("collect_count"), "validation": note}


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("url")
    command.add_argument("target", type=Path)
    args = command.parse_args()
    args.target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(dir=args.target.parent) as staging:
            folder = Path(staging)
            clip = folder / "clip.mp4"
            metadata = download(args.url, clip, folder)
            write_json(args.target.with_name(args.target.name + ".meta.json"), metadata)
            clip.replace(args.target)
        print(metadata["validation"])
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
