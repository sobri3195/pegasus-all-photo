from __future__ import annotations

import json
from typing import Any, Dict, List


def _kv_line(k: str, v: Any) -> str:
    v_str = json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)
    return f"{k:>20}: {v_str}"


def build_text_report(payload: Dict[str, Any]) -> str:
    lines: List[str] = []
    tool = payload.get("tool", {})
    lines.append(f"# {tool.get('name', 'pegasus-all-photo')} v{tool.get('version', '1.0.0')}")
    lines.append("")

    f = payload.get("file") or {}
    lines.append("== File ==")
    for k in ["name", "path", "mime", "size_human", "sha256", "created_iso", "modified_iso"]:
        if f.get(k) is not None:
            lines.append(_kv_line(k, f.get(k)))
    lines.append("")

    exif = payload.get("exif") or {}
    if exif:
        lines.append("== EXIF ==")
        # Rangkuman penting terlebih dahulu
        for k in [
            "Camera", "Lens", "Image.Format", "Image.Width", "Image.Height",
            "ExposureTime.sec", "FNumber", "ISO", "FocalLength.mm",
            "Date.Original", "Date.Digitized", "Date.Modified",
        ]:
            if exif.get(k) is not None:
                lines.append(_kv_line(k, exif.get(k)))
        # Tampilkan beberapa tag lain yang mungkin berguna
        # Hindari kebanjiran baris: tampilkan subset populer jika ada
        popular = [
            "Make", "Model", "LensModel", "Software", "Artist",
            "Copyright",
        ]
        for k in popular:
            if exif.get(k) is not None:
                lines.append(_kv_line(k, exif.get(k)))
        lines.append("")

    gps = payload.get("gps") or {}
    if gps:
        lines.append("== GPS ==")
        for k in ["latitude", "longitude", "altitude"]:
            if gps.get(k) is not None:
                lines.append(_kv_line(k, gps.get(k)))
        # Jika perlu raw
        if gps.get("raw"):
            lines.append(_kv_line("raw", gps.get("raw")))
        lines.append("")

    xmp = payload.get("xmp") or {}
    if xmp:
        lines.append("== XMP ==")
        for k, v in xmp.items():
            lines.append(_kv_line(k, v))
        lines.append("")

    warns = payload.get("warnings") or []
    if warns:
        lines.append("== Warnings ==")
        for w in warns:
            lines.append(f"- {w}")
        lines.append("")

    return "\n".join(lines)


def build_json_report(payload: Dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)
