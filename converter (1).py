import io
import shutil
import subprocess
import zipfile
from pathlib import Path

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PDF_EXT = {".pdf"}
WORD_EXT = {".docx", ".doc"}
SUPPORTED = IMG_EXT | PDF_EXT
DEFAULT_LANG = "ind+eng"
TEXT_WIDTH_IN = 6.3


def setup_tesseract():
    import pytesseract

    if shutil.which("tesseract"):
        return pytesseract
    for p in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        "/opt/homebrew/bin/tesseract",
        "/usr/local/bin/tesseract",
        "/usr/bin/tesseract",
    ):
        if Path(p).exists():
            pytesseract.pytesseract.tesseract_cmd = p
            return pytesseract
    raise RuntimeError(
        "Tesseract OCR belum terpasang. Pastikan packages.txt berisi tesseract-ocr lalu deploy ulang."
    )


def pick_lang(pytesseract, wanted):
    try:
        available = set(pytesseract.get_languages(config=""))
    except Exception:
        return "eng"
    chosen = [lang for lang in wanted.split("+") if lang in available]
    return "+".join(chosen) if chosen else "eng"


def preprocess(img):
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(img).convert("L")
    w, h = img.size
    longest = max(w, h)
    if longest < 2600:
        scale = min(4.0, 2600 / longest)
        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.BICUBIC)
    return ImageOps.autocontrast(img, cutoff=0.5)


def ocr_rows(pytesseract, img, lang):
    from statistics import median
    from pytesseract import Output

    data = pytesseract.image_to_data(
        img,
        lang=lang,
        config="--oem 3 --psm 3",
        output_type=Output.DICT,
    )
    words = []
    for i, t in enumerate(data["text"]):
        try:
            conf = float(data["conf"][i])
        except (TypeError, ValueError):
            conf = -1
        if t.strip() and conf >= 15:
            words.append(
                (data["left"][i], data["top"][i], data["width"][i], data["height"][i], t.strip())
            )
    if not words:
        return [], 1

    med_h = median(w[3] for w in words)
    words.sort(key=lambda w: w[1] + w[3] / 2)
    groups = []
    for w in words:
        cy = w[1] + w[3] / 2
        if groups and abs(cy - groups[-1]["cy"]) < 0.55 * med_h:
            g = groups[-1]
            g["words"].append(w)
            g["cy"] = sum(x[1] + x[3] / 2 for x in g["words"]) / len(g["words"])
        else:
            groups.append({"cy": cy, "words": [w]})

    rows = []
    for g in groups:
        ws = sorted(g["words"], key=lambda w: w[0])
        h = median(w[3] for w in ws)
        cells, cur = [], [ws[0]]
        for prev, nxt in zip(ws, ws[1:]):
            if nxt[0] - (prev[0] + prev[2]) > 3.5 * h:
                cells.append(cur)
                cur = []
            cur.append(nxt)
        cells.append(cur)
        rows.append(
            {
                "cells": [" ".join(w[4] for w in c) for c in cells],
                "left": min(w[0] for w in ws),
                "right": max(w[0] + w[2] for w in ws),
                "top": min(w[1] for w in ws),
                "bottom": max(w[1] + w[3] for w in ws),
                "h": h,
            }
        )
    rows.sort(key=lambda r: r["top"])
    return rows, med_h


def _align_of(r, pl, pr):
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A

    w = max(pr - pl, 1)
    cl, cr = r["left"] - pl, pr - r["right"]
    if cl > 0.12 * w and cr > 0.12 * w and abs(cl - cr) < 0.06 * w:
        return A.CENTER, "center"
    if cr < 0.06 * w and cl > 0.45 * w:
        return A.RIGHT, "right"
    return A.LEFT, "left"


def rows_to_docx(doc, rows, med_h):
    from docx.shared import Inches, Pt

    if not rows:
        return
    pl = min(r["left"] for r in rows)
    pr = max(r["right"] for r in rows)
    w = max(pr - pl, 1)
    prev_bottom = None

    for r in rows:
        text = "\t".join(r["cells"])
        al, al_name = _align_of(r, pl, pr)
        heading = len(r["cells"]) == 1 and r["h"] > 1.6 * med_h
        gap = (r["top"] - prev_bottom) if prev_bottom is not None else 0

        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.space_before = Pt(8 if gap > 0.9 * r["h"] else 0)
        p.alignment = al
        if al_name == "left" and (r["left"] - pl) > 0.04 * w:
            pf.left_indent = Inches((r["left"] - pl) / w * TEXT_WIDTH_IN)
        run = p.add_run(text)
        run.font.size = Pt(11)
        if heading:
            run.bold = True
            run.font.size = Pt(max(13, min(20, 11 * r["h"] / med_h)))
        prev_bottom = r["bottom"]


def ocr_images_to_docx(images, out_path, lang):
    from docx import Document
    from docx.shared import Cm

    pytesseract = setup_tesseract()
    lang = pick_lang(pytesseract, lang)
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.5)
    for i, img in enumerate(images):
        if i > 0:
            doc.add_page_break()
        rows, med_h = ocr_rows(pytesseract, preprocess(img), lang)
        rows_to_docx(doc, rows, med_h)
    doc.save(out_path)


def pdf_has_text(path):
    import fitz

    with fitz.open(path) as pdf:
        return sum(len(p.get_text().strip()) for p in pdf) > 20


def convert_pdf(src, out_path, lang):
    if pdf_has_text(src):
        from pdf2docx import Converter

        cv = Converter(str(src))
        try:
            cv.convert(str(out_path))
        finally:
            cv.close()
        return "PDF teks (tata letak dipertahankan)"

    import fitz
    from PIL import Image

    images = []
    with fitz.open(src) as pdf:
        for page in pdf:
            pix = page.get_pixmap(dpi=300)
            images.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    ocr_images_to_docx(images, out_path, lang)
    return "PDF scan (OCR)"


def convert_image(src, out_path, lang):
    from PIL import Image

    with Image.open(src) as img:
        ocr_images_to_docx([img.copy()], out_path, lang)
    return "Gambar (OCR)"


def unique_path(path):
    if not path.exists():
        return path
    n = 1
    while True:
        cand = path.with_name(f"{path.stem} ({n}){path.suffix}")
        if not cand.exists():
            return cand
        n += 1


def convert_file(src, out_dir=None, lang=DEFAULT_LANG):
    src = Path(src)
    ext = src.suffix.lower()
    if ext not in SUPPORTED:
        raise ValueError(f"Format tidak didukung: {src.name}")
    out_dir = Path(out_dir) if out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = unique_path(out_dir / (src.stem + ".docx"))
    mode = convert_pdf(src, out_path, lang) if ext in PDF_EXT else convert_image(src, out_path, lang)
    return out_path, mode


def _find_libreoffice():
    for cmd in ("libreoffice", "soffice"):
        found = shutil.which(cmd)
        if found:
            return found
    raise RuntimeError(
        "LibreOffice belum terpasang. Pastikan packages.txt berisi libreoffice lalu deploy ulang."
    )


def convert_word_to_pdf(src, out_dir):
    src = Path(src)
    if src.suffix.lower() not in WORD_EXT:
        raise ValueError(f"Format tidak didukung: {src.name}")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lo = _find_libreoffice()
    res = subprocess.run(
        [lo, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(src)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    pdf_path = out_dir / f"{src.stem}.pdf"
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Gagal mengubah Word ke PDF: {res.stderr.strip() or res.stdout.strip()}")
    return pdf_path


def convert_pdf_to_images(pdf_path, stem=None, dpi=200):
    import fitz

    pdf_path = Path(pdf_path)
    base = stem or pdf_path.stem
    page_bytes = []
    with fitz.open(pdf_path) as pdf:
        for page in pdf:
            pix = page.get_pixmap(dpi=dpi, alpha=False)
            page_bytes.append(pix.tobytes("jpg"))

    if not page_bytes:
        raise RuntimeError("Tidak ada halaman yang bisa diubah menjadi gambar.")

    if len(page_bytes) == 1:
        return page_bytes[0], f"{base}.jpg", "image/jpeg"

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for i, data in enumerate(page_bytes, start=1):
            zf.writestr(f"{base}_hal_{i}.jpg", data)
    return zip_buf.getvalue(), f"{base}_jpg.zip", "application/zip"


def convert_word_to_images(src, out_dir, dpi=200):
    src = Path(src)
    pdf_path = convert_word_to_pdf(src, out_dir)
    return convert_pdf_to_images(pdf_path, stem=src.stem, dpi=dpi)


def convert_images_to_pdf(img_paths):
    from PIL import Image, ImageOps

    rgb_images = []
    for p in img_paths:
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im)
            if im.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", im.size, (255, 255, 255))
                converted = im.convert("RGBA")
                bg.paste(converted, mask=converted.split()[-1])
                rgb_images.append(bg)
            else:
                rgb_images.append(im.convert("RGB"))

    if not rgb_images:
        raise RuntimeError("Pilih minimal satu gambar.")

    buf = io.BytesIO()
    first, rest = rgb_images[0], rgb_images[1:]
    first.save(buf, format="PDF", save_all=True, append_images=rest, resolution=150.0)
    return buf.getvalue()


def merge_pdfs(pdf_paths):
    import fitz

    if len(pdf_paths) < 2:
        raise ValueError("Pilih minimal dua file PDF untuk digabungkan.")
    merged = fitz.open()
    try:
        for p in pdf_paths:
            with fitz.open(p) as doc:
                merged.insert_pdf(doc)
        return merged.tobytes(garbage=4, deflate=True)
    finally:
        merged.close()


def parse_page_ranges(range_text, total_pages):
    pages = []
    for part in range_text.split(","):
        item = part.strip()
        if not item:
            continue
        if "-" in item:
            bounds = item.split("-", 1)
            start = int(bounds[0].strip())
            end = int(bounds[1].strip())
            if start < 1 or end > total_pages or start > end:
                raise ValueError(
                    f"Rentang halaman tidak valid: {item} (total {total_pages} halaman)"
                )
            pages.extend(range(start - 1, end))
        else:
            num = int(item)
            if num < 1 or num > total_pages:
                raise ValueError(
                    f"Nomor halaman di luar batas: {num} (total {total_pages} halaman)"
                )
            pages.append(num - 1)
    if not pages:
        raise ValueError("Masukkan minimal satu nomor halaman, misalnya: 1-3, 5")
    return pages


def split_pdf(pdf_path, mode="range", range_text=""):
    import fitz

    pdf_path = Path(pdf_path)
    with fitz.open(pdf_path) as src_doc:
        total = len(src_doc)
        if total == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")

        if mode == "range":
            indices = parse_page_ranges(range_text, total)
            out_doc = fitz.open()
            try:
                for idx in indices:
                    out_doc.insert_pdf(src_doc, from_page=idx, to_page=idx)
                return (
                    out_doc.tobytes(garbage=4, deflate=True),
                    f"{pdf_path.stem}_pisah.pdf",
                    "application/pdf",
                )
            finally:
                out_doc.close()

        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for idx in range(total):
                single = fitz.open()
                try:
                    single.insert_pdf(src_doc, from_page=idx, to_page=idx)
                    zf.writestr(
                        f"{pdf_path.stem}_hal_{idx + 1}.pdf",
                        single.tobytes(garbage=4, deflate=True),
                    )
                finally:
                    single.close()
        return zip_buf.getvalue(), f"{pdf_path.stem}_semua_halaman.zip", "application/zip"
