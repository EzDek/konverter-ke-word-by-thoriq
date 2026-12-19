#!/usr/bin/env python3
"""
Konverter JPG / PNG / PDF -> Word (.docx) otomatis.

Cara kerja:
  - PDF berisi teks   -> dikonversi langsung dengan pdf2docx (tata letak dipertahankan)
  - PDF hasil scan    -> tiap halaman di-OCR (Tesseract) lalu ditulis ke Word
  - Gambar (JPG, PNG) -> di-OCR (Tesseract) lalu ditulis ke Word

Pemakaian:
  python converter.py                       -> buka aplikasi (GUI)
  python converter.py file1.pdf foto.jpg    -> konversi lewat perintah
  python converter.py --watch folder_masuk  -> pantau folder, konversi otomatis
"""
import argparse
import shutil
import sys
import threading
import time
from pathlib import Path

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PDF_EXT = {".pdf"}
SUPPORTED = IMG_EXT | PDF_EXT
DEFAULT_LANG = "ind+eng"


# --------------------------------------------------------------------------
# Persiapan Tesseract
# --------------------------------------------------------------------------
def setup_tesseract():
    import pytesseract

    if shutil.which("tesseract"):
        return pytesseract
    for p in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        "/opt/homebrew/bin/tesseract",
        "/usr/local/bin/tesseract",
    ):
        if Path(p).exists():
            pytesseract.pytesseract.tesseract_cmd = p
            return pytesseract
    raise RuntimeError(
        "Tesseract OCR belum terpasang. Lihat README.md untuk cara memasangnya."
    )


def pick_lang(pytesseract, wanted):
    """Pakai bahasa yang tersedia saja; jika tidak ada, jatuh ke 'eng'."""
    try:
        available = set(pytesseract.get_languages(config=""))
    except Exception:
        return "eng"
    chosen = [l for l in wanted.split("+") if l in available]
    return "+".join(chosen) if chosen else "eng"


# --------------------------------------------------------------------------
# OCR -> Word
# --------------------------------------------------------------------------
def preprocess(img):
    from PIL import ImageOps

    img = img.convert("L")
    return ImageOps.autocontrast(img)


TEXT_WIDTH_IN = 6.3  # lebar teks A4 dengan margin 2,5 cm


def ocr_rows(pytesseract, img, lang):
    """Baca gambar dengan OCR, kembalikan daftar baris beserta posisinya."""
    from statistics import median

    from pytesseract import Output

    data = pytesseract.image_to_data(img, lang=lang, output_type=Output.DICT)
    words = []
    for i, t in enumerate(data["text"]):
        try:
            conf = float(data["conf"][i])
        except (TypeError, ValueError):
            conf = -1
        if t.strip() and conf >= 20:
            words.append((data["left"][i], data["top"][i], data["width"][i], data["height"][i], t.strip()))
    if not words:
        return [], 1

    med_h = median(w[3] for w in words)

    # kelompokkan kata menjadi baris berdasarkan posisi vertikal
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
            if nxt[0] - (prev[0] + prev[2]) > 2.0 * h:  # jarak lebar = pindah kolom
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
    cur = None  # paragraf yang sedang berjalan (untuk menyambung baris yang terpotong)
    prev_bottom = None
    i = 0
    while i < len(rows):
        r = rows[i]
        n = len(r["cells"])

        # beberapa baris berurutan dengan jumlah kolom sama -> tabel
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
            cur["p"].add_run(" " + text)  # lanjutan paragraf yang sama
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
    sec = doc.sections[0]  # kertas A4
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.5)
    for i, img in enumerate(images):
        if i > 0:
            doc.add_page_break()
        rows, med_h = ocr_rows(pytesseract, preprocess(img), lang)
        rows_to_docx(doc, rows, med_h)
    doc.save(out_path)


# --------------------------------------------------------------------------
# Konversi per jenis file
# --------------------------------------------------------------------------
def pdf_has_text(path):
    import fitz  # PyMuPDF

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
    """Konversi satu file. Mengembalikan (path_output, keterangan)."""
    src = Path(src)
    ext = src.suffix.lower()
    if ext not in SUPPORTED:
        raise ValueError(f"Format tidak didukung: {src.name}")
    out_dir = Path(out_dir) if out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = unique_path(out_dir / (src.stem + ".docx"))
    mode = convert_pdf(src, out_path, lang) if ext in PDF_EXT else convert_image(src, out_path, lang)
    return out_path, mode


def collect_files(items):
    files = []
    for it in items:
        p = Path(it)
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in SUPPORTED)
        elif p.suffix.lower() in SUPPORTED:
            files.append(p)
    return files


# --------------------------------------------------------------------------
# Mode perintah & pantau folder
# --------------------------------------------------------------------------
def run_cli(items, out_dir, lang):
    files = collect_files(items)
    if not files:
        print("Tidak ada file JPG/PNG/PDF yang ditemukan.")
        return 1
    ok = 0
    for f in files:
        try:
            out, mode = convert_file(f, out_dir, lang)
            print(f"[OK]   {f.name} -> {out.name}  ({mode})")
            ok += 1
        except Exception as e:
            print(f"[GAGAL] {f.name}: {e}")
    print(f"Selesai: {ok}/{len(files)} file berhasil.")
    return 0 if ok == len(files) else 2


def run_watch(folder, out_dir, lang, interval=3):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    out_dir = Path(out_dir) if out_dir else folder / "hasil_word"
    done = set()
    print(f"Memantau folder: {folder}\nHasil Word disimpan di: {out_dir}\nTekan Ctrl+C untuk berhenti.")
    try:
        while True:
            for f in collect_files([folder]):
                if f in done:
                    continue
                size = f.stat().st_size
                time.sleep(1)  # pastikan file selesai disalin
                if f.stat().st_size != size:
                    continue
                done.add(f)
                try:
                    out, mode = convert_file(f, out_dir, lang)
                    print(f"[OK]   {f.name} -> {out.name}  ({mode})")
                except Exception as e:
                    print(f"[GAGAL] {f.name}: {e}")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nBerhenti.")


# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------
def open_folder(path):
    import os
    import subprocess

    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception:
        pass


def run_gui():
    import queue
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    BLUE, BLUE_D = "#2563EB", "#1D4ED8"
    GREEN, GREEN_D = "#16A34A", "#15803D"
    GRAY, GRAY_D = "#E5E7EB", "#D1D5DB"
    BG, CARD, TEXT, MUTED = "#F3F6FB", "#FFFFFF", "#1F2937", "#6B7280"
    FONT = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
    LANGS = {"Indonesia + Inggris": "ind+eng", "Indonesia": "ind", "Inggris": "eng"}

    root = tk.Tk()
    root.title("Konverter ke Word")
    root.geometry("700x660")
    root.minsize(620, 580)
    root.configure(bg=BG)

    files, errors = [], {}
    state = {"out_dir": None, "busy": False, "last_dir": None}

    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", rowheight=30, font=(FONT, 10), background=CARD,
                    fieldbackground=CARD, foreground=TEXT, borderwidth=0)
    style.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#EEF2F8",
                    foreground=MUTED, relief="flat")
    style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", TEXT)])
    style.configure("Green.Horizontal.TProgressbar", troughcolor=GRAY, background=GREEN,
                    thickness=10, borderwidth=0)

    def button(parent, text, cmd, bg, hover, fg="white", size=10, padx=16, pady=8):
        b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, activebackground=hover,
                      activeforeground=fg, relief="flat", bd=0, cursor="hand2",
                      font=(FONT, size, "bold"), padx=padx, pady=pady)
        b.colors = (bg, hover)
        b.bind("<Enter>", lambda e: b["state"] != "disabled" and b.config(bg=b.colors[1]))
        b.bind("<Leave>", lambda e: b["state"] != "disabled" and b.config(bg=b.colors[0]))
        return b

    # ---------- header ----------
    head = tk.Frame(root, bg=BLUE)
    head.pack(fill="x")
    tk.Label(head, text="Konverter ke Word", bg=BLUE, fg="white",
             font=(FONT, 20, "bold")).pack(anchor="w", padx=24, pady=(18, 0))
    tk.Label(head, text="Ubah JPG, PNG, dan PDF menjadi dokumen Word (.docx)",
             bg=BLUE, fg="#DBEAFE", font=(FONT, 10)).pack(anchor="w", padx=24, pady=(0, 18))

    body = tk.Frame(root, bg=BG)
    body.pack(fill="both", expand=True, padx=24, pady=16)
    # bagian bawah dipasang lebih dulu supaya selalu terlihat; daftar file mengisi sisa ruang
    bottom = tk.Frame(body, bg=BG)
    bottom.pack(side="bottom", fill="x")

    # ---------- langkah 1: pilih file ----------
    tk.Label(body, text="1.  Pilih satu file", bg=BG, fg=TEXT,
             font=(FONT, 12, "bold")).pack(anchor="w")
    bar1 = tk.Frame(body, bg=BG)
    bar1.pack(fill="x", pady=(8, 8))

    card = tk.Frame(body, bg=CARD, highlightbackground="#D8DEE9", highlightthickness=1)
    card.pack(fill="both", expand=True)
    tree = ttk.Treeview(card, columns=("nama", "status"), show="headings", selectmode="extended")
    tree.heading("nama", text="File", anchor="w")
    tree.heading("status", text="Status", anchor="w")
    tree.column("nama", width=420, anchor="w")
    tree.column("status", width=130, anchor="w", stretch=False)
    tree.tag_configure("ok", foreground=GREEN_D)
    tree.tag_configure("fail", foreground="#DC2626")
    tree.tag_configure("run", foreground=BLUE)
    sb = ttk.Scrollbar(card, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)
    hint = tk.Label(card, text="Belum ada file.\nKlik  “Pilih File”  untuk memilih satu file.",
                    bg=CARD, fg=MUTED, font=(FONT, 11), justify="center")
    hint.place(relx=0.5, rely=0.5, anchor="center")

    # ---------- langkah 2: pilihan ----------
    tk.Label(bottom, text="2.  Pilihan", bg=BG, fg=TEXT,
             font=(FONT, 12, "bold")).pack(anchor="w", pady=(16, 6))
    opt = tk.Frame(bottom, bg=BG)
    opt.pack(fill="x")
    tk.Label(opt, text="Simpan hasil di:", bg=BG, fg=MUTED, font=(FONT, 10)).grid(row=0, column=0, sticky="w")
    out_label = tk.Label(opt, text="Folder yang sama dengan file asli", bg=BG, fg=TEXT,
                         font=(FONT, 10), anchor="w")
    out_label.grid(row=0, column=1, sticky="w", padx=10)
    tk.Label(opt, text="Bahasa dokumen:", bg=BG, fg=MUTED, font=(FONT, 10)).grid(row=1, column=0, sticky="w", pady=(8, 0))
    lang_box = ttk.Combobox(opt, values=list(LANGS), state="readonly", width=22, font=(FONT, 10))
    lang_box.current(0)
    lang_box.grid(row=1, column=1, sticky="w", padx=10, pady=(8, 0))
    opt.columnconfigure(1, weight=1)

    # ---------- langkah 3: konversi ----------
    convert_btn = button(bottom, "Ubah ke Word", None, GREEN, GREEN_D, size=13, pady=12)
    convert_btn.pack(fill="x", pady=(18, 8))
    progress = ttk.Progressbar(bottom, style="Green.Horizontal.TProgressbar", mode="determinate")
    progress.pack(fill="x")
    status_label = tk.Label(bottom, text="", bg=BG, fg=MUTED, font=(FONT, 10), anchor="w")
    status_label.pack(fill="x", pady=(6, 0))
    open_btn = button(bottom, "Buka folder hasil", None, BLUE, BLUE_D, size=10)

    # ---------- fungsi ----------
    def set_convert_enabled():
        on = bool(files) and not state["busy"]
        convert_btn.config(state="normal" if on else "disabled",
                           bg=GREEN if on else GRAY_D, fg="white" if on else MUTED,
                           cursor="hand2" if on else "arrow")
        convert_btn.colors = (GREEN, GREEN_D)

    def refresh():
        if files:
            hint.place_forget()
        else:
            hint.place(relx=0.5, rely=0.5, anchor="center")
        set_convert_enabled()

    def add_paths(paths):
        for f in collect_files(paths):
            if f not in files:
                files.append(f)
                tree.insert("", "end", iid=str(f), values=(f.name, "Menunggu"))
        refresh()

    def choose_file():
        """Pilih SATU file. Memilih lagi akan menggantikan file sebelumnya."""
        if state["busy"]:
            return
        sel = filedialog.askopenfilename(
            title="Pilih satu file",
            filetypes=[("Gambar & PDF", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.webp *.pdf")])
        if sel:
            clear_all()
            add_paths([sel])

    def clear_all():
        if state["busy"]:
            return
        tree.delete(*tree.get_children())
        files.clear()
        errors.clear()
        progress.config(value=0)
        status_label.config(text="")
        open_btn.pack_forget()
        refresh()

    def remove_selected(_=None):
        if state["busy"]:
            return
        for iid in tree.selection():
            tree.delete(iid)
            files[:] = [f for f in files if str(f) != iid]
        refresh()

    def choose_out():
        d = filedialog.askdirectory(title="Pilih folder untuk menyimpan hasil")
        if d:
            state["out_dir"] = d
            out_label.config(text=d if len(d) < 48 else "..." + d[-45:])

    def reset_out():
        state["out_dir"] = None
        out_label.config(text="Folder yang sama dengan file asli")

    def show_error(_=None):
        sel = tree.selection()
        if sel:
            f = next((x for x in files if str(x) == sel[0]), None)
            if f in errors:
                messagebox.showerror("Gagal mengonversi", f"{f.name}\n\n{errors[f]}")

    # Proses konversi berjalan di thread terpisah dan TIDAK boleh menyentuh Tkinter.
    # Ia hanya mengirim pesan lewat antrean; jendela utama yang membacanya dan memperbarui tampilan.
    msgs = queue.Queue()

    def set_status(f, text, tag=""):
        msgs.put(("status", f, text, tag))

    def poll():
        try:
            while True:
                m = msgs.get_nowait()
                if m[0] == "status":
                    _, f, text, tag = m
                    if tree.exists(str(f)):
                        tree.item(str(f), values=(f.name, text), tags=(tag,))
                elif m[0] == "progress":
                    progress.config(value=m[1])
                elif m[0] == "done":
                    finish(m[1], m[2], m[3])
        except queue.Empty:
            pass
        root.after(100, poll)

    def finish(ok, total, outs):
        state["busy"] = False
        status_label.config(text=f"Selesai: {ok} dari {total} file berhasil diubah.",
                            fg=GREEN_D if ok == total else "#B45309")
        if outs:
            state["last_dir"] = outs[0].parent
            open_btn.pack(anchor="w", pady=(8, 0))
        set_convert_enabled()
        if any("Tesseract" in m for m in errors.values()):
            messagebox.showwarning(
                "Tesseract belum terpasang",
                "Membaca teks dari gambar memerlukan Tesseract OCR.\nLihat README.md untuk cara memasangnya.")
        elif ok < total:
            messagebox.showinfo("Sebagian gagal", "Klik dua kali pada file yang berstatus “Gagal” untuk melihat penyebabnya.")

    def work(batch, lang_code, dest):
        ok, outs, total = 0, [], len(batch)
        try:
            for i, f in enumerate(batch, 1):
                set_status(f, "Memproses...", "run")
                try:
                    out, _mode = convert_file(f, dest, lang_code)
                    outs.append(out)
                    ok += 1
                    set_status(f, "✓ Selesai", "ok")
                except Exception as e:  # noqa: BLE001
                    errors[f] = str(e)
                    set_status(f, "✗ Gagal", "fail")
                msgs.put(("progress", i / total * 100))
        finally:
            msgs.put(("done", ok, total, outs))  # selalu kirim, agar tombol tidak macet

    def start():
        if not files or state["busy"]:
            return
        state["busy"] = True
        errors.clear()
        for f in files:
            tree.item(str(f), values=(f.name, "Menunggu"), tags=())
        progress.config(value=0)
        open_btn.pack_forget()
        status_label.config(text="Sedang memproses, mohon tunggu...", fg=MUTED)
        set_convert_enabled()
        threading.Thread(
            target=work, args=(list(files), LANGS[lang_box.get()], state["out_dir"]), daemon=True
        ).start()

    # tombol-tombol
    button(bar1, "Pilih File", choose_file, BLUE, BLUE_D).pack(side="left")
    button(opt, "Ubah", choose_out, GRAY, GRAY_D, fg=TEXT, padx=12, pady=3).grid(row=0, column=2, padx=(0, 6))
    button(opt, "Reset", reset_out, GRAY, GRAY_D, fg=TEXT, padx=12, pady=3).grid(row=0, column=3)
    convert_btn.config(command=start)
    open_btn.config(command=lambda: open_folder(state["last_dir"]))
    tree.bind("<Delete>", remove_selected)
    tree.bind("<Double-1>", show_error)

    refresh()
    root.after(100, poll)
    root.mainloop()


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Konversi JPG/PNG/PDF ke Word (.docx)")
    ap.add_argument("inputs", nargs="*", help="file atau folder")
    ap.add_argument("-o", "--output", help="folder hasil")
    ap.add_argument("-l", "--lang", default=DEFAULT_LANG, help="bahasa OCR (default ind+eng)")
    ap.add_argument("--watch", metavar="FOLDER", help="pantau folder dan konversi otomatis")
    a = ap.parse_args()

    if a.watch:
        run_watch(a.watch, a.output, a.lang)
    elif a.inputs:
        sys.exit(run_cli(a.inputs, a.output, a.lang))
    else:
        run_gui()


if __name__ == "__main__":
    main()