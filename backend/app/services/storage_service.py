import re
import shutil
import subprocess
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config import settings
from app.utils.exif_parser import parse_exif

UPLOAD_ROOT = Path(__file__).resolve().parents[2] / "uploads"

IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "heic"}
VIDEO_EXTENSIONS = {"mp4", "mov", "webm"}
AUDIO_EXTENSIONS = {"mp3", "m4a", "aac", "ogg", "wav"}


def _safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._")
    return cleaned or "upload.bin"


def detect_file_type(filename: str, content_type: str | None) -> str:
    suffix = Path(filename).suffix.lower().lstrip(".")
    if suffix in IMAGE_EXTENSIONS or (content_type or "").startswith("image/"):
        return "photo"
    if suffix in VIDEO_EXTENSIONS or (content_type or "").startswith("video/"):
        return "video"
    if suffix in AUDIO_EXTENSIONS or (content_type or "").startswith("audio/"):
        return "audio"
    raise ValueError("UNSUPPORTED_FORMAT")


def max_size_for(file_type: str) -> int:
    if file_type == "photo":
        return 20 * 1024 * 1024
    if file_type == "audio":
        return 100 * 1024 * 1024
    return 500 * 1024 * 1024


def save_upload(file: UploadFile, family_id: int) -> dict:
    file_type = detect_file_type(file.filename or "", file.content_type)
    family_dir = UPLOAD_ROOT / f"family_{family_id}"
    family_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}_{_safe_filename(file.filename or 'upload.bin')}"
    path = family_dir / stored_name

    size = 0
    with path.open("wb") as output:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > max_size_for(file_type):
                output.close()
                path.unlink(missing_ok=True)
                raise ValueError("FILE_TOO_LARGE")
            output.write(chunk)

    return finalize_stored_file(path, file_type, family_id, size)


def save_existing_upload(path: Path, filename: str, content_type: str | None, family_id: int) -> dict:
    file_type = detect_file_type(filename, content_type)
    size = path.stat().st_size
    if size > max_size_for(file_type):
        path.unlink(missing_ok=True)
        raise ValueError("FILE_TOO_LARGE")
    return finalize_stored_file(path, file_type, family_id, size)


def finalize_stored_file(path: Path, file_type: str, family_id: int, size: int) -> dict:
    thumbnail_url = None
    metadata = {"taken_at": None, "gps_lat": None, "gps_lon": None}
    if file_type == "photo":
        metadata = parse_exif(path)
        _normalize_image_orientation(path)
        thumbnail_url = _make_image_thumbnail(path, family_id)
    elif file_type == "video":
        thumbnail_url = _make_video_thumbnail(path, family_id)

    relative = f"/uploads/family_{family_id}/{path.name}"
    public_url = _public_url(relative)
    if settings.STORAGE_BACKEND == "s3":
        public_url = _upload_to_s3(path, f"family_{family_id}/{path.name}") or public_url
        if thumbnail_url:
            thumb_path = _path_from_local_url(thumbnail_url)
            if thumb_path is not None:
                thumbnail_url = _upload_to_s3(thumb_path, f"family_{family_id}/{thumb_path.name}") or thumbnail_url
    return {
        "file_type": file_type,
        "url": public_url,
        "thumbnail_url": thumbnail_url,
        "size_bytes": size,
        "taken_at": metadata["taken_at"],
        "gps_lat": metadata["gps_lat"],
        "gps_lon": metadata["gps_lon"],
    }


def _public_url(relative_path: str) -> str:
    return f"{settings.PUBLIC_BASE_URL.rstrip('/')}{relative_path}"


def _make_image_thumbnail(path: Path, family_id: int) -> str | None:
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return None

    thumb_path = path.with_name(f"{path.stem}_thumb.jpg")
    try:
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image)
            image.thumbnail((400, 400))
            image.convert("RGB").save(thumb_path, "JPEG", quality=85)
    except Exception:
        shutil.copyfile(path, thumb_path)
    return _public_url(f"/uploads/family_{family_id}/{thumb_path.name}")


def _normalize_image_orientation(path: Path) -> None:
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return

    try:
        with Image.open(path) as image:
            transposed = ImageOps.exif_transpose(image)
            if transposed is image:
                return
            suffix = path.suffix.lower()
            if suffix in {".jpg", ".jpeg"}:
                transposed.convert("RGB").save(path, "JPEG", quality=92)
            elif suffix == ".png":
                transposed.save(path, "PNG")
            elif suffix == ".webp":
                transposed.save(path, "WEBP", quality=92)
    except Exception:
        return


def _make_video_thumbnail(path: Path, family_id: int) -> str | None:
    thumb_path = path.with_name(f"{path.stem}_thumb.jpg")
    try:
        subprocess.run(
            [
                settings.FFMPEG_PATH,
                "-y",
                "-ss",
                "00:00:01",
                "-i",
                str(path),
                "-frames:v",
                "1",
                "-vf",
                "scale=400:-1",
                str(thumb_path),
            ],
            check=True,
            capture_output=True,
            timeout=15,
        )
    except (subprocess.SubprocessError, FileNotFoundError):
        return None
    return _public_url(f"/uploads/family_{family_id}/{thumb_path.name}")


def _path_from_local_url(url: str) -> Path | None:
    marker = "/uploads/"
    if marker not in url:
        return None
    relative = url.split(marker, 1)[1]
    return UPLOAD_ROOT / relative


def path_from_public_upload_url(url: str | None) -> Path | None:
    if not url:
        return None
    path = _path_from_local_url(url)
    if path is not None:
        return path
    if url.startswith("/uploads/"):
        return UPLOAD_ROOT / url.replace("/uploads/", "", 1)
    return None


def delete_local_upload_file(url: str | None) -> None:
    path = path_from_public_upload_url(url)
    if path is None:
        return
    try:
        path.resolve().relative_to(UPLOAD_ROOT.resolve())
    except ValueError:
        return
    path.unlink(missing_ok=True)


def _upload_to_s3(path: Path, object_key: str) -> str | None:
    if not settings.S3_BUCKET_NAME:
        return None
    try:
        import boto3
    except ImportError:
        return None

    client_kwargs = {
        "service_name": "s3",
        "region_name": settings.S3_REGION,
    }
    if settings.S3_ENDPOINT_URL:
        client_kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        client_kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
        client_kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY

    client = boto3.client(**client_kwargs)
    client.upload_file(str(path), settings.S3_BUCKET_NAME, object_key)
    if settings.S3_PUBLIC_BASE_URL:
        return f"{settings.S3_PUBLIC_BASE_URL.rstrip('/')}/{object_key}"
    if settings.S3_ENDPOINT_URL:
        return f"{settings.S3_ENDPOINT_URL.rstrip('/')}/{settings.S3_BUCKET_NAME}/{object_key}"
    return f"https://{settings.S3_BUCKET_NAME}.s3.amazonaws.com/{object_key}"
