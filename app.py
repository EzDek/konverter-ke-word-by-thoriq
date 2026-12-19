import tempfile
from pathlib import Path

import streamlit as st

from converter import DEFAULT_LANG, SUPPORTED, convert_file

st.set_page_config(page_title="Konverter ke Word By Thoriq Firdaus", layout="centered")
st.title("Konverter ke Word By Thoriq Firdaus")
st.caption("Ubah JPG, PNG, dan PDF menjadi dokumen Word (.docx)")

LANGS = {
    "Indonesia + Inggris": DEFAULT_LANG,
    "Indonesia": "ind",
    "Inggris": "eng",
}

pilihan_bahasa = st.selectbox("Bahasa dokumen", options=list(LANGS.keys()), index=0)
ext_list = sorted(ext.lstrip(".") for ext in SUPPORTED)

uploaded = st.file_uploader(
    "Pilih satu file (gambar atau PDF)",
    type=ext_list,
)

if uploaded is not None and st.button("Ubah ke Word", type="primary"):
    with st.spinner("Sedang memproses, mohon tunggu..."):
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_path = Path(tmpdir)
                src_path = tmp_path / uploaded.name
                src_path.write_bytes(uploaded.getvalue())

                out_dir = tmp_path / "hasil"
                out_path, mode = convert_file(
                    src_path,
                    out_dir=out_dir,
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
