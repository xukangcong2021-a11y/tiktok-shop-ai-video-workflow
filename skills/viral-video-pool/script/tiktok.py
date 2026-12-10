"""Use the portable download catalog when the normal TikTok download fails."""

import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from media import best_effort_metadata, download, probe, process, read_json, write_json


def matches_domain(url, domain):
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    return parts.scheme == "https" and not parts.username and (host == domain or host.endswith("." + domain))


def is_tiktok(url):
    return matches_domain(url, "tiktok.com")


def video_id(url):
    match = re.search(r"/video/(\d+)(?:/|$)", urlsplit(url).path) if is_tiktok(url) else None
    return match[1] if match else ""


def canonical_url(url, info):
    """Resolve short links and lookup-by-ID URLs to the real video path when known."""
    if not is_tiktok(url):
        return url
    reported = info.get("webpage_url") or ""
    origin = reported if isinstance(reported, str) and video_id(reported) else url
    identifier = video_id(origin) or str(info.get("id") or "")
    if not identifier.isdecimal() or (video_id(url) and video_id(url) != identifier):
        return url
    path = urlsplit(origin).path
    expected_path = re.fullmatch(r"/@([A-Za-z0-9_.]+)/video/\d+/?", path)
    account = expected_path[1] if expected_path else ""
    if account in {"", "_"}:
        account = info.get("uploader") or info.get("author") or ""
    if isinstance(account, str) and account != "_" and re.fullmatch(r"[A-Za-z0-9_.]+", account):
        return f"https://www.tiktok.com/@{account}/video/{identifier}"
    return origin


def quota_exhausted(message):
    return bool(re.search(r"status\s*=\s*407|\bHTTP 429\b|rate limit|quota|daily limit|额度|次数已用完|次数超出|频率过高", message, re.I))


def expand_short(url):
    if video_id(url):
        return url
    result = process(["curl", "-sSL", "--max-time", "12", "--max-redirs", "5", "--proto", "=https",
                      "-o", "/dev/null", "-w", "%{url_effective}", "--", url], 15)
    return canonical_url(result.stdout, {}) if result.returncode == 0 and video_id(result.stdout) else url


def run_adapter(script, url, folder):
    clip = folder / "clip.mp4"
    result = process([sys.executable, str(script), url, str(clip)], 135)
    if result.returncode or not clip.is_file():
        lines = result.stdout.splitlines() + result.stderr.splitlines()
        message = next((line for line in lines if quota_exhausted(line)), "")
        return None, {}, (message or (lines[-1] if lines else "网页下载失败"))[:180]
    metadata = best_effort_metadata(clip.with_name("clip.mp4.meta.json"))
    return clip, metadata, metadata.get("validation", "")


class TikTokDownloads:
    def __init__(self, library):
        self.directory = library if library.is_dir() else library.parent
        self.catalog = library / "sites.json" if library.is_dir() else library
        self.unavailable = set()

    def providers(self):
        if not self.catalog.is_file():
            return
        rows = read_json(self.catalog)
        if isinstance(rows, dict):
            rows = rows.get("sites")
        if not isinstance(rows, list):
            raise ValueError("备用渠道/sites.json 需要提供站点数组")
        names = {row.get("name", "") for row in rows if isinstance(row, dict)}
        for label, script in (("TikWM", "tikwm_download.py"), ("效率坊", "tiktok_download.py"),
                              ("TikTok 直连", "tiktok_browser_download.py")):
            location = self.directory / "scripts" / script
            if label in names and location.is_file():
                yield label, lambda url, folder, path=location: run_adapter(path, url, folder)

    def acquire(self, url, directory, enabled):
        clip, info, note = download(url, directory, enabled)
        if clip or not enabled:
            return clip, info, note
        attempts = [{"provider": "yt-dlp", "result": note}]
        source = canonical_url(url, info)
        directory.parent.mkdir(parents=True, exist_ok=True)
        try:
            providers = list(self.providers())
        except (ValueError, OSError) as exc:
            attempts.append({"provider": "备用渠道目录", "result": str(exc)})
            providers = []
        if providers and not video_id(source):
            try:
                source = expand_short(source)
            except ValueError:
                pass
        media = None
        for name, attempt in providers:
            if name in self.unavailable:
                attempts.append({"provider": name, "result": "本轮额度已耗尽"})
                continue
            with tempfile.TemporaryDirectory(dir=directory.parent) as temporary:
                try:
                    candidate, metadata, message = attempt(source, Path(temporary))
                    if candidate:
                        probe(candidate)
                except (ValueError, OSError) as exc:
                    candidate, metadata, message = None, {}, str(exc)
                if not candidate:
                    attempts.append({"provider": name, "result": message})
                    if quota_exhausted(message):
                        self.unavailable.add(name)
                    continue
                info.update({k: v for k, v in metadata.items() if v is not None and v != ""})
                info.update(capture_source=name, captured=datetime.now(timezone.utc).isoformat(timespec="seconds"))
                info["webpage_url"] = canonical_url(source, info)
                directory.mkdir(parents=True, exist_ok=True)
                media = directory / "clip.mp4"
                write_json(directory / "clip.info.json", info)
                candidate.replace(media)
                attempts.append({"provider": name, "result": message or "取得可解析媒体"})
                break
        write_json(directory.parent / f"{directory.name}.attempts.json", attempts)
        return media, info, "" if media else "已尝试可用下载渠道，详情见下载日志"
