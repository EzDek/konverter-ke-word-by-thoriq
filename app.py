import importlib
import tempfile
from pathlib import Path

import streamlit as st

import converter

importlib.reload(converter)

st.set_page_config(page_title="Konverter Dokumen", layout="centered")
st.title("Konverter Dokumen")
st.caption("Konversi Word, PDF, dan gambar serta gabung atau pisah PDF dalam satu halaman")

MENU = [
    "JPG / PNG / PDF → Word (.docx)",
    "Word → PDF",
    "Word → JPG",
    "PDF → JPG",
    "JPG / PNG → PDF",
    "Gabung PDF (Merge)",
    "Pisah Halaman PDF (Split)",
]

fitur = st.selectbox("Pilih alat dokumen", options=MENU, index=0)

if fitur == "JPG / PNG / PDF → Word (.docx)":
    LANGS = {
        "Indonesia + Inggris": converter.DEFAULT_LANG,
        "Indonesia": "ind",
        "Inggris": "eng",
    }
    pilihan_bahasa = st.selectbox("Bahasa dokumen", options=list(LANGS.keys()), index=1)
    ext_list = sorted(ext.lstrip(".") for ext in converter.SUPPORTED)
    uploaded = st.file_uploader("Pilih satu file gambar atau PDF", type=ext_list)

    if uploaded is not None and st.button("Ubah ke Word", type="primary"):
        with st.spinner("Sedang memproses, mohon tunggu..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    src_path = tmp_path / uploaded.name
                    src_path.write_bytes(uploaded.getvalue())
                    out_path, mode = converter.convert_file(
                        src_path,
                        out_dir=tmp_path / "hasil",
                        lang=LANGS[pilihan_bahasa],
                    )
                    hasil_bytes = out_path.read_bytes()
                    nama_hasil = out_path.name

                st.success(f"Selesai diubah ({mode}).")
                st.download_button(
                    label="Unduh file Word (.docx)",
                    data=hasil_bytes,
                    file_name=nama_hasil,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            except Exception as e:
                st.error(f"Gagal mengonversi: {e}")

elif fitur == "Word → PDF":
    uploaded = st.file_uploader("Pilih file Word (.docx / .doc)", type=["docx", "doc"])
    if uploaded is not None and st.button("Ubah ke PDF", type="primary"):
        with st.spinner("Sedang mengubah Word ke PDF..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    src_path = tmp_path / uploaded.name
                    src_path.write_bytes(uploaded.getvalue())
                    pdf_path = converter.convert_word_to_pdf(src_path, tmp_path / "hasil")
                    hasil_bytes = pdf_path.read_bytes()
                    nama_hasil = pdf_path.name

                st.success("Selesai diubah ke PDF.")
                st.download_button(
                    label="Unduh file PDF (.pdf)",
                    data=hasil_bytes,
                    file_name=nama_hasil,
                    mime="application/pdf",
                )
            except Exception as e:
                st.error(f"Gagal mengonversi: {e}")

elif fitur == "Word → JPG":
    dpi = st.select_slider("Ketajaman gambar (DPI)", options=[150, 200, 300], value=200)
    uploaded = st.file_uploader("Pilih file Word (.docx / .doc)", type=["docx", "doc"])
    if uploaded is not None and st.button("Ubah ke JPG", type="primary"):
        with st.spinner("Sedang mengubah Word ke JPG..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    src_path = tmp_path / uploaded.name
                    src_path.write_bytes(uploaded.getvalue())
                    hasil_bytes, nama_hasil, mime_type = converter.convert_word_to_images(
                        src_path, tmp_path / "hasil", dpi=dpi
                    )

                label = (
                    "Unduh gambar JPG"
                    if mime_type == "image/jpeg"
                    else "Unduh semua halaman (.zip)"
                )
                st.success("Selesai diubah ke JPG.")
                st.download_button(
                    label=label,
                    data=hasil_bytes,
                    file_name=nama_hasil,
                    mime=mime_type,
                )
            except Exception as e:
                st.error(f"Gagal mengonversi: {e}")

elif fitur == "PDF → JPG":
    dpi = st.select_slider("Ketajaman gambar (DPI)", options=[150, 200, 300], value=200)
    uploaded = st.file_uploader("Pilih file PDF", type=["pdf"])
    if uploaded is not None and st.button("Ubah ke JPG", type="primary"):
        with st.spinner("Sedang mengubah PDF ke JPG..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    src_path = tmp_path / uploaded.name
                    src_path.write_bytes(uploaded.getvalue())
                    hasil_bytes, nama_hasil, mime_type = converter.convert_pdf_to_images(
                        src_path, dpi=dpi
                    )

                label = (
                    "Unduh gambar JPG"
                    if mime_type == "image/jpeg"
                    else "Unduh semua halaman (.zip)"
                )
                st.success("Selesai diubah ke JPG.")
                st.download_button(
                    label=label,
                    data=hasil_bytes,
                    file_name=nama_hasil,
                    mime=mime_type,
                )
            except Exception as e:
                st.error(f"Gagal mengonversi: {e}")

elif fitur == "JPG / PNG → PDF":
    ext_img = sorted(ext.lstrip(".") for ext in converter.IMG_EXT)
    uploaded_list = st.file_uploader(
        "Pilih satu atau beberapa gambar (urutan halaman mengikuti urutan file)",
        type=ext_img,
        accept_multiple_files=True,
    )
    if uploaded_list and st.button("Ubah ke PDF", type="primary"):
        with st.spinner("Sedang menyusun gambar menjadi PDF..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    paths = []
                    for idx, uf in enumerate(uploaded_list):
                        p = tmp_path / f"{idx:03d}_{uf.name}"
                        p.write_bytes(uf.getvalue())
                        paths.append(p)
                    hasil_bytes = converter.convert_images_to_pdf(paths)
                    nama_awal = Path(uploaded_list[0].name).stem

                st.success(f"Selesai menggabungkan {len(uploaded_list)} gambar menjadi PDF.")
                st.download_button(
                    label="Unduh file PDF (.pdf)",
                    data=hasil_bytes,
                    file_name=f"{nama_awal}.pdf",
                    mime="application/pdf",
                )
            except Exception as e:
                st.error(f"Gagal mengonversi: {e}")

elif fitur == "Gabung PDF (Merge)":
    uploaded_list = st.file_uploader(
        "Pilih minimal 2 file PDF (digabung sesuai urutan unggah)",
        type=["pdf"],
        accept_multiple_files=True,
    )
    if uploaded_list and st.button("Gabungkan PDF", type="primary"):
        with st.spinner("Sedang menggabungkan PDF..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    paths = []
                    for idx, uf in enumerate(uploaded_list):
                        p = tmp_path / f"{idx:03d}_{uf.name}"
                        p.write_bytes(uf.getvalue())
                        paths.append(p)
                    hasil_bytes = converter.merge_pdfs(paths)

                st.success(f"Selesai menggabungkan {len(uploaded_list)} file PDF.")
                st.download_button(
                    label="Unduh PDF gabungan (.pdf)",
                    data=hasil_bytes,
                    file_name="pdf_gabungan.pdf",
                    mime="application/pdf",
                )
            except Exception as e:
                st.error(f"Gagal menggabungkan: {e}")

else:
    uploaded = st.file_uploader("Pilih file PDF yang ingin dipisah", type=["pdf"])
    mode_pisah = st.radio(
        "Mode pemisahan",
        options=["Ambil halaman tertentu", "Pecah tiap halaman jadi file terpisah (.zip)"],
    )
    rentang = ""
    if mode_pisah == "Ambil halaman tertentu":
        rentang = st.text_input(
            "Nomor atau rentang halaman", value="1", placeholder="Contoh: 1-3, 5"
        )

    if uploaded is not None and st.button("Pisahkan PDF", type="primary"):
        with st.spinner("Sedang memisahkan halaman PDF..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    src_path = tmp_path / uploaded.name
                    src_path.write_bytes(uploaded.getvalue())
                    kode_mode = "range" if mode_pisah == "Ambil halaman tertentu" else "all"
                    hasil_bytes, nama_hasil, mime_type = converter.split_pdf(
                        src_path, mode=kode_mode, range_text=rentang
                    )

                label = (
                    "Unduh PDF hasil pisah"
                    if mime_type == "application/pdf"
                    else "Unduh semua halaman (.zip)"
                )
                st.success("Selesai memisahkan PDF.")
                st.download_button(
                    label=label,
                    data=hasil_bytes,
                    file_name=nama_hasil,
                    mime=mime_type,
                )
            except Exception as e:
                st.error(f"Gagal memisahkan: {e}")
