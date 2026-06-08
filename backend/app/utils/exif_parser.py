from datetime import datetime
from pathlib import Path
from typing import Any


def parse_exif(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"taken_at": None, "gps_lat": None, "gps_lon": None}
    try:
        from PIL import Image, ExifTags
    except ImportError:
        return result

    try:
        with Image.open(path) as image:
            exif = image.getexif()
            if not exif:
                return result
            tag_names = {value: key for key, value in ExifTags.TAGS.items()}
            gps_names = {value: key for key, value in ExifTags.GPSTAGS.items()}

            taken_raw = exif.get(tag_names.get("DateTimeOriginal")) or exif.get(tag_names.get("DateTime"))
            if taken_raw:
                result["taken_at"] = _parse_exif_datetime(str(taken_raw))

            gps_info = exif.get_ifd(tag_names["GPSInfo"]) if tag_names.get("GPSInfo") else {}
            latitude = _gps_to_decimal(gps_info.get(gps_names.get("GPSLatitude")), gps_info.get(gps_names.get("GPSLatitudeRef")))
            longitude = _gps_to_decimal(
                gps_info.get(gps_names.get("GPSLongitude")),
                gps_info.get(gps_names.get("GPSLongitudeRef")),
            )
            result["gps_lat"] = latitude
            result["gps_lon"] = longitude
    except Exception:
        return {"taken_at": None, "gps_lat": None, "gps_lon": None}
    return result


def _parse_exif_datetime(value: str) -> datetime | None:
    for fmt in ("%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def _gps_to_decimal(value: Any, ref: Any) -> float | None:
    if not value or len(value) != 3:
        return None
    try:
        degrees = _rational_to_float(value[0])
        minutes = _rational_to_float(value[1])
        seconds = _rational_to_float(value[2])
        decimal = degrees + minutes / 60 + seconds / 3600
        if str(ref).upper() in {"S", "W"}:
            decimal *= -1
        return decimal
    except (TypeError, ZeroDivisionError):
        return None


def _rational_to_float(value: Any) -> float:
    if hasattr(value, "numerator") and hasattr(value, "denominator"):
        return float(value.numerator) / float(value.denominator)
    if isinstance(value, tuple) and len(value) == 2:
        return float(value[0]) / float(value[1])
    return float(value)
