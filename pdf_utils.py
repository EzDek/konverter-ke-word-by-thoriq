import hashlib
import secrets

try:  # PyMuPDF baru memakai nama 'pymupdf'; 'fitz' dipertahankan untuk versi lama
    import pymupdf as fitz
except ImportError:  # pragma: no cover
    import fitz


def inspect_pdf_bytes(pdf_bytes):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        page_count = len(doc)
        size_info = "-"
        if page_count > 0:
            rect = doc[0].rect
            w_mm = round(rect.width * 25.4 / 72)
            h_mm = round(rect.height * 25.4 / 72)
            size_info = f"{w_mm} × {h_mm} mm"
    sha_short = hashlib.sha256(pdf_bytes).hexdigest()[:12].upper()
    return page_count, size_info, sha_short


def rotate_pdf_bytes(pdf_bytes, angle, target_range=""):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        total = len(doc)
        if total == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        if target_range.strip():
            indices = parse_ranges(target_range, total)
        else:
            indices = list(range(total))
        for idx in indices:
            page = doc[idx]
            page.set_rotation((page.rotation + angle) % 360)
        return doc.tobytes(garbage=4, deflate=True), len(indices), total


def apply_pdf_watermark(pdf_bytes, watermark_text, font_size=28, opacity=0.22):
    label = watermark_text.strip()
    if not label:
        raise ValueError("Teks watermark tidak boleh kosong.")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if len(doc) == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        mat = fitz.Matrix(30)
        for page in doc:
            rect = page.rect
            step_x = max(180, font_size * 8)
            step_y = max(140, font_size * 5)
            y = 40
            while y < rect.height + 120:
                x = -40
                while x < rect.width + 120:
                    pt = fitz.Point(x, y)
                    page.insert_text(
                        pt,
                        label,
                        fontsize=font_size,
                        fontname="helv",
                        color=(0.31, 0.27, 0.90),
                        fill_opacity=opacity,
                        morph=(pt, mat),
                        overlay=True,
                    )
                    x += step_x
                y += step_y
        return doc.tobytes(garbage=4, deflate=True)


# ---------------------------------------------------------------------------
# Utilitas baru
# ---------------------------------------------------------------------------
def parse_ranges(text, total):
    """Ubah teks '1-3, 5' menjadi daftar indeks halaman (basis 0), terurut dan unik."""
    cleaned = (text or "").replace(" ", "")
    if not cleaned:
        raise ValueError("Nomor halaman belum diisi.")
    hasil = set()
    for part in cleaned.split(","):
        if not part:
            continue
        if "-" in part:
            a, _, b = part.partition("-")
            if not (a.isdigit() and b.isdigit()):
                raise ValueError(f"Format '{part}' tidak valid. Contoh yang benar: 1-3, 5")
            awal, akhir = int(a), int(b)
            if awal > akhir:
                awal, akhir = akhir, awal
        else:
            if not part.isdigit():
                raise ValueError(f"Format '{part}' tidak valid. Contoh yang benar: 1-3, 5")
            awal = akhir = int(part)
        if awal < 1 or akhir > total:
            raise ValueError(f"Halaman '{part}' di luar jangkauan (PDF ini berisi {total} halaman).")
        hasil.update(range(awal - 1, akhir))
    if not hasil:
        raise ValueError("Nomor halaman belum diisi.")
    return sorted(hasil)


def format_size(num_bytes):
    ukuran = float(num_bytes)
    for satuan in ("B", "KB", "MB", "GB"):
        if ukuran < 1024 or satuan == "GB":
            return f"{ukuran:.0f} {satuan}" if satuan == "B" else f"{ukuran:.1f} {satuan}"
        ukuran /= 1024


def pdf_page_count(pdf_bytes):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF ini terkunci password. Buka kunci dulu lewat alat 'Kunci & Buka Kunci PDF'.")
        return len(doc)


def pdf_is_encrypted(pdf_bytes):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return bool(doc.needs_pass)


def compress_pdf_bytes(pdf_bytes, level="sedang"):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF ini terkunci password. Buka kunci dulu lewat alat 'Kunci & Buka Kunci PDF'.")
        if len(doc) == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        pengaturan = {
            "sedang": dict(dpi_threshold=150, dpi_target=110, quality=75),
            "maksimal": dict(dpi_threshold=110, dpi_target=72, quality=50),
        }
        if level in pengaturan:
            try:
                doc.rewrite_images(**pengaturan[level])
            except Exception:
                pass  # PyMuPDF lama atau gambar khusus: lanjut dengan pemadatan struktur saja
            try:
                doc.subset_fonts()
            except Exception:
                pass
        return doc.tobytes(
            garbage=4,
            clean=True,
            deflate=True,
            deflate_images=True,
            deflate_fonts=True,
        )


def protect_pdf_bytes(pdf_bytes, password, allow_print=True, allow_copy=True):
    if len(password) < 4:
        raise ValueError("Password minimal 4 karakter.")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF ini sudah terkunci. Buka kunci dulu bila ingin mengganti password.")
        if len(doc) == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        izin = fitz.PDF_PERM_ACCESSIBILITY
        if allow_print:
            izin |= fitz.PDF_PERM_PRINT | fitz.PDF_PERM_PRINT_HQ
        if allow_copy:
            izin |= fitz.PDF_PERM_COPY
        return doc.tobytes(
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=secrets.token_urlsafe(16),  # password pemilik acak agar pembatasan izin berlaku
            permissions=izin,
            garbage=3,
            deflate=True,
        )


def unlock_pdf_bytes(pdf_bytes, password):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if not doc.needs_pass:
            raise RuntimeError("PDF ini tidak memakai password.")
        if not doc.authenticate(password):
            raise ValueError("Password salah. Coba periksa huruf besar/kecil.")
        return doc.tobytes(encryption=fitz.PDF_ENCRYPT_NONE, garbage=3, deflate=True)


NUMBER_FORMATS = {
    "1": "{n}",
    "Halaman 1": "Halaman {n}",
    "1 / total": "{n} / {t}",
    "Halaman 1 dari total": "Halaman {n} dari {t}",
}

NUMBER_POSITIONS = {
    "Bawah tengah": ("bawah", "tengah"),
    "Bawah kanan": ("bawah", "kanan"),
    "Bawah kiri": ("bawah", "kiri"),
    "Atas tengah": ("atas", "tengah"),
    "Atas kanan": ("atas", "kanan"),
    "Atas kiri": ("atas", "kiri"),
}


def add_page_numbers_bytes(pdf_bytes, fmt_label="Halaman 1 dari total", position_label="Bawah tengah",
                           start=1, font_size=11, skip_first=False):
    if fmt_label not in NUMBER_FORMATS or position_label not in NUMBER_POSITIONS:
        raise ValueError("Pilihan format atau posisi tidak dikenal.")
    template = NUMBER_FORMATS[fmt_label]
    vertikal, horizontal = NUMBER_POSITIONS[position_label]
    margin = 28
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF ini terkunci password. Buka kunci dulu lewat alat 'Kunci & Buka Kunci PDF'.")
        total_halaman = len(doc)
        if total_halaman == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        geser = 1 if skip_first else 0
        nomor_akhir = start + (total_halaman - geser) - 1
        for i, page in enumerate(doc):
            if skip_first and i == 0:
                continue
            nomor = start + (i - geser)
            teks = template.format(n=nomor, t=nomor_akhir)
            rect = page.rect
            lebar = fitz.get_text_length(teks, fontname="helv", fontsize=font_size)
            if horizontal == "kiri":
                x = margin
            elif horizontal == "kanan":
                x = rect.width - margin - lebar
            else:
                x = (rect.width - lebar) / 2
            y = rect.height - margin if vertikal == "bawah" else margin + font_size
            titik = fitz.Point(x, y) * page.derotation_matrix
            page.insert_text(
                titik,
                teks,
                fontsize=font_size,
                fontname="helv",
                color=(0.2, 0.2, 0.25),
                rotate=page.rotation,
                overlay=True,
            )
        return doc.tobytes(garbage=4, deflate=True)


def delete_pages_bytes(pdf_bytes, range_text):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.needs_pass:
            raise RuntimeError("PDF ini terkunci password. Buka kunci dulu lewat alat 'Kunci & Buka Kunci PDF'.")
        total = len(doc)
        indeks = parse_ranges(range_text, total)
        if len(indeks) >= total:
            raise ValueError("Tidak boleh menghapus semua halaman. Sisakan minimal satu halaman.")
        doc.delete_pages(indeks)
        return doc.tobytes(garbage=4, deflate=True), len(indeks), len(doc)
