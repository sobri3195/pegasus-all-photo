from __future__ import annotations

import datetime as _dt
import io
import os
import re
from typing import Any, Dict, Optional, Tuple, List

try:
    from PIL import Image, ExifTags
except Exception as _e:  # pragma: no cover
    Image = None
    ExifTags = None


def _safe_import_check():
    if Image is None or ExifTags is None:
        raise RuntimeError(
            "Pillow (PIL) tidak tersedia. Lingkungan v0 biasanya meng-infer dependensi. "
            "Pastikan modul 'Pillow' dapat digunakan."
        )


def _decode_bytes(val: Any) -> Any:
    if isinstance(val, bytes):
        try:
            return val.decode("utf-8", "ignore")
        except Exception:
            return val.decode("latin-1", "ignore")
    return val


def _to_float(rational: Any) -> Optional[float]:
    # Rational pada EXIF bisa berupa tuple (num, den) atau kelas Fraction-like
    try:
        if isinstance(rational, tuple) and len(rational) == 2:
            num, den = rational
            return float(num) / float(den) if den not in (0, 0.0, None) else None
        return float(rational)
    except Exception:
        return None


def _dms_to_decimal(dms: Tuple[Any, Any, Any], ref: str) -> Optional[float]:
    try:
        deg = _to_float(dms[0]) or 0.0
        minutes = _to_float(dms[1]) or 0.0
        seconds = _to_float(dms[2]) or 0.0
        dec = deg + (minutes / 60.0) + (seconds / 3600.0)
        if ref in ("S", "W"):
            dec = -dec
        return dec
    except Exception:
        return None


def _parse_exif_datetime(s: Any) -> Optional[str]:
    # EXIF datetime biasanya "YYYY:MM:DD HH:MM:SS"
    s = _decode_bytes(s)
    if not isinstance(s, str) or not s.strip():
        return None
    try:
        # format umum
        dt = _dt.datetime.strptime(s.strip(), "%Y:%m:%d %H:%M:%S")
        return dt.replace(tzinfo=None).isoformat()
    except Exception:
        # fallback: coba parse bebas
        try:
            # Tangkap angka dasar
            parts = re.findall(r"\d+", s)
            if len(parts) >= 6:
                year, month, day, hh, mm, ss = map(int, parts[:6])
                dt = _dt.datetime(year, month, day, hh, mm, ss)
                return dt.isoformat()
        except Exception:
            pass
    return None


def _tagmap() -> Dict[int, str]:
    # Peta tag id -> nama
    return getattr(ExifTags, "TAGS", {})


def _gpstagmap() -> Dict[int, str]:
    return getattr(ExifTags, "GPSTAGS", {})


def _extract_xmp_bytes(image_path: str) -> Optional[bytes]:
    # Ekstraksi XMP dari file biner dengan mencari <x:xmpmeta> ... </x:xmpmeta>
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        start = data.find(b"<x:xmpmeta")
        if start == -1:
            return None
        end = data.find(b"</x:xmpmeta>", start)
        if end == -1:
            return None
        end += len(b"</x:xmpmeta>")
        return data[start:end]
    except Exception:
        return None


def _parse_xmp_basic(xmp_bytes: Optional[bytes]) -> Dict[str, Any]:
    if not xmp_bytes:
        return {}
    try:
        text = xmp_bytes.decode("utf-8", "ignore")
    except Exception:
        return {}

    # Beberapa properti umum
    out: Dict[str, Any] = {}
    # xmp:CreateDate
    m = re.search(r'xmp:CreateDate="([^"]+)"', text)
    if m:
        out["xmp.CreateDate"] = m.group(1)
    # photoshop:DateCreated
    m = re.search(r'photoshop:DateCreated="([^"]+)"', text)
    if m:
        out["photoshop.DateCreated"] = m.group(1)
    # dc:description (ambil teks di antara tag)
    m = re.search(r"<dc:description[^>]*><rdf:Alt>.*?<rdf:li[^>]*>(.*?)</rdf:li>", text, flags=re.S)
    if m:
        out["dc.description"] = _strip_tags(m.group(1))
    # dc:subject (list keyword)
    subjects = re.findall(r"<dc:subject>.*?<rdf:Bag>(.*?)</rdf:Bag>", text, flags=re.S)
    if subjects:
        items: List[str] = []
        for bag in subjects:
            items += re.findall(r"<rdf:li>(.*?)</rdf:li>", bag, flags=re.S)
        out["dc.subject"] = [ _strip_tags(i).strip() for i in items if i.strip() ]
    return out


def _strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s)


def read_exif_full(image_path: str) -> Tuple[Dict[str, Any], Optional[bytes], Dict[str, Any]]:
    """
    Membaca EXIF lengkap sebagai dict nama->nilai, ekstraksi beberapa date/time umum,
    serta XMP (raw bytes + parse dasar).
    """
    _safe_import_check()

    exif_out: Dict[str, Any] = {}
    try:
        with Image.open(image_path) as im:
            # Beberapa info dasar dari image object
            exif_raw = getattr(im, "_getexif", lambda: None)() or {}
            tag_map = _tagmap()
            for tid, val in exif_raw.items():
                name = tag_map.get(tid, str(tid))
                # Decode bytes agar tidak berantakan
                if isinstance(val, bytes):
                    val = _decode_bytes(val)
                exif_out[name] = val

            # Dimensi
            exif_out["Image.Width"] = im.width
            exif_out["Image.Height"] = im.height
            exif_out["Image.Format"] = im.format

    except Exception as e:
        # Jika bukan file yang bisa dibuka PIL
        raise e

    # Normalisasi beberapa field umum untuk konsistensi
    # Kamera/Lensa
    make = exif_out.get("Make")
    model = exif_out.get("Model")
    lens = exif_out.get("LensModel") or exif_out.get("LensMake")
    if make or model:
        exif_out["Camera"] = " ".join([str(make or ""), str(model or "")]).strip()
    if lens:
        exif_out["Lens"] = str(lens)

    # Exposure / Aperture / ISO / Focal Length
    exif_out["ExposureTime.sec"] = _to_float(exif_out.get("ExposureTime"))
    exif_out["FNumber"] = _to_float(exif_out.get("FNumber"))
    exif_out["ISO"] = exif_out.get("ISOSpeedRatings") or exif_out.get("PhotographicSensitivity")
    fl = exif_out.get("FocalLength")
    exif_out["FocalLength.mm"] = _to_float(fl) * 1.0 if _to_float(fl) is not None else None

    # Tanggal
    for src, dst in [
        ("DateTimeOriginal", "Date.Original"),
        ("DateTimeDigitized", "Date.Digitized"),
        ("DateTime", "Date.Modified"),
    ]:
        iso = _parse_exif_datetime(exif_out.get(src))
        if iso:
            exif_out[dst] = iso

    # XMP
    xmp_bytes = _extract_xmp_bytes(image_path)
    xmp_parsed = _parse_xmp_basic(xmp_bytes)

    return exif_out, xmp_bytes, xmp_parsed


def extract_gps_info(exif: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ekstrak GPSInfo dari exif ke lat/lon/alt dalam bentuk decimal degrees.
    """
    gps_raw = exif.get("GPSInfo")
    if not gps_raw:
        return {}

    # Mapkan key numerik ke nama
    gpstags = _gpstagmap()
    gps_named: Dict[str, Any] = {}
    try:
        for k, v in gps_raw.items():
            name = gpstags.get(k, str(k))
            gps_named[name] = v
    except Exception:
        # Kadang sudah named
        if isinstance(gps_raw, dict):
            gps_named = dict(gps_raw)

    lat = None
    lon = None
    alt = None
    # Latitude
    if "GPSLatitude" in gps_named and "GPSLatitudeRef" in gps_named:
        lat = _dms_to_decimal(gps_named["GPSLatitude"], _decode_bytes(gps_named["GPSLatitudeRef"]))
    # Longitude
    if "GPSLongitude" in gps_named and "GPSLongitudeRef" in gps_named:
        lon = _dms_to_decimal(gps_named["GPSLongitude"], _decode_bytes(gps_named["GPSLongitudeRef"]))
    # Altitude
    if "GPSAltitude" in gps_named:
        alt = _to_float(gps_named["GPSAltitude"])

    out = {
        "raw": gps_named,
        "latitude": lat,
        "longitude": lon,
        "altitude": alt,
    }
    return out
