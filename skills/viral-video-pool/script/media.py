"""Download public clips and prepare local, time-stamped video evidence."""

import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path


VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".mts", ".m2ts", ".mpg", ".mpeg"}
LOCAL_MODELS = ("mlx-community/whisper-large-v3-turbo", "mlx-community/whisper-small-mlx")


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:16]


def file_digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()[:16]


def number(value):
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def best_effort_metadata(path):
    """A missing or malformed sidecar should not prevent opening the video."""
    try:
        value = read_json(path)
    except (ValueError, OSError):
        return {}
    return value if isinstance(value, dict) else {}


def write_text(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(value)
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def write_json(path, value):
    write_text(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def process(args, timeout):
    try:
        return subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError(f"找不到 {args[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{args[0]} 执行超时") from exc


def checked(args, timeout=300):
    result = process(args, timeout)
    if result.returncode:
        detail = "\n".join(result.stderr.strip().splitlines()[-4:])
        raise ValueError(f"{args[0]} 处理失败\n{detail}")
    return result


def ffmpeg(*args, timeout=300):
    return checked(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *args], timeout)


def download(url, directory, enabled):
    """Return a cached/downloaded clip, available extractor metadata, and a status message."""
    def video(folder):
        return next((p for p in sorted(folder.glob("clip.*")) if p.suffix.lower() in VIDEO_EXTENSIONS and p.stat().st_size), None)

    def read_capture(path):
        data = best_effort_metadata(path)
        if data and not data.get("captured"):
            data["captured"] = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
        return data

    existing = video(directory)
    info = directory / "clip.info.json"
    if existing:
        return existing, read_capture(info), ""
    if not enabled:
        return None, {}, "已保留原视频链接"
    if not shutil.which("yt-dlp"):
        return None, {}, "当前环境缺少 yt-dlp"

    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as staging:
        folder = Path(staging)
        result = None
        try:
            result = process([
                "yt-dlp", "--ignore-config", "--no-playlist", "--no-progress",
                "--socket-timeout", "18", "--retries", "1", "--fragment-retries", "1",
                "--write-info-json", "--merge-output-format", "mp4",
                "-f", "bv*[height<=1080]+ba/b[height<=1080]/b", "-o", str(folder / "clip.%(ext)s"), "--", url,
            ], 240)
        except ValueError as exc:
            status = str(exc)
        else:
            status = "下载器未取得可播放的视频文件"
        metadata = folder / "clip.info.json"
        info_data = read_capture(metadata)
        clip = video(folder)
        if result and result.returncode == 0 and clip:
            directory.mkdir(parents=True, exist_ok=True)
            if metadata.is_file():
                metadata.replace(info)
            local_file = directory / clip.name
            clip.replace(local_file)
            return local_file, info_data, ""
        if result and result.stderr:
            write_text(directory.parent / f"{directory.name}.log", result.stderr)
        return None, info_data, status


def probe(path):
    result = checked(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)], 60)
    info = json.loads(result.stdout)
    streams = info.get("streams", [])
    stream = next((s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if not stream:
        raise ValueError("文件中没有可播放的视频轨")
    duration = number(stream.get("duration")) or number(info.get("format", {}).get("duration"))
    if duration is None or duration <= 0:
        raise ValueError("无法读取视频的有效时长")
    return {
        "duration": round(duration, 3),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "hasAudio": any(s.get("codec_type") == "audio" for s in streams),
    }


def preview(source, target):
    ffmpeg("-xerror", "-i", str(source), "-map", "0:V:0", "-map", "0:a:0?", "-map_metadata", "-1",
           "-vf", "scale='min(720,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
           "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(target), timeout=900)


def frame(video, at, target):
    ffmpeg("-ss", f"{at:.3f}", "-i", str(video), "-map", "0:V:0", "-frames:v", "1",
           "-vf", "scale='min(600,iw)':'min(780,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
           "-c:v", "mjpeg", "-q:v", "3", str(target), timeout=40)
    if not target.is_file() or not target.stat().st_size:
        raise ValueError(f"{at:.3f} 秒未能提取关键帧")


def candidate_cuts(video, duration):
    result = checked(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info", "-i", str(video),
                      "-an", "-vf", "scale=320:-2,select='gt(scene,0.29)',showinfo", "-f", "null", "-"], 300)
    cuts = []
    for match in re.finditer(r"\bpts_time:([0-9.]+)", result.stderr):
        at = round(float(match[1]), 3)
        if 0.18 < at < duration - 0.15 and (not cuts or at - cuts[-1] >= 0.18):
            cuts.append(at)
    return cuts


def samples(duration, cuts):
    boundaries = [0.0, *cuts, duration]
    post_cut = [start + min(0.28, (end - start) * 0.35) for start, end in zip(boundaries, boundaries[1:])]
    if len(post_cut) > 64:
        step = (len(post_cut) - 1) / 63
        post_cut = [post_cut[round(i * step)] for i in range(64)]
    step = max(3.0, duration / 36)
    review_points = [0.2, 1.4, 2.8, *[i * step for i in range(1, math.ceil(duration / step))]]
    points = [min(duration * 0.85, point) if point >= duration else point for point in (0.06, *post_cut)]
    for point in review_points:
        if point < duration - 0.08 and all(abs(point - chosen) > 0.4 for chosen in points):
            points.append(point)
    return sorted({round(point, 3) for point in points})


def contact_sheets(directory, frames):
    """Compose 12 already extracted JPGs per sheet. Evidence JSON indexes each tile."""
    sheets = []
    for first in range(0, len(frames), 12):
        tiles = frames[first:first + 12]
        name = f"contact-{first // 12 + 1:02}.jpg"
        filters = ("scale=208:272:force_original_aspect_ratio=decrease,"
                   "pad=208:272:(ow-iw)/2:(oh-ih)/2:color=0x21262b,"
                   f"setsar=1,tile=4x3:nb_frames={len(tiles)}:padding=4:margin=4:color=0x21262b")
        ffmpeg("-framerate", "1", "-start_number", str(first + 1), "-i", str(directory / "frame-%03d.jpg"),
               "-vf", filters, "-frames:v", "1", "-q:v", "3", str(directory / name), timeout=60)
        sheets.append({"file": name, "times": [tile["at"] for tile in tiles]})
    return sheets


def prepare_video(source, workspace):
    stat = source.stat()
    old_key = digest(f"preview-v1\n{source}\n{stat.st_size}\n{stat.st_mtime_ns}")
    existing = workspace / "media" / old_key / "evidence.json"
    if existing.is_file():
        return existing.parent, read_json(existing)
    key = digest(f"preview-v2\n{file_digest(source)}")
    directory = workspace / "media" / key
    evidence = directory / "evidence.json"
    if evidence.is_file():
        return directory, read_json(evidence)

    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        folder = Path(staging)
        video = folder / "preview.mp4"
        preview(source, video)
        info = probe(video)
        duration = info["duration"]
        if duration <= 0:
            raise ValueError("视频短于可解析的时间精度")
        frame(video, min(0.15, duration * 0.3), folder / "poster.jpg")
        cuts = candidate_cuts(video, duration)
        frames = []
        for at in samples(duration, cuts):
            name = f"frame-{len(frames) + 1:03}.jpg"
            try:
                frame(video, at, folder / name)
            except ValueError:
                # A nominal duration can extend past the last decoded video frame.
                continue
            frames.append({"at": at, "file": name})
        info.update(mediaKey=key, cutCandidates=cuts, frames=frames, sheets=contact_sheets(folder, frames))
        for item in folder.iterdir():
            item.replace(directory / item.name)
    write_json(evidence, info)
    return directory, info


def find_local_model(explicit):
    if explicit:
        if not (explicit / "config.json").is_file():
            raise ValueError("--whisper-model 需要指向包含 config.json 的本地模型目录")
        return explicit.resolve()
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        return None
    for repo in LOCAL_MODELS:
        try:
            path = Path(snapshot_download(repo, local_files_only=True))
        except (OSError, ValueError):
            continue
        if (path / "config.json").is_file() and any((path / name).is_file() for name in ("weights.safetensors", "weights.npz")):
            return path
    return None


def transcribe(directory, info, model):
    if not info["hasAudio"]:
        return {"status": "no-audio", "segments": []}
    if not model:
        return {"status": "unverified", "segments": []}
    cache = directory / f"asr-{digest(str(model))}.json"
    if cache.is_file():
        return read_json(cache)
    try:
        from mlx_whisper import transcribe as whisper

        result = whisper(str(directory / "preview.mp4"), path_or_hf_repo=str(model), verbose=None,
                         condition_on_previous_text=False, hallucination_silence_threshold=2.0, word_timestamps=True)
        segments = [{"start": round(segment["start"], 3), "end": round(segment["end"], 3), "text": segment["text"].strip()}
                    for segment in result.get("segments", []) if segment["text"].strip()]
    except Exception as exc:
        return {"status": "unverified", "segments": [], "detail": f"本地转写失败（{type(exc).__name__}）"}
    data = {"status": "asr" if segments else "unclear", "language": result.get("language"), "segments": segments}
    write_json(cache, data)
    return data
