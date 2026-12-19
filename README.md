# Konverter Dokumen (Ala iLovePDF)

Aplikasi web berbasis **Streamlit** untuk mengonversi, menggabungkan, dan memisahkan dokumen langsung dari browser HP maupun komputer tanpa instalasi Python di perangkat pengguna.

## Fitur

| Alat | Fungsi |
|---|---|
| JPG / PNG / PDF → Word (`.docx`) | Mengubah PDF berisi teks dengan `pdf2docx` (tata letak dipertahankan), serta gambar dan PDF hasil scan dengan OCR Tesseract |
| Word (`.docx` / `.doc`) → PDF | Mengonversi dokumen Word menjadi PDF melalui LibreOffice headless |
| Word (`.docx` / `.doc`) → JPG | Merender halaman dokumen Word menjadi JPG (1 halaman `.jpg`, banyak halaman `.zip`) dengan pilihan 150, 200, atau 300 DPI |
| PDF → JPG | Merender halaman PDF menjadi JPG (1 halaman `.jpg`, banyak halaman `.zip`) dengan pilihan 150, 200, atau 300 DPI |
| JPG / PNG → PDF | Menggabungkan satu atau beberapa gambar menjadi satu file PDF sesuai urutan unggah |
| Gabung PDF (Merge) | Menggabungkan minimal 2 file PDF sesuai urutan unggah |
| Pisah Halaman PDF (Split) | Mengambil nomor atau rentang halaman tertentu (contoh: `1-3, 5`) atau memecah tiap halaman menjadi file terpisah dalam `.zip` |

## Struktur File Repository

Letakkan file-file berikut sejajar di folder utama repository:

- `app.py` — antarmuka web Streamlit
- `converter.py` — logika konversi, OCR, dan pengolahan PDF
- `requirements.txt` — daftar pustaka Python (`streamlit`, `pdf2docx`, `PyMuPDF`, `python-docx`, `pytesseract`, `Pillow`)
- `packages.txt` — paket sistem Linux untuk server Streamlit Community Cloud
- `README.md` — dokumentasi proyek

## Deploy di Streamlit Community Cloud

1. Unggah semua file di atas ke folder utama repository GitHub.
2. Buka [Streamlit Community Cloud](https://share.streamlit.io/) lalu pilih repository, branch `main`, dan **Main file path** `app.py`.
3. Klik **Deploy**. Jika sebelumnya aplikasi sudah aktif dan `packages.txt` baru diperbarui, hapus aplikasi lama lalu **Deploy** ulang agar server memasang paket sistem (`tesseract-ocr` dan `libreoffice`) dari awal.

## Menjalankan di Komputer Lokal

1. Pasang Python 3.9+, **Tesseract OCR** (beserta data bahasa Indonesia `ind`), dan **LibreOffice** (untuk fitur Word → PDF dan Word → JPG).
2. Pasang pustaka Python:

   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan aplikasi:

   ```bash
   streamlit run app.py
   ```

## Catatan

- Bahasa OCR bawaan pada menu JPG/PNG/PDF → Word diatur ke `Indonesia`, dan dapat diubah ke `Indonesia + Inggris` atau `Inggris`.
- Hasil OCR paling akurat pada gambar yang tajam, lurus, dan terang.
- File unggahan diproses di folder sementara lalu otomatis dihapus setelah konversi selesai.
