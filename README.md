# pegasus-all-photo

Alat Python untuk menganalisis metadata lengkap dari satu foto: EXIF (kamera, lensa, exposure, aperture, ISO, focal length), waktu pengambilan, GPS (latitude/longitude/altitude), info file (ukuran, hash, MIME, waktu dibuat/diubah), serta ekstraksi XMP dasar.

- CLI: `scripts/pegasus-all-photo.py`
- Bahasa: Python 3.10+
- Ketergantungan utama: Pillow (PIL) — di v0 dependency di-infer otomatis; untuk lokal gunakan `pip install pillow`.

## Fitur
- EXIF lengkap: kamera, lensa, exposure time, aperture (FNumber), ISO, focal length, dimensi, format, dan tanggal-tanggal umum.
- GPS: konversi DMS ke decimal degrees (latitude, longitude) serta altitude.
- XMP: ekstraksi payload XMP mentah dan parsing ringan properti umum (CreateDate, DateCreated, dc:description, dc:subject).
- Info file: ukuran (bytes dan human-readable), hash SHA-256, MIME type, waktu dibuat/diubah (ISO).
- Output fleksibel: teks ringkas atau JSON melalui flag `--json`.
- Opsi `--dump-xmp` untuk menyertakan payload XMP mentah.

## Format yang Didukung
Umumnya format gambar yang didukung Pillow: JPG/JPEG, PNG, TIFF, HEIC/HEIF (dukungan spesifik bergantung pada build Pillow), dsb. EXIF lengkap paling lazim pada JPEG/TIFF.

## Cara Pakai
- Di v0: jalankan skrip `scripts/pegasus-all-photo.py` dari UI eksekusi script, dan berikan path file foto sebagai argumen.
- Secara lokal:
  1. Pastikan Python 3.10+ terpasang.
  2. `pip install pillow`
  3. Jalankan:
     \`\`\`
     python scripts/pegasus-all-photo.py /path/ke/foto.jpg
     \`\`\`
     Dengan output JSON:
     \`\`\`
     python scripts/pegasus-all-photo.py /path/ke/foto.jpg --json
     \`\`\`
     Sertakan XMP mentah:
     \`\`\`
     python scripts/pegasus-all-photo.py /path/ke/foto.jpg --dump-xmp
     \`\`\`

## Opsi CLI
- `--json`        Output dalam format JSON.
- `--dump-xmp`    Sertakan payload XMP mentah jika tersedia.
- `--verbose`     Tampilkan pesan debug ringkas di stderr.

## Contoh Output (Text)
\`\`\`
# pegasus-all-photo v1.0.0

== File ==
               name: sample.jpg
               path: /abs/path/sample.jpg
               mime: image/jpeg
         size_human: 2.34 MB
             sha256: 2d43...e1a
        created_iso: 2025-10-07T02:42:11+00:00
       modified_iso: 2025-10-07T02:44:09+00:00

== EXIF ==
              Camera: Canon EOS 80D
                Lens: EF-S 18-135mm f/3.5-5.6 IS
         Image.Format: JPEG
         Image.Width: 6000
        Image.Height: 4000
      ExposureTime.sec: 0.005
              FNumber: 5.6
                 ISO: 400
        FocalLength.mm: 50.0
        Date.Original: 2023-06-11T14:22:33
        Date.Digitized: 2023-06-11T14:22:33
         Date.Modified: 2023-06-11T14:22:40

== GPS ==
            latitude: -6.2001
           longitude: 106.8167
            altitude: 12.0
                 raw: {"GPSLatitude": [...], "GPSLatitudeRef": "S", ...}
\`\`\`

## Contoh Output (JSON, disingkat)
\`\`\`json
{
  "file": { "name": "sample.jpg", "mime": "image/jpeg", "size_human": "2.34 MB", "...": "..." },
  "exif": { "Camera": "Canon EOS 80D", "Date.Original": "2023-06-11T14:22:33", "...": "..." },
  "gps":  { "latitude": -6.2001, "longitude": 106.8167, "altitude": 12.0, "raw": { "...": "..." } },
  "xmp":  { "xmp.CreateDate": "2023-06-11T14:22:33Z", "dc.description": "..." },
  "tool": { "name": "pegasus-all-photo", "version": "1.0.0" }
}
\`\`\`

## Struktur Kode
- `scripts/pegasus-all-photo.py` — Entrypoint CLI.
- `scripts/pegasus_all_photo/__init__.py` — Inisialisasi paket.
- `scripts/pegasus_all_photo/exif_utils.py` — Baca EXIF, GPS, ekstrak & parse XMP dasar.
- `scripts/pegasus_all_photo/file_utils.py` — Info file (ukuran, hash, MIME, waktu).
- `scripts/pegasus_all_photo/report_builder.py` — Perakit output teks/JSON.

## Catatan
- Tidak semua file/foto memiliki EXIF atau GPS.
- Akurasi parsing XMP dasar bergantung pada struktur XMP; parser ini bersifat ringan.
- Gunakan alat ini hanya pada file yang legal dan milik Anda.

## Repo & Kontribusi
- GitHub: https://github.com/sobri3195
- Issue dan kontribusi pull request sangat dipersilakan.

## Author
Author: Lettu Kes dr. Muhammad Sobri Maulana, S.Kom, CEH, OSCP, OSCE  
Kontak: muhammadsobrimaulana31@gmail.com

## Donasi & Koneksi
- Donasi: https://lynk.id/muhsobrimaulana
- YouTube: https://www.youtube.com/@muhammadsobrimaulana6013
- Telegram: https://t.me/winlin_exploit
- TikTok: https://www.tiktok.com/@dr.sobri
- Grup WhatsApp: https://chat.whatsapp.com/B8nwRZOBMo64GjTwdXV8Bl
