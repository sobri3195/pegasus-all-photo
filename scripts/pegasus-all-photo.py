#!/usr/bin/env python3
"""
pegasus-all-photo - Analisis metadata foto (EXIF, GPS, File Info, XMP dasar)

Contoh:
  python scripts/pegasus-all-photo.py /path/ke/foto.jpg
  python scripts/pegasus-all-photo.py /path/ke/foto.jpg --json
"""
import argparse
import json
import os
import sys

# Pastikan modul lokal bisa diimport saat dieksekusi langsung
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from pegasus_all_photo.exif_utils import read_exif_full, extract_gps_info
from pegasus_all_photo.file_utils import read_file_info
from pegasus_all_photo.report_builder import build_text_report, build_json_report


def main():
    parser = argparse.ArgumentParser(
        prog="pegasus-all-photo",
        description="Analisis metadata lengkap dari satu foto (EXIF, GPS, File Info, XMP dasar).",
    )
    parser.add_argument("photo", help="Path ke file foto (jpg/jpeg/png/tiff/heic, dsb.)")
    parser.add_argument("--json", action="store_true", help="Output dalam format JSON")
    parser.add_argument("--dump-xmp", action="store_true", help="Sertakan payload XMP mentah jika ada")
    parser.add_argument("--verbose", action="store_true", help="Tampilkan detail tambahan untuk debugging")
    args = parser.parse_args()

    photo_path = args.photo

    if not os.path.isfile(photo_path):
        print(f"[pegasus-all-photo] File tidak ditemukan: {photo_path}", file=sys.stderr)
        sys.exit(1)

    try:
        file_info = read_file_info(photo_path)
    except Exception as e:
        print(f"[pegasus-all-photo] Gagal membaca info file: {e}", file=sys.stderr)
        sys.exit(2)

    try:
        exif_data, xmp_data_raw, xmp_parsed = read_exif_full(photo_path)
        gps_info = extract_gps_info(exif_data)
    except Exception as e:
        print(f"[pegasus-all-photo] Gagal membaca EXIF/XMP: {e}", file=sys.stderr)
        exif_data, xmp_data_raw, xmp_parsed, gps_info = {}, None, {}, {}

    report_payload = {
        "file": file_info,
        "exif": exif_data or {},
        "gps": gps_info or {},
        "xmp": ({"raw": xmp_data_raw} if args.dump_xmp else {}) | (xmp_parsed or {}),
        "warnings": [],
        "tool": {
            "name": "pegasus-all-photo",
            "version": "1.0.0",
        },
    }

    if args.verbose:
        print("[v0] Debug: paths loaded and metadata collected", file=sys.stderr)

    if args.json:
        print(build_json_report(report_payload))
    else:
        print(build_text_report(report_payload))


if __name__ == "__main__":
    main()
