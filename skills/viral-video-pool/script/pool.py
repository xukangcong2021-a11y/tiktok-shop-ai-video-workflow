#!/usr/bin/env python3
"""Prepare evidence, then build a portable HTML pool from reviewed analyses."""

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from media import (best_effort_metadata, digest, download, file_digest, find_local_model, frame, number,
                   prepare_video, read_json, transcribe, write_json, write_text)
from project import ROOT, create_project, doctor
from tiktok import TikTokDownloads, canonical_url, is_tiktok


ASSETS = ROOT / "html模板"
ROLES = {"开头", "痛点", "产品介绍", "使用演示", "效果展示", "场景代入", "行动引导", "结尾"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z")
PLATFORMS = {
    "tiktok.com": "tiktok", "douyin.com": "douyin", "youtube.com": "youtube",
    "youtu.be": "youtube", "instagram.com": "instagram", "facebook.com": "facebook",
    "fb.watch": "facebook", "kuaishou.com": "kuaishou", "bilibili.com": "bilibili",
}
FIELDS = ("title", "author", "authorUrl", "plays", "likes", "comments", "shares", "saves", "duration", "captured",
          "published", "followers", "bio", "cart", "cartEvidence", "relation", "selectionReason", "metadataSource")
MARKER = ".viral-video-pool"
TOLERANCE = 0.08


def filled(value):
    return value is not None and value != ""


def obj(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} 应为 JSON 对象")
    return value


def as_text(value):
    return value.strip() if isinstance(value, str) else ""


def required_text(value, label):
    value = as_text(value)
    if not value:
        raise ValueError(f"缺少 {label}")
    return value


def http_url(value):
    value = as_text(value)
    parts = urlsplit(value)
    return value if parts.scheme in {"http", "https"} and parts.hostname and not parts.username and not parts.password else ""


def source_identity(url):
    if not url:
        return "", "local"
    parsed = urlsplit(url)
    host = parsed.hostname.lower().removeprefix("www.").removeprefix("m.")
    platform = next((value for domain, value in PLATFORMS.items() if host == domain or host.endswith("." + domain)), "other")
    path = parsed.path.rstrip("/")
    query = parse_qs(parsed.query)
    key = ""
    if platform in {"tiktok", "douyin", "facebook"}:
        match = re.search(r"/(?:videos?|reels?)/(\d+)(?:/|$)", path)
        key = match[1] if match else (query.get("v", [""])[0] if platform == "facebook" else "")
    elif platform == "instagram":
        match = re.search(r"/(?:reels?|p)/([\w-]+)(?:/|$)", path)
        key = match[1] if match else ""
    elif platform == "youtube":
        if host == "youtu.be":
            key = path.lstrip("/")
        elif path.startswith(("/shorts/", "/live/", "/embed/")):
            key = path.split("/")[2]
        else:
            key = query.get("v", [""])[0]
    if key:
        return f"{platform}:{key}", platform
    # Some generic sites use query parameters as the media identity.
    suffix = f"?{parsed.query}" if parsed.query and (platform == "other" or not path) else ""
    return f"{host}{path}{suffix}", platform


def local_path(value, base):
    value = as_text(value)
    return (base / Path(value).expanduser()).resolve() if value else None


def normalize_product(value):
    product = obj(value, "product")
    result = {"name": required_text(product.get("name"), "product.name")}
    for field in ("sku", "market", "url"):
        value = http_url(product.get(field)) if field == "url" else as_text(product.get(field))
        if value:
            result[field] = value
    return result


def normalize_inputs(manifest_path):
    manifest = obj(read_json(manifest_path), "清单")
    product = normalize_product(manifest.get("product"))
    raw_videos = manifest.get("videos")
    if not isinstance(raw_videos, list) or not raw_videos:
        raise ValueError("videos 至少需要一条视频链接或本地视频")
    rows = []
    by_source = {}
    by_file = {}
    for index, raw in enumerate(raw_videos, 1):
        raw = obj(raw, f"videos[{index}]")
        url = http_url(raw.get("url"))
        if raw.get("url") and not url:
            raise ValueError(f"第 {index} 条视频的 url 需要是有效的 HTTP(S) 链接")
        source = local_path(raw.get("file"), manifest_path.parent)
        poster = local_path(raw.get("poster"), manifest_path.parent)
        cached_metadata = sidecar(source)
        if not url:
            url = http_url(cached_metadata.get("source_url") or cached_metadata.get("webpage_url") or cached_metadata.get("original_url"))
        if not source and not url:
            raise ValueError(f"第 {index} 条视频缺少 file 或 url")
        key, platform = source_identity(url)
        kind = as_text(raw.get("kind")) or "reference"
        if kind not in {"reference", "product"}:
            raise ValueError(f"第 {index} 条视频的 kind 应为 reference 或 product")
        provided_id = as_text(raw.get("id"))
        if provided_id and not ID.fullmatch(provided_id):
            raise ValueError(f"第 {index} 条视频的 id 只能用英文、数字、下划线和连字符")
        row = {field: raw[field] for field in FIELDS if isinstance(raw.get(field), (str, int, float)) and filled(raw[field])}
        row.update(id=provided_id or "v-" + digest(f"{kind}:{key or source}"), kind=kind, url=url,
                   platform=as_text(raw.get("platform")).lower() or platform, file=source, poster=poster)
        add_metadata(row, cached_metadata, remote=False)
        for field in ("cart", "cartEvidence"):
            row[field] = as_text(row.get(field))
        # Keep the first selection and fill gaps from alternate copies of the same clip.
        same_file = by_file.get((kind, source))
        if same_file and key and same_file["url"] and source_identity(same_file["url"])[0] != key:
            same_file = None  # Each published copy keeps its own source metrics.
        existing = by_source.get((kind, key)) or same_file
        if existing:
            if source and source.is_file() and (not existing["file"] or not existing["file"].is_file()):
                existing["file"] = source
            for field in ("file", "poster", "url", *FIELDS):
                if not filled(existing.get(field)) and filled(row.get(field)):
                    existing[field] = row[field]
            if existing["platform"] == "local" and row["url"]:
                existing["platform"] = row["platform"]
            row = existing
        else:
            rows.append(row)
        if key:
            by_source[kind, key] = row
        if source:
            by_file[kind, source] = row
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("不同视频使用了相同的 id")
    return product, rows


def upload_date(value):
    value = str(value or "")
    if re.fullmatch(r"\d{8}", value):
        return f"{value[:4]}-{value[4:6]}-{value[6:]}"
    return value


def sidecar(file):
    if not file:
        return {}
    for path in (file.with_suffix(".info.json"), file.with_name(file.name + ".meta.json"),
                 file.with_suffix(".meta.json"), file.with_suffix(".json")):
        if data := best_effort_metadata(path):
            return data
    return {}


def add_metadata(row, info, remote):
    stats = info.get("stats") if isinstance(info.get("stats"), dict) else {}

    def count(*values):
        return next((value for value in values if filled(value)), None)

    mapping = {
        "title": info.get("description") or info.get("title"),
        "author": info.get("uploader") or info.get("channel") or info.get("author"),
        "authorUrl": info.get("uploader_url") or info.get("channel_url") or info.get("authorUrl"),
        "plays": count(info.get("view_count"), info.get("plays"), stats.get("playCount")),
        "likes": count(info.get("like_count"), info.get("likes"), stats.get("diggCount")),
        "comments": count(info.get("comment_count"), info.get("comments"), stats.get("commentCount")),
        "shares": count(info.get("repost_count"), info.get("shares"), stats.get("shareCount")),
        "saves": count(info.get("save_count"), info.get("saves"), stats.get("collectCount")),
        "followers": count(info.get("channel_follower_count"), info.get("followers")),
        "duration": info.get("duration"), "published": upload_date(info.get("upload_date") or info.get("published")),
        "captured": info.get("captured") or info.get("downloaded_at"),
    }
    additions = {key: value for key, value in mapping.items()
                 if isinstance(value, (str, float, int)) and filled(value) and not filled(row.get(key))}
    if additions:
        row.update(additions)
        if not row.get("metadataSource"):
            row["metadataSource"] = (info.get("capture_source") or "yt-dlp 提取") if remote else "随视频提供的历史元数据"
    row["authorUrl"] = http_url(row.get("authorUrl"))


def import_legacy(args):
    source = args.data.resolve()
    match = re.fullmatch(r"\s*window\.MATERIALS\s*=\s*(\[.*\])\s*;?\s*", source.read_text(encoding="utf-8-sig"), re.S)
    if not match:
        raise ValueError("旧版 data.js 应为 window.MATERIALS = [JSON 数组]")
    wanted = set(args.id or [])
    rows = []
    for raw in json.loads(match[1]):
        raw = obj(raw, "旧素材")
        if wanted and raw.get("id") not in wanted:
            continue
        row = {field: raw[field] for field in ("id", "platform", "url", *FIELDS) if filled(raw.get(field))}
        for old, new in (("video", "file"), ("poster", "poster")):
            path = local_path(raw.get(old), source.parent)
            if path:
                row[new] = os.path.relpath(path, args.manifest.resolve().parent)
        row.setdefault("metadataSource", "旧素材池快照")
        row["kind"] = "reference"
        rows.append(row)
    missing = wanted - {row.get("id") for row in rows}
    if missing or not rows:
        raise ValueError(f"旧素材池未找到目标素材 {'、'.join(sorted(missing))}")
    if args.manifest.exists():
        raise ValueError(f"清单已存在 {args.manifest}")
    write_json(args.manifest, {"product": {"name": args.product, "market": args.market}, "videos": rows})
    print(f"导入 {len(rows)} 条素材 → {args.manifest}")


def archive_source(source, directory):
    if directory in source.parents:
        return source
    relative = f"{file_digest(source)}{source.suffix.lower()}"
    return directory / link_asset(source, directory, relative)


def prepare(args):
    product, rows = normalize_inputs(args.manifest.resolve())
    work = args.work.resolve()
    sources = args.source_dir.resolve() if args.source_dir else None
    tiktok = TikTokDownloads(args.fallback_dir or ROOT / "备用渠道")
    model = None if args.no_asr else find_local_model(args.whisper_model)
    items = []
    resolved = []
    for row in rows:
        material_id = row["id"]
        original = row.pop("file")
        poster = row.pop("poster")
        evidence = {"id": material_id}
        source = original if original and original.is_file() else None
        group = "对标视频" if row["kind"] == "reference" else "本品素材"
        archive = sources / group / material_id if sources else None
        if source and archive:
            source = archive_source(source, archive)
        if not source and row["url"]:
            cache = (archive or work / "downloads") / digest(row["url"])
            acquire = tiktok.acquire if is_tiktok(row["url"]) else download
            source, metadata, message = acquire(row["url"], cache, not args.no_download)
            add_metadata(row, metadata, remote=True)
            row["url"] = canonical_url(row["url"], metadata)
            evidence["accessNote"] = message
        if not source and not row["url"]:
            evidence["accessNote"] = "找不到本地视频文件"
        row["authorUrl"] = http_url(row.get("authorUrl"))
        row["title"] = as_text(row.get("title")) or (original.stem if original else row.get("url") or material_id)
        if source:
            try:
                directory, info = prepare_video(source, work)
                audio = transcribe(directory, info, model)
                evidence.update(info, directory=directory.relative_to(work).as_posix(), audio=audio)
                row["duration"] = info["duration"]
            except (ValueError, OSError) as exc:
                evidence["accessNote"] = "视频预览或关键帧处理失败，详见工作目录日志"
                write_text(work / "logs" / f"{material_id}.log", str(exc) + "\n")
        if not evidence.get("mediaKey") and poster and poster.is_file() and poster.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            if archive:
                poster = archive_source(poster, archive)
            evidence["sourcePoster"] = os.path.relpath(poster, work)
        if archive:
            record = dict(row)
            if source or original:
                record["file"] = os.path.relpath(source or original, work)
            if evidence.get("sourcePoster"):
                record["poster"] = evidence["sourcePoster"]
            resolved.append(record)
        write_json(work / "evidence" / f"{material_id}.json", evidence)
        items.append({**row, "evidence": evidence})
        print(f"{material_id}  {'关键帧已准备' if evidence.get('mediaKey') else evidence['accessNote']}  {row['title'][:78]}", flush=True)
    (work / "analysis").mkdir(parents=True, exist_ok=True)
    write_json(work / "state.json", {"product": product, "items": items})
    if sources:
        write_json(work / "resolved-manifest.json", {"product": product, "videos": resolved})
    print(f"素材 {len(items)} 条 → {work / 'state.json'}")


def timestamp(value, label):
    value = number(value)
    if value is None or value < 0:
        raise ValueError(f"{label} 需为非负秒数")
    return round(value, 3)


def text_list(value, label):
    if not isinstance(value, list) or any(not as_text(item) for item in value):
        raise ValueError(f"{label} 应为非空字符串组成的数组")
    return list(dict.fromkeys(item.strip() for item in value))


def read_analysis(path, evidence):
    if not path.is_file():
        return {"status": "pending"}
    raw = obj(read_json(path), "拆解")
    if not evidence.get("mediaKey") or raw.get("mediaKey") != evidence["mediaKey"]:
        return {"status": "stale"}
    coverage = raw.get("coverage")
    if coverage not in ("full", "partial"):
        raise ValueError("coverage 应为 full 或 partial")
    duration = evidence["duration"]
    limits = text_list(raw.get("limits", []), "limits")
    basis = text_list(raw.get("evidence"), "evidence")
    raw_summary = obj(raw.get("summary"), "summary")
    summary = {field: required_text(raw_summary.get(field), f"summary.{field}") for field in ("hook", "structure", "productProof", "adaptation")}
    raw_shots = raw.get("shots")
    if not basis or not isinstance(raw_shots, list) or not raw_shots or (coverage == "partial" and not limits):
        raise ValueError("拆解需要证据来源和镜头记录，局部拆解还需填写 limits")
    shots = []
    for index, entry in enumerate(raw_shots, 1):
        entry = obj(entry, f"镜头 {index}")
        start = timestamp(entry.get("start"), f"镜头 {index} start")
        end = timestamp(entry.get("end"), f"镜头 {index} end")
        if start <= TOLERANCE and not shots:
            start = 0.0
        if abs(end - duration) <= TOLERANCE and index == len(raw_shots):
            end = duration
        if shots and abs(start - shots[-1]["end"]) <= TOLERANCE:
            start = shots[-1]["end"]
        if start >= end or end > duration or (shots and start < shots[-1]["end"]):
            raise ValueError(f"镜头 {index} 的时段重叠或超出视频时长 {duration}s")
        if coverage == "full" and start != (shots[-1]["end"] if shots else 0):
            raise ValueError(f"全片拆解在镜头 {index} 前有时间缺口")
        tag = required_text(entry.get("primaryTag"), f"镜头 {index} primaryTag")
        role = "开头" if start == 0 else ("结尾" if end == duration else None)
        if tag not in ROLES or (role and role != tag) or (role is None and tag in {"开头", "结尾"}):
            raise ValueError(f"镜头 {index} 的结构大标签不符合时间位置或词库")
        at = timestamp(entry["frameTime"], f"镜头 {index} frameTime") if "frameTime" in entry else round(start + min(0.8, (end - start) / 2), 3)
        if not start <= at < end:
            raise ValueError(f"镜头 {index} 的关键帧时间不在镜头范围内")
        tags = text_list(entry.get("tags", []), f"镜头 {index} tags")
        shot = {field: as_text(entry.get(field)) for field in ("voiceover", "sound", "music", "text")}
        shot.update({field: required_text(entry.get(field), f"镜头 {index} {field}") for field in ("camera", "visual", "purpose")})
        shot.update(start=start, end=end, frameTime=at, primaryTag=tag, tags=[value for value in tags if value != tag])
        shots.append(shot)
    if coverage == "full" and shots[-1]["end"] != duration:
        raise ValueError(f"全片拆解需要覆盖到 {duration}s")
    transcript = obj(raw.get("transcript", {}), "transcript")
    return {"status": coverage, "evidence": basis, "limits": limits, "summary": summary, "shots": shots,
            "transcript": {field: as_text(transcript.get(field)) for field in ("voiceOriginal", "voiceChinese", "screenOriginal", "screenChinese")}}


def read_synthesis(path, items):
    if not path.is_file():
        return []
    result = []
    lookup = {item["id"]: item["analysis"].get("shots", []) for item in items}
    rows = obj(read_json(path), "产品级总结").get("patterns")
    if not isinstance(rows, list):
        raise ValueError("synthesis.patterns 应为数组")
    for row in rows:
        row = obj(row, "结构发现")
        refs = []
        if not isinstance(row.get("evidence"), list):
            raise ValueError("结构发现需要 evidence")
        for ref in row["evidence"]:
            ref = obj(ref, "结构发现的证据")
            material_id = required_text(ref.get("id"), "证据 id")
            label = required_text(ref.get("label"), "证据 label")
            at = timestamp(ref.get("at"), "证据时间")
            if not any(s["start"] <= at < s["end"] for s in lookup.get(material_id, [])):
                raise ValueError(f"结构发现中的 {material_id} {at}s 未被已拆解镜头覆盖")
            refs.append({"id": material_id, "at": at, "label": label})
        if not refs:
            raise ValueError("结构发现至少需要一个可定位的证据")
        result.append({**{f: required_text(row.get(f), f"结构发现 {f}") for f in ("name", "finding", "transfer")}, "evidence": refs})
    return result


def link_asset(source, output, relative):
    target = output / relative
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as staging:
            temporary = Path(staging) / target.name
            shutil.copyfile(source, temporary)
            temporary.replace(target)
    return relative


def export_item(item, work, output):
    evidence = item.pop("evidence")
    analysis = item["analysis"]
    media_key = evidence.get("mediaKey")
    if not media_key:
        poster = evidence.get("sourcePoster")
        if poster and (work / poster).is_file():
            source = work / poster
            item["poster"] = link_asset(source, output, f"media/{digest(str(source) + str(source.stat().st_mtime_ns))}/poster{source.suffix.lower()}")
        item["accessNote"] = evidence.get("accessNote", "当前没有可播放的本地预览")
        return item

    directory = work / evidence["directory"]
    video = directory / "preview.mp4"
    item["video"] = link_asset(video, output, f"media/{media_key}/preview.mp4")
    item["poster"] = link_asset(directory / "poster.jpg", output, f"media/{media_key}/poster.jpg")
    for shot in analysis.get("shots", []):
        at = shot["frameTime"]
        name = f"shot-{round(at * 1000):08d}.jpg"
        target = output / "media" / media_key / name
        if not target.is_file():
            with tempfile.TemporaryDirectory(dir=target.parent) as staging:
                temp = Path(staging) / name
                try:
                    frame(video, at, temp)
                except ValueError:
                    available = [f for f in evidence["frames"] if shot["start"] <= f["at"] < shot["end"]]
                    if not available:
                        continue
                    nearest = min(available, key=lambda f: abs(at - f["at"]))
                    shot["frameTime"] = nearest["at"]
                    shot["frame"] = link_asset(directory / nearest["file"], output, f"media/{media_key}/{nearest['file']}")
                    continue
                temp.replace(target)
        shot["frame"] = f"media/{media_key}/{name}"
    return item


def build(args):
    work = args.work.resolve()
    output = args.out.resolve()
    if output == work or work in output.parents or output in work.parents:
        raise ValueError("--work 和 --out 请使用互不包含的两个目录")
    state = obj(read_json(work / "state.json"), "准备状态")
    items = state["items"]
    for item in items:
        material_id = item["id"]
        try:
            item["analysis"] = read_analysis(work / "analysis" / f"{material_id}.json", item["evidence"])
        except ValueError as exc:
            raise ValueError(f"{material_id}  {exc}") from exc
    patterns = read_synthesis(work / "synthesis.json", items)
    if output.exists() and (not output.is_dir() or (any(output.iterdir()) and not (output / MARKER).is_file())):
        raise ValueError(f"请选择新的报告目录，避免覆盖现有项目 {output}")
    output.mkdir(parents=True, exist_ok=True)
    write_text(output / MARKER, "viral-video-pool\n")
    for item in items:
        export_item(item, work, output)
    for name in ("index.html", "pool.css", "pool.js"):
        write_text(output / name, (ASSETS / name).read_text(encoding="utf-8"))
    payload = {"product": state["product"], "patterns": patterns}
    write_text(output / "data.js", f"window.POOL = {json.dumps(payload, ensure_ascii=True, allow_nan=False)};\n"
               f"window.MATERIALS = {json.dumps(items, ensure_ascii=True, allow_nan=False)};\n")
    full = sum(item["analysis"]["status"] == "full" for item in items)
    partial = sum(item["analysis"]["status"] == "partial" for item in items)
    playable = sum(bool(item.get("video")) for item in items)
    print(f"{len(items)} 条素材 · 可播放 {playable} · 全片拆解 {full} · 局部拆解 {partial} · 待拆解 {len(items) - full - partial}")
    print(output / "index.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    initializer = commands.add_parser("init", help="在用户选定的父目录中创建项目")
    initializer.add_argument("--parent", type=Path, required=True)
    initializer.add_argument("--name", required=True)
    initializer.set_defaults(run=create_project)
    health = commands.add_parser("doctor", help="检查视频工具和项目资源")
    health.set_defaults(run=doctor)
    legacy = commands.add_parser("import-legacy", help="从旧版 window.MATERIALS 导入路径及元数据")
    legacy.add_argument("--data", type=Path, required=True)
    legacy.add_argument("--product", required=True)
    legacy.add_argument("--market", default="")
    legacy.add_argument("--id", action="append", help="仅导入指定素材，可重复")
    legacy.add_argument("--manifest", type=Path, required=True)
    legacy.set_defaults(run=import_legacy)
    preparation = commands.add_parser("prepare", help="下载或读取视频并生成可供分析的证据")
    preparation.add_argument("--manifest", type=Path, required=True)
    preparation.add_argument("--work", type=Path, required=True)
    preparation.add_argument("--source-dir", type=Path, help="保存下载和导入的原视频")
    preparation.add_argument("--fallback-dir", type=Path, help="备用渠道目录或站点 JSON")
    preparation.add_argument("--no-download", action="store_true")
    preparation.add_argument("--no-asr", action="store_true")
    preparation.add_argument("--whisper-model", type=Path, help="已存在的本地 MLX Whisper 模型目录")
    preparation.set_defaults(run=prepare)
    report = commands.add_parser("build", help="验证逐镜头数据并生成离线报告")
    report.add_argument("--work", type=Path, required=True)
    report.add_argument("--out", type=Path, required=True)
    report.set_defaults(run=build)
    args = parser.parse_args()
    try:
        args.run(args)
    except (ValueError, OSError, KeyError) as exc:
        print(f"错误  {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
