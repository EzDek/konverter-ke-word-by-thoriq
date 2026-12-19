import shutil
from pathlib import Path

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PDF_EXT = {".pdf"}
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
    chosen = [l for l in wanted.split("+") if l in available]
    return "+".join(chosen) if chosen else "eng"


def preprocess(img):
    from PIL import Image, ImageFilter, ImageOps

    img = ImageOps.exif_transpose(img).convert("L")
    w, h = img.size
    if max(w, h) < 1800:
        scale = min(2.5, 1800 / max(w, h))
        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=1)
    return img.filter(ImageFilter.SHARPEN)


def ocr_rows(pytesseract, img, lang):
    from statistics import median
    from pytesseract import Output

    data = pytesseract.image_to_data(
        img,
        lang=lang,
        config="--oem 3 --psm 6",
        output_type=Output.DICT,
    )
    words = []
    for i, t in enumerate(data["text"]):
        try:
            conf = float(data["conf"][i])
        except (TypeError, ValueError):
            conf = -1
        if t.strip() and conf >= 45:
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
        if groups and abs(cy - groups[-1]["cy"]) < 0.5 * med_h:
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
            if nxt[0] - (prev[0] + prev[2]) > 3.0 * h:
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
    if cl > 0.08 * w and cr > 0.08 * w and abs(cl - cr) < 0.06 * w:
        return A.CENTER, "center"
    if cr < 0.04 * w and cl > 0.30 * w:
        return A.RIGHT, "right"
    return A.LEFT, "left"


def rows_to_docx(doc, rows, med_h):
    from docx.shared import Inches, Pt

    if not rows:
        return
    pl = min(r["left"] for r in rows)
    pr = max(r["right"] for r in rows)
    w = max(pr - pl, 1)
    cur = None
    prev_bottom = None
    i = 0
    while i < len(rows):
        r = rows[i]
        n = len(r["cells"])

        if n >= 2:
            j = i
            while j + 1 < len(rows) and len(rows[j + 1]["cells"]) == n:
                j += 1
            if j > i:
                table = doc.add_table(rows=j - i + 1, cols=n)
                table.style = "Table Grid"
                for ri, row in enumerate(rows[i : j + 1]):
                    for ci, text in enumerate(row["cells"]):
                        table.cell(ri, ci).text = text
                cur, prev_bottom, i = None, rows[j]["bottom"], j + 1
                continue

        text = "\t".join(r["cells"])
        al, al_name = _align_of(r, pl, pr)
        heading = n == 1 and r["h"] > 1.35 * med_h
        gap = (r["top"] - prev_bottom) if prev_bottom is not None else 0
        is_open = al_name == "left" and not heading and r["right"] >= pr - 0.07 * w

        if (
            cur
            and cur["open"]
            and al_name == "left"
            and not heading
            and gap < 0.7 * r["h"]
            and abs(r["left"] - cur["left"]) < 0.06 * w
        ):
            cur["p"].add_run(" " + text)
            cur["open"], cur["left"] = is_open, r["left"]
        else:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.space_after = Pt(0)
            pf.space_before = Pt(8 if gap > 0.7 * r["h"] else 0)
            p.alignment = al
            if al_name == "left" and (r["left"] - pl) > 0.04 * w:
                pf.left_indent = Inches((r["left"] - pl) / w * TEXT_WIDTH_IN)
            run = p.add_run(text)
            if heading:
                run.bold = True
                run.font.size = Pt(max(13, min(26, 11 * r["h"] / med_h)))
            cur = {"p": p, "open": is_open, "left": r["left"]}
        prev_bottom = r["bottom"]
        i += 1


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
