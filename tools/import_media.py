"""Import geotagged images, 360° videos, Gaussian splats and GLB models."""

import argparse
from datetime import date, datetime
import filecmp
from io import BytesIO
import json
import math
from mmap import ACCESS_READ, mmap
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile
from uuid import NAMESPACE_URL, uuid5
import warnings

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/custom.json"
COPY_TYPES = {".sog": "splat", ".ply": "splat", ".spz": "splat", ".glb": "model", ".mp4": "video"}
FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif"} | COPY_TYPES.keys()
MAX_FILE = 100 * 1024 * 1024
warnings.simplefilter("error", Image.DecompressionBombWarning)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_if_changed(path, content):
    if path.is_file():
        if isinstance(content, Path):
            if filecmp.cmp(content, path, shallow=False):
                return
        elif path.read_bytes() == content:
            return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile(dir=path.parent, delete=False)
    temp_path = Path(temp.name)
    try:
        with temp:
            if isinstance(content, Path):
                with content.open("rb") as src:
                    shutil.copyfileobj(src, temp, 1024 * 1024)
            else:
                temp.write(content)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)


def gps_location(exif):
    gps = exif.get_ifd(34853)
    if not all(k in gps for k in (1, 2, 3, 4)):
        raise ValueError("没有 GPS，请补充同名 JSON 的 location 字段")

    def degrees(dms, ref, letters):
        if isinstance(ref, bytes):
            ref = ref.decode("ascii").rstrip("\0")
        if ref not in tuple(letters):
            raise ValueError("GPS 方向无效")
        d, m, s = map(float, dms)
        if d < 0 or not (0 <= m < 60 and 0 <= s < 60):
            raise ValueError("GPS 度分秒无效")
        return (d + m / 60 + s / 3600) * (1 if ref == letters[0] else -1)

    return [degrees(gps[2], gps[1], "NS"), degrees(gps[4], gps[3], "EW")]


def capture_date(path, exif):
    details = exif.get_ifd(34665)
    for value in (details.get(36867), exif.get(36867), details.get(36868), exif.get(306)):
        try:
            return datetime.strptime(str(value)[:10], "%Y:%m:%d").date().isoformat()
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()


def number(value, low, high, key):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{key} 应为 {low} 到 {high} 之间的数值")
    return value


def label(value, key):
    if not isinstance(value, str) or not value.strip() or "<" in value or ">" in value:
        raise ValueError(f"{key} 应为非空纯文本")
    return value.strip()


def make_cover(image, entry):
    if entry["type"] == "photo":
        return ImageOps.fit(image, (480, 300), Image.Resampling.LANCZOS)
    # Keep the thumbnail near the opening view even at the longitude seam.
    w, h = image.size
    cw, ch = max(1, round(w / 4)), max(1, round(w / 4 * 300 / 480))
    x = round((.5 + entry["heading"] / 360) * w - cw / 2) % w
    y = max(0, min(h - ch, round((.5 - entry["pitch"] / 180) * h - ch / 2)))
    strip = image.crop((x, y, x + cw, y + ch))
    if x + cw > w:
        strip.paste(image.crop((0, y, x + cw - w, y + ch)), (w - x, 0))
    return strip.resize((480, 300), Image.Resampling.LANCZOS)


def webp(image, quality):
    output = BytesIO()
    image.info.clear()
    image.save(output, format="WEBP", quality=quality, method=4)
    return output.getvalue()


def metadata(path, meta, exif=None):
    if "location" not in meta and exif is None:
        raise ValueError(f"请在 {path.with_suffix('.json').name} 中提供 location 坐标")
    coords = meta["location"] if "location" in meta else gps_location(exif)
    if not isinstance(coords, list) or len(coords) != 2:
        raise ValueError("location 应为 [纬度, 经度]")
    latitude = number(coords[0], -90, 90, "纬度")
    longitude = number(coords[1], -180, 180, "经度")
    if "date" in meta:
        when = date.fromisoformat(meta["date"]).isoformat()
    elif exif is not None:
        when = capture_date(path, exif)
    else:
        when = datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()
    return {
        "title": label(meta.get("title", path.stem), "title"),
        "place": label(meta.get("place", "未命名地点"), "place"),
        "location": [round(latitude, 8), round(longitude, 8)], "date": when,
        "heading": number(meta.get("heading", 0), -360, 360, "heading"),
        "pitch": number(meta.get("pitch", 0), -90, 90, "pitch"),
    }


def camera_settings(meta):
    def vector(value, key):
        if not isinstance(value, list) or len(value) != 3 or any(
            type(x) not in (int, float) or not math.isfinite(x) for x in value
        ):
            raise ValueError(f"{key} 应为三个有限数值 [x, y, z]")
        return value

    options = {k: vector(meta[k], k) for k in ("target", "up") if k in meta}
    if "up" in options and not any(options["up"]):
        raise ValueError("up 不能为零向量")
    views = meta.get("views", [])
    if not isinstance(views, list):
        raise ValueError("views 应为数组")
    for index, view in enumerate(views, 1):
        if not isinstance(view, dict):
            raise ValueError("views 中每个机位需要 name 和 eye")
        item = {"name": label(view.get("name", f"机位 {index}"), "name"),
                "eye": vector(view.get("eye"), "eye")}
        if "target" in view:
            item["target"] = vector(view["target"], "target")
        options.setdefault("views", []).append(item)
    return options


def video_size(path):
    """Read the MP4 track dimensions, even when FFmpeg is not installed."""
    def boxes(data, start, end, tag):
        while start + 8 <= end:
            size = int.from_bytes(data[start:start + 4], "big") or end - start
            header = 8
            if size == 1:
                header = 16
                size = int.from_bytes(data[start + 8:start + 16], "big")
            if size < header or start + size > end:
                raise ValueError("MP4 容器损坏或文件不完整")
            if data[start + 4:start + 8] == tag:
                yield start + header, start + size
            start += size

    with path.open("rb") as src, mmap(src.fileno(), 0, access=ACCESS_READ) as data:
        for movie in boxes(data, 0, len(data), b"moov"):
            for track in boxes(data, *movie, b"trak"):
                if not any(data[p + 8:p + 12] == b"vide" for media in boxes(data, *track, b"mdia")
                           for p, _ in boxes(data, *media, b"hdlr")):
                    continue
                for p, end in boxes(data, *track, b"tkhd"):
                    if end - p < 84:
                        break
                    # Track width/height are 16.16 fixed-point values following the matrix.
                    width = int.from_bytes(data[end - 8:end - 6], "big")
                    height = int.from_bytes(data[end - 4:end - 2], "big")
                    if int.from_bytes(data[end - 40:end - 36], "big", signed=True) in (65536, -65536):
                        width, height = height, width
                    if not height or abs(width / height - 2) > .02:
                        raise ValueError(f"全景视频应为 2:1，当前为 {width} × {height}")
                    return width, height
    raise ValueError("未找到可识别的 MP4 视频轨")


def first_frame(path):
    executable = shutil.which(os.environ.get("FFMPEG") or "ffmpeg")
    if not executable:
        raise ValueError("未找到 FFmpeg，请设置 FFMPEG 环境变量或补充同名 .cover.jpg")
    try:
        result = subprocess.run([
            executable, "-nostdin", "-v", "error", "-protocol_whitelist", "file,pipe",
            "-i", str(path), "-map", "0:v:0", "-frames:v", "1",
            "-vf", r"scale=min(1920\,iw):-2", "-c:v", "mjpeg", "-q:v", "2", "-f", "image2pipe", "pipe:1"
        ], check=True, capture_output=True, timeout=45)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("FFmpeg 读取首帧失败，请检查视频或提供同名 .cover.jpg") from exc
    if not result.stdout:
        raise ValueError("未读到首帧，请检查视频或提供同名 .cover.jpg")
    return BytesIO(result.stdout)


def copy_scene(path, meta, entry, dry_run):
    size = path.stat().st_size
    if not size or size > MAX_FILE:
        raise ValueError("文件为空或超出 GitHub 普通仓库单文件 100 MiB 上限，请压缩后重试")
    kind = COPY_TYPES[path.suffix.lower()]
    if meta.get("type", kind) != kind:
        raise ValueError(f"{path.suffix} 应使用 type 为 {kind}")
    entry.update(metadata(path, meta), type=kind, bytes=size)
    poster = path.with_suffix(".cover.jpg")
    if kind == "video":
        entry["width"], entry["height"] = video_size(path)
        if not poster.exists():
            poster = first_frame(path)
    else:
        if not poster.exists():
            raise ValueError(f"请在素材旁放入三维场景封面 {poster.name}")
        for key in ("views", "target", "up"):
            entry.pop(key, None)
        entry.update(camera_settings(meta))
    with Image.open(poster) as image:
        ImageOps.exif_transpose(image, in_place=True)
        rgb = image.convert("RGB")
        if kind == "video" and isinstance(poster, BytesIO):
            thumb = make_cover(rgb, entry)
        else:
            thumb = ImageOps.fit(rgb, (480, 300), Image.Resampling.LANCZOS)
        if not dry_run:
            cover = webp(thumb, 82)
            save_if_changed(ROOT / entry["src"], path)
            save_if_changed(ROOT / entry["cover"], cover)
    return entry


def convert(path, relative, previous, dry_run):
    sidecar = path.with_suffix(".json")
    meta = read_json(sidecar) if sidecar.exists() else {}
    if not isinstance(meta, dict):
        raise ValueError("同名 JSON 应为对象")
    uid = "local-" + uuid5(NAMESPACE_URL, "worldwalk/" + relative.as_posix()).hex[:20]
    base = f"media/custom/{uid}"
    suffix = path.suffix.lower()
    paths = {"src": base + (suffix if suffix in COPY_TYPES else ".webp"), "cover": base + "-thumb.webp"}
    prior = previous.get(uid, {})
    for role, dest in paths.items():
        if prior.get(role) != dest and (prior or (ROOT / dest).exists()):
            raise ValueError(f"目标冲突，拒绝覆盖 {dest}")

    entry = {**prior, "id": uid, **paths}
    if suffix in COPY_TYPES:
        return copy_scene(path, meta, entry, dry_run)

    with Image.open(path) as image:
        exif = image.getexif()
        entry.update(metadata(path, meta, exif))
        if exif.get(274, 1) in range(2, 9):
            ImageOps.exif_transpose(image, in_place=True)
        ratio_ok = abs(image.width / image.height - 2) <= .02
        folder = relative.parts[0].lower() if len(relative.parts) > 1 else ""
        default = folder if folder in ("photo", "pano") else ("pano" if ratio_ok else "photo")
        kind = meta.get("type", default)
        if kind not in ("photo", "pano"):
            raise ValueError("type 仅支持 photo 或 pano")
        if kind == "pano" and not ratio_ok:
            raise ValueError("全景需要宽高比约 2:1 的等距柱状投影图")
        entry["type"] = kind
        limit = 4096 if kind == "pano" else 2560
        image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
        entry.update(width=image.width, height=image.height)
        if not dry_run:
            rgb = image.convert("RGB")
            cover = webp(make_cover(rgb, entry), 82)
            view = webp(rgb, 88)
            save_if_changed(ROOT / paths["src"], view)
            save_if_changed(ROOT / paths["cover"], cover)
        return entry


def main():
    parser = argparse.ArgumentParser(description="将已定位的照片、全景、全景视频和三维资产导入 WorldWalk")
    parser.add_argument("--inbox", type=Path, default=ROOT / "inbox", help="素材根目录")
    parser.add_argument("--dry-run", action="store_true", help="只检查，不写文件")
    args = parser.parse_args()
    inbox = args.inbox.resolve()
    if not inbox.is_dir():
        parser.error(f"请先创建目录并放入素材 {inbox}")
    if ROOT.is_relative_to(inbox) or inbox.is_relative_to(ROOT / "media"):
        parser.error("素材根目录不能包含站点或位于输出目录 media 内")
    try:
        entries = read_json(MANIFEST) if MANIFEST.exists() else []
        if not isinstance(entries, list) or any(
            not isinstance(e, dict) or not isinstance(e.get("id"), str) for e in entries
        ):
            raise ValueError("应为带 id 的对象数组")
        previous = {entry["id"]: entry for entry in entries}
        if len(previous) != len(entries):
            raise ValueError("存在重复 id")
    except (OSError, ValueError) as exc:
        parser.error(f"保留原清单，无法读取 {MANIFEST}，{exc}")

    imported = skipped = 0
    for path in sorted(inbox.rglob("*")):
        if path.name.lower().endswith(".cover.jpg") or path.suffix.lower() not in FORMATS or not path.is_file():
            continue
        relative = path.relative_to(inbox)
        try:
            entry = convert(path, relative, previous, args.dry_run)
        except Exception as exc:
            print(f"跳过 {relative}，{exc}", file=sys.stderr)
            skipped += 1
            continue
        previous[entry["id"]] = entry
        imported += 1
        print(f"{entry['type']:5}  {relative} → {entry['id']}")
    if imported and not args.dry_run:
        text = json.dumps(list(previous.values()), ensure_ascii=False, indent=2, allow_nan=False)
        save_if_changed(MANIFEST, (text + "\n").encode("utf-8"))
    print(f"{'预检' if args.dry_run else '导入'}完成，可用 {imported}，跳过 {skipped}")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
