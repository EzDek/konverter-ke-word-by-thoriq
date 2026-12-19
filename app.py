import importlib
import tempfile
from pathlib import Path

import streamlit as st

import converter

importlib.reload(converter)

st.set_page_config(
    page_title="Ruang Dokumen",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7F6;
        color: #16302B;
    }
    section[data-testid="stSidebar"] {
        background-color: #122B27;
        color: #EEF5F3;
    }
    section[data-testid="stSidebar"] * {
        color: #EEF5F3;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 8px 12px;
        margin-bottom: 6px;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(217, 119, 6, 0.22);
        border-color: #D97706;
    }
    .hero-banner {
        background: linear-gradient(125deg, #0F3D37 0%, #1B5E54 65%, #247266 100%);
        padding: 26px 30px;
        border-radius: 18px;
        color: #FFFFFF;
        margin-bottom: 20px;
        box-shadow: 0 10px 24px rgba(15, 61, 55, 0.14);
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(245, 158, 11, 0.22);
        color: #FDE68A;
        border: 1px solid rgba(253, 230, 138, 0.35);
        font-size: 12px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 999px;
        margin-bottom: 10px;
        letter-spacing: 0.3px;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 700;
        margin: 0 0 6px 0;
        color: #FFFFFF;
    }
    .hero-sub {
        font-size: 14px;
        margin: 0;
        color: #D5EBE6;
    }
    .panel-card {
        background-color: #FFFFFF;
        border: 1px solid #DCE6E3;
        border-radius: 16px;
        padding: 20px 22px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(18, 43, 39, 0.04);
    }
    .panel-title {
        font-size: 16px;
        font-weight: 700;
        color: #0F3D37;
        margin: 0 0 8px 0;
    }
    .step-item {
        font-size: 13px;
        color: #2B4742;
        padding: 7px 0;
        border-bottom: 1px dashed #E2EBE8;
    }
    .step-item:last-child {
        border-bottom: none;
    }
    div.stButton > button[kind="primary"] {
        background-color: #D97706;
        border: none;
        color: #FFFFFF;
        border-radius: 10px;
        font-weight: 600;
        padding: 10px 18px;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #B45309;
    }
    div.stDownloadButton > button {
        background-color: #0F3D37;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        width: 100%;
        padding: 10px 18px;
    }
    div.stDownloadButton > button:hover {
        background-color: #1B5E54;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

TOOLS = {
    "Gambar / PDF ke Word": {
        "badge": "OCR & Tata Letak",
        "desc": "Ubah foto dokumen, PNG, maupun PDF menjadi file Word (.docx) yang bisa diedit.",
        "tips": [
            "PDF berisi teks langsung dikonversi tanpa OCR agar tata letak terjaga.",
            "Gambar dan PDF hasil scan otomatis dibaca memakai Tesseract OCR.",
            "Gunakan foto yang lurus, terang, dan tajam supaya ejaan makin akurat.",
        ],
    },
    "Word ke PDF": {
        "badge": "Dokumen Siap Kirim",
        "desc": "Ekspor file .docx atau .doc menjadi PDF dengan margin dan susunan halaman rapi.",
        "tips": [
            "Cocok untuk mengirim berkas lamaran, laporan, atau surat resmi.",
            "Mendukung file Word format .docx maupun .doc lama.",
            "Hasil langsung tersedia sebagai file PDF siap unduh.",
        ],
    },
    "Word ke JPG": {
        "badge": "Ekspor Visual",
        "desc": "Ubah tiap halaman dokumen Word menjadi gambar JPG beresolusi pilihan.",
        "tips": [
            "Pilih 150 DPI untuk ukuran ringan atau 300 DPI untuk cetakan tajam.",
            "Dokumen 1 halaman langsung diunduh sebagai file .jpg.",
            "Dokumen lebih dari 1 halaman otomatis dikemas dalam satu .zip.",
        ],
    },
    "PDF ke JPG": {
        "badge": "Ekspor Visual",
        "desc": "Render halaman PDF menjadi gambar JPG yang mudah dibagikan lewat chat.",
        "tips": [
            "Atur ketajaman gambar antara 150, 200, atau 300 DPI.",
            "File 1 halaman keluar sebagai .jpg, banyak halaman sebagai .zip.",
            "Teks dan grafik dirender langsung dari halaman PDF asli.",
        ],
    },
    "Gambar ke PDF": {
        "badge": "Susun Berkas",
        "desc": "Satukan satu atau banyak foto JPG/PNG menjadi satu dokumen PDF berurutan.",
        "tips": [
            "Urutan halaman mengikuti urutan file yang kamu pilih.",
            "Mendukung JPG, JPEG, PNG, BMP, TIFF, dan WEBP.",
            "Latar transparan pada PNG otomatis diubah menjadi putih bersih.",
        ],
    },
    "Gabung PDF": {
        "badge": "Kelola Halaman",
        "desc": "Rangkai dua atau lebih file PDF terpisah menjadi satu dokumen utuh.",
        "tips": [
            "Unggah minimal 2 file PDF sesuai urutan yang diinginkan.",
            "Isi halaman asli dipertahankan tanpa proses OCR ulang.",
            "Hasil tersimpan sebagai satu file pdf_gabungan.pdf.",
        ],
    },
    "Pisah PDF": {
        "badge": "Kelola Halaman",
        "desc": "Ambil halaman tertentu saja atau pecah seluruh halaman PDF menjadi file terpisah.",
        "tips": [
            "Gunakan tanda koma dan strip untuk rentang, misalnya: 1-3, 5.",
            "Mode pecah semua halaman menghasilkan arsip .zip berisi PDF satuan.",
            "File asli tidak berubah dan diproses sementara saja.",
        ],
    },
}

with st.sidebar:
    st.markdown("### Ruang Dokumen")
    st.caption("Meja kerja konversi & pengelolaan berkas harian.")
    st.markdown("---")
    fitur = st.radio(
        "Pilih alat",
        options=list(TOOLS.keys()),
        index=0,
    )
    st.markdown("---")
    st.caption("File diproses di folder sementara lalu otomatis dihapus setelah selesai.")

info = TOOLS[fitur]
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-badge">{info["badge"]}</div>
        <div class="hero-title">{fitur}</div>
        <p class="hero-sub">{info["desc"]}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_main, col_info = st.columns([1.65, 1], gap="large")

with col_info:
    tips_html = "".join(f'<div class="step-item">• {t}</div>' for t in info["tips"])
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">Catatan Pemakaian</div>
            {tips_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_main:
    if fitur == "Gambar / PDF ke Word":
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

                    st.success(f"Selesai diubah ({mode}).")
                    st.download_button(
                        label="Unduh Dokumen Word (.docx)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")

    elif fitur == "Word ke PDF":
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

                    st.success("Selesai diubah ke PDF.")
                    st.download_button(
                        label="Unduh File PDF (.pdf)",
                        data=hasil_bytes,
                        file_name=nama_hasil,
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")

    elif fitur == "Word ke JPG":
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

    elif fitur == "PDF ke JPG":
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

    elif fitur == "Gambar ke PDF":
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

                    st.success(f"Selesai menyusun {len(uploaded_list)} gambar menjadi PDF.")
                    st.download_button(
                        label="Unduh File PDF (.pdf)",
                        data=hasil_bytes,
                        file_name=f"{nama_awal}.pdf",
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal mengonversi: {e}")

    elif fitur == "Gabung PDF":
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

                    st.success(f"Selesai menggabungkan {len(uploaded_list)} file PDF.")
                    st.download_button(
                        label="Unduh PDF Gabungan (.pdf)",
                        data=hasil_bytes,
                        file_name="pdf_gabungan.pdf",
                        mime="application/pdf",
                    )
                except Exception as e:
                    st.error(f"Gagal menggabungkan: {e}")

    else:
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
