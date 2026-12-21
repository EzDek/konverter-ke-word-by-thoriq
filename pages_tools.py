import tempfile
from pathlib import Path

import streamlit as st

import converter
import pdf_utils
import registry
from pdf_utils import apply_pdf_watermark, inspect_pdf_bytes, rotate_pdf_bytes
from registry import BY_SLUG, OWNER_NAME
from theme import catat_riwayat, tool_footer, tool_layout



def page_word():
    tool = BY_SLUG["gambar-pdf-ke-word"]
    col_main = tool_layout(tool)
    with col_main:
        LANGS = {
            "Indonesia + Inggris": converter.DEFAULT_LANG,
            "Indonesia": "ind",
            "Inggris": "eng",
        }
        pilihan_bahasa = st.selectbox("Bahasa dokumen", options=list(LANGS.keys()), index=1)
        ext_list = sorted(ext.lstrip(".") for ext in converter.SUPPORTED)
        uploaded = st.file_uploader("Unggah satu file gambar atau PDF", type=ext_list)

        if uploaded is not None and st.button("Proses ke Word", type="primary"):
            with st.spinner("Sedang membaca dan menyusun dokumen Word..."):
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

                    catat_riwayat("Ke Word", nama_hasil)
                    st.balloons()
                    st.success(f"Selesai diubah ({mode}).")
                    st.download_button(
                        label="Unduh Dokumen Word (.docx)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")
    tool_footer(tool)


def page_word_pdf():
    tool = BY_SLUG["word-ke-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file Word (.docx / .doc)", type=["docx", "doc"])
        if uploaded is not None and st.button("Proses ke PDF", type="primary"):
            with st.spinner("Sedang mengubah Word ke PDF..."):
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        tmp_path = Path(tmpdir)
                        src_path = tmp_path / uploaded.name
                        src_path.write_bytes(uploaded.getvalue())
                        pdf_path = converter.convert_word_to_pdf(src_path, tmp_path / "hasil")
                        hasil_bytes = pdf_path.read_bytes()
                        nama_hasil = pdf_path.name

                    catat_riwayat("Word→PDF", nama_hasil)
                    st.balloons()
                    st.success("Selesai diubah ke PDF.")
                    st.download_button(
                        label="Unduh File PDF (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")
    tool_footer(tool)


def page_word_jpg():
    tool = BY_SLUG["word-ke-jpg"]
    col_main = tool_layout(tool)
    with col_main:
        dpi = st.select_slider("Ketajaman gambar (DPI)", options=[150, 200, 300], value=200)
        uploaded = st.file_uploader("Unggah file Word (.docx / .doc)", type=["docx", "doc"])
        if uploaded is not None and st.button("Proses ke JPG", type="primary"):
            with st.spinner("Sedang merender halaman Word ke JPG..."):
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        tmp_path = Path(tmpdir)
                        src_path = tmp_path / uploaded.name
                        src_path.write_bytes(uploaded.getvalue())
                        hasil_bytes, nama_hasil, mime_type = converter.convert_word_to_images(
                            src_path, tmp_path / "hasil", dpi=dpi
                        )

                    catat_riwayat("Word→JPG", nama_hasil)
                    st.balloons()
                    label = (
                        "Unduh Gambar JPG"
                        if mime_type == "image/jpeg"
                        else "Unduh Semua Halaman (.zip)"
                    )
                    st.success("Selesai diubah ke JPG.")
                    if mime_type == "image/jpeg":
                        st.image(hasil_bytes, caption=nama_hasil, use_container_width=True)
                    st.download_button(
                        label=label,
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime=mime_type,
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")
    tool_footer(tool)


def page_pdf_jpg():
    tool = BY_SLUG["pdf-ke-jpg"]
    col_main = tool_layout(tool)
    with col_main:
        dpi = st.select_slider("Ketajaman gambar (DPI)", options=[150, 200, 300], value=200)
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"])
        if uploaded is not None and st.button("Proses ke JPG", type="primary"):
            with st.spinner("Sedang merender halaman PDF ke JPG..."):
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        tmp_path = Path(tmpdir)
                        src_path = tmp_path / uploaded.name
                        src_path.write_bytes(uploaded.getvalue())
                        hasil_bytes, nama_hasil, mime_type = converter.convert_pdf_to_images(
                            src_path, dpi=dpi
                        )

                    catat_riwayat("PDF→JPG", nama_hasil)
                    st.balloons()
                    label = (
                        "Unduh Gambar JPG"
                        if mime_type == "image/jpeg"
                        else "Unduh Semua Halaman (.zip)"
                    )
                    st.success("Selesai diubah ke JPG.")
                    if mime_type == "image/jpeg":
                        st.image(hasil_bytes, caption=nama_hasil, use_container_width=True)
                    st.download_button(
                        label=label,
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime=mime_type,
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")
    tool_footer(tool)


def page_gambar_pdf():
    tool = BY_SLUG["gambar-ke-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        ext_img = sorted(ext.lstrip(".") for ext in converter.IMG_EXT)
        uploaded_list = st.file_uploader(
            "Unggah satu atau beberapa gambar (urutan halaman mengikuti urutan file)",
            type=ext_img,
            accept_multiple_files=True,
        )
        if uploaded_list and st.button("Susun Jadi PDF", type="primary"):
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

                    nama_hasil = f"{nama_awal}.pdf"
                    catat_riwayat("Img→PDF", nama_hasil)
                    st.balloons()
                    st.success(f"Selesai menyusun {len(uploaded_list)} gambar menjadi PDF.")
                    st.download_button(
                        label="Unduh File PDF (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")
    tool_footer(tool)


def page_gabung():
    tool = BY_SLUG["gabung-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded_list = st.file_uploader(
            "Unggah minimal 2 file PDF (digabung sesuai urutan unggah)",
            type=["pdf"],
            accept_multiple_files=True,
        )
        if uploaded_list and st.button("Gabungkan PDF", type="primary"):
            with st.spinner("Sedang menggabungkan file PDF..."):
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        tmp_path = Path(tmpdir)
                        paths = []
                        for idx, uf in enumerate(uploaded_list):
                            p = tmp_path / f"{idx:03d}_{uf.name}"
                            p.write_bytes(uf.getvalue())
                            paths.append(p)
                        hasil_bytes = converter.merge_pdfs(paths)

                    catat_riwayat("Gabung PDF", "pdf_gabungan.pdf")
                    st.balloons()
                    st.success(f"Selesai menggabungkan {len(uploaded_list)} file PDF.")
                    st.download_button(
                        label="Unduh PDF Gabungan (.pdf)",
                        data=hasil_bytes,
                        file_name="pdf_gabungan.pdf",
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal menggabungkan: {e}")
    tool_footer(tool)


def page_pisah():
    tool = BY_SLUG["pisah-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF yang ingin dipisah", type=["pdf"])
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

                    catat_riwayat("Pisah PDF", nama_hasil)
                    st.balloons()
                    label = (
                        "Unduh PDF Hasil Pisah"
                        if mime_type == "application/pdf"
                        else "Unduh Semua Halaman (.zip)"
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
    tool_footer(tool)


def page_putar():
    tool = BY_SLUG["putar-info-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"])
        sudut = st.selectbox("Sudut putar searah jarum jam", options=[90, 180, 270], index=0)
        halaman_target = st.text_input(
            "Halaman yang diputar (kosongkan untuk semua halaman)",
            value="",
            placeholder="Contoh: 1, 3-4",
        )
        if uploaded is not None:
            raw_pdf = uploaded.getvalue()
            jml_hal, ukuran_kertas, sidik_jari = inspect_pdf_bytes(raw_pdf)
            st.info(
                f"Info file: **{jml_hal} halaman** • Ukuran halaman 1: **{ukuran_kertas}** • ID SHA-256: `{sidik_jari}`"
            )
            if st.button("Putar Halaman PDF", type="primary"):
                with st.spinner("Sedang memutar orientasi halaman PDF..."):
                    try:
                        hasil_bytes, jumlah_diputar, total_hal = rotate_pdf_bytes(
                            raw_pdf, sudut, halaman_target
                        )
                        nama_hasil = f"{Path(uploaded.name).stem}_putar.pdf"
                        catat_riwayat("Putar PDF", nama_hasil)
                        st.balloons()
                        st.success(
                            f"Selesai memutar {jumlah_diputar} dari {total_hal} halaman sebesar {sudut}°."
                        )
                        st.download_button(
                            label="Unduh PDF Hasil Putar (.pdf)",
                            data=hasil_bytes,
                            file_name=nama_hasil,
                            mime="application/pdf",
                        )
                    except Exception as e:
                        st.error(f"Gagal memutar PDF: {e}")
    tool_footer(tool)


def page_watermark():
    tool = BY_SLUG["watermark-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF yang ingin diberi watermark", type=["pdf"])
        teks_wm = st.text_input("Teks watermark diagonal", value=f"© {OWNER_NAME}")
        c1, c2 = st.columns(2)
        with c1:
            ukuran_font = st.slider("Ukuran huruf watermark", min_value=14, max_value=44, value=24)
        with c2:
            transparansi = st.slider("Kepekatan watermark", min_value=0.08, max_value=0.45, value=0.20)

        if uploaded is not None and st.button("Pasang Watermark PDF", type="primary"):
            with st.spinner("Sedang menempelkan watermark ke setiap halaman PDF..."):
                try:
                    hasil_bytes = apply_pdf_watermark(
                        uploaded.getvalue(),
                        watermark_text=teks_wm,
                        font_size=ukuran_font,
                        opacity=transparansi,
                    )
                    nama_hasil = f"{Path(uploaded.name).stem}_watermark.pdf"
                    catat_riwayat("Watermark PDF", nama_hasil)
                    st.balloons()
                    st.success(f"Watermark '{teks_wm}' berhasil dipasang di seluruh halaman.")
                    st.download_button(
                        label="Unduh PDF Ber-watermark (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal memasang watermark: {e}")
    tool_footer(tool)


# ---------------------------------------------------------------------------
# Halaman untuk alat baru
# ---------------------------------------------------------------------------
def page_hapus():
    tool = BY_SLUG["hapus-halaman-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"], key="hapus_unggah")
        raw_pdf = None
        total_hal = 0
        if uploaded is not None:
            raw_pdf = uploaded.getvalue()
            try:
                total_hal = pdf_utils.pdf_page_count(raw_pdf)
                st.info(f"PDF ini berisi **{total_hal} halaman**.")
            except Exception as e:
                st.error(f"Gagal membaca PDF: {e}")
        rentang = st.text_input(
            "Halaman yang ingin dihapus", placeholder="Contoh: 2, 4-6", key="hapus_rentang"
        )
        if raw_pdf is not None and total_hal and st.button("Hapus Halaman", type="primary"):
            with st.spinner("Sedang menghapus halaman..."):
                try:
                    hasil_bytes, dihapus, sisa = pdf_utils.delete_pages_bytes(raw_pdf, rentang)
                    nama_hasil = f"{Path(uploaded.name).stem}_dipangkas.pdf"
                    catat_riwayat("Hapus Halaman", nama_hasil)
                    st.balloons()
                    st.success(f"{dihapus} halaman dihapus, tersisa {sisa} halaman.")
                    st.download_button(
                        label="Unduh PDF Hasil (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal menghapus halaman: {e}")
    tool_footer(tool)


def page_nomor():
    tool = BY_SLUG["nomor-halaman-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"], key="nomor_unggah")
        c1, c2 = st.columns(2)
        with c1:
            fmt = st.selectbox("Format nomor", options=list(pdf_utils.NUMBER_FORMATS), index=3)
            mulai = st.number_input("Mulai dari angka", min_value=0, max_value=9999, value=1, step=1)
        with c2:
            posisi = st.selectbox("Posisi nomor", options=list(pdf_utils.NUMBER_POSITIONS), index=0)
            ukuran = st.slider("Ukuran huruf", min_value=8, max_value=20, value=11)
        lewati = st.checkbox("Lewati halaman pertama (cocok untuk sampul)")
        if uploaded is not None and st.button("Tambahkan Nomor Halaman", type="primary"):
            with st.spinner("Sedang menempelkan nomor halaman..."):
                try:
                    hasil_bytes = pdf_utils.add_page_numbers_bytes(
                        uploaded.getvalue(),
                        fmt_label=fmt,
                        position_label=posisi,
                        start=int(mulai),
                        font_size=ukuran,
                        skip_first=lewati,
                    )
                    nama_hasil = f"{Path(uploaded.name).stem}_bernomor.pdf"
                    catat_riwayat("Nomor Halaman", nama_hasil)
                    st.balloons()
                    st.success("Nomor halaman berhasil ditambahkan.")
                    st.download_button(
                        label="Unduh PDF Bernomor (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal menambahkan nomor: {e}")
    tool_footer(tool)


KOMPRES_LEVEL = {
    "Ringan: kualitas tetap tajam": "ringan",
    "Sedang: seimbang (disarankan)": "sedang",
    "Maksimal: ukuran sekecil mungkin": "maksimal",
}


def page_kompres():
    tool = BY_SLUG["kompres-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"], key="kompres_unggah")
        pilihan = st.radio("Tingkat kompresi", options=list(KOMPRES_LEVEL), index=1)
        if uploaded is not None and st.button("Kompres PDF", type="primary"):
            with st.spinner("Sedang memadatkan PDF..."):
                try:
                    raw_pdf = uploaded.getvalue()
                    hasil_bytes = pdf_utils.compress_pdf_bytes(raw_pdf, KOMPRES_LEVEL[pilihan])
                    sebelum, sesudah = len(raw_pdf), len(hasil_bytes)
                    lebih_kecil = sesudah < sebelum
                    if not lebih_kecil:
                        hasil_bytes = raw_pdf
                        sesudah = sebelum
                    hemat = (1 - sesudah / sebelum) * 100 if sebelum else 0
                    nama_hasil = f"{Path(uploaded.name).stem}_kompres.pdf"
                    catat_riwayat("Kompres PDF", nama_hasil)
                    if lebih_kecil:
                        st.balloons()
                        st.success("PDF berhasil diperkecil.")
                    else:
                        st.warning("PDF ini sudah cukup ringkas, jadi file asli dikembalikan agar tidak membesar.")
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Sebelum", pdf_utils.format_size(sebelum))
                    m2.metric("Sesudah", pdf_utils.format_size(sesudah))
                    m3.metric("Hemat", f"{hemat:.0f}%")
                    st.download_button(
                        label="Unduh PDF Hasil (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal mengompres: {e}")
    tool_footer(tool)


def page_password():
    tool = BY_SLUG["kunci-buka-kunci-pdf"]
    col_main = tool_layout(tool)
    with col_main:
        mode = st.radio(
            "Pilih tindakan",
            options=["Kunci dengan password", "Buka kunci PDF"],
            horizontal=True,
        )
        uploaded = st.file_uploader("Unggah file PDF", type=["pdf"], key="password_unggah")
        raw_pdf = uploaded.getvalue() if uploaded is not None else None
        terkunci = None
        if raw_pdf is not None:
            try:
                terkunci = pdf_utils.pdf_is_encrypted(raw_pdf)
                st.info("Status file: **terkunci password**." if terkunci else "Status file: **tanpa password**.")
            except Exception as e:
                st.error(f"Gagal membaca PDF: {e}")

        if mode == "Kunci dengan password":
            pw1 = st.text_input("Password baru", type="password", key="pw_baru")
            pw2 = st.text_input("Ulangi password", type="password", key="pw_ulang")
            col_a, col_b = st.columns(2)
            with col_a:
                izin_cetak = st.checkbox("Izinkan mencetak", value=True)
            with col_b:
                izin_salin = st.checkbox("Izinkan menyalin teks", value=True)
            if raw_pdf is not None and terkunci is False and st.button("Kunci PDF", type="primary"):
                if pw1 != pw2:
                    st.error("Kedua password tidak sama.")
                else:
                    with st.spinner("Sedang mengunci PDF..."):
                        try:
                            hasil_bytes = pdf_utils.protect_pdf_bytes(
                                raw_pdf, pw1, allow_print=izin_cetak, allow_copy=izin_salin
                            )
                            nama_hasil = f"{Path(uploaded.name).stem}_terkunci.pdf"
                            catat_riwayat("Kunci PDF", nama_hasil)
                            st.balloons()
                            st.success("PDF berhasil dikunci. Simpan passwordnya baik-baik.")
                            st.download_button(
                                label="Unduh PDF Terkunci (.pdf)",
                                data=hasil_bytes,
                                file_name=nama_hasil,
                                mime="application/pdf",
                            )
                        except Exception as e:
                            st.error(f"Gagal mengunci PDF: {e}")
            elif raw_pdf is not None and terkunci:
                st.warning("PDF ini sudah terkunci. Pilih 'Buka kunci PDF' bila ingin menghapus passwordnya.")
        else:
            pw = st.text_input("Password PDF", type="password", key="pw_buka")
            if raw_pdf is not None and terkunci is False:
                st.warning("PDF ini tidak memakai password, jadi tidak ada yang perlu dibuka.")
            if raw_pdf is not None and terkunci and st.button("Buka Kunci PDF", type="primary"):
                with st.spinner("Sedang membuka kunci PDF..."):
                    try:
                        hasil_bytes = pdf_utils.unlock_pdf_bytes(raw_pdf, pw)
                        nama_hasil = f"{Path(uploaded.name).stem}_terbuka.pdf"
                        catat_riwayat("Buka Kunci PDF", nama_hasil)
                        st.balloons()
                        st.success("Kunci berhasil dibuka.")
                        st.download_button(
                            label="Unduh PDF Tanpa Password (.pdf)",
                            data=hasil_bytes,
                            file_name=nama_hasil,
                            mime="application/pdf",
                        )
                    except Exception as e:
                        st.error(f"Gagal membuka kunci: {e}")
    tool_footer(tool)


PAGE_FUNCS = {t["slug"]: globals()[t["func"]] for t in registry.TOOL_LIST}
