"""Halaman chatbot gratis: mencocokkan kata kunci dengan daftar alat, tanpa API."""
import re

import streamlit as st

import registry

# Kata yang dipakai pengguna -> kata yang ada di nama alat. Tambahkan sesuai alat Anda.
SINONIM = {
    "menggabungkan": "gabung", "satukan": "gabung", "merge": "gabung",
    "memisahkan": "pisah", "split": "pisah", "potong": "pisah",
    "mengecilkan": "kompres", "kecilkan": "kompres", "compress": "kompres",
    "ubah": "konversi", "mengubah": "konversi", "convert": "konversi",
    "foto": "gambar", "jpg": "gambar", "docx": "word", "xlsx": "excel",
}


def _kata(teks):
    hasil = re.findall(r"[a-z0-9]+", teks.lower())
    return {SINONIM.get(k, k) for k in hasil}


def _cari_alat(tanya, maks=3):
    indeks = {
        t["slug"]: _kata(f"{t['title']} {t['slug']} {t.get('desc', '')}")
        for t in registry.TOOL_LIST
    }
    dicari = _kata(tanya) - {"ke", "dan", "di", "dari", "yang", "file", "berkas"}
    skor = {}
    for kata in dicari:
        cocok = [slug for slug, isi in indeks.items() if kata in isi]
        for slug in cocok:  # kata yang jarang (mis. "gabung") bernilai lebih tinggi
            skor[slug] = skor.get(slug, 0) + 1 / len(cocok)
    if not skor:
        return []
    batas = max(skor.values()) / 2
    urut = sorted(skor, key=skor.get, reverse=True)
    return [s for s in urut if skor[s] >= batas][:maks]


def _tampilkan(pesan):
    with st.chat_message(pesan["role"]):
        st.markdown(pesan["content"])
        for slug in pesan.get("alat", []):
            alat = next(t for t in registry.TOOL_LIST if t["slug"] == slug)
            st.page_link(registry.PAGES[slug], label=alat["title"], icon=alat["icon"])


def page_chat():
    st.title("💬 Asisten")
    st.caption("Tulis apa yang ingin Anda lakukan, lalu saya tunjukkan alatnya.")

    riwayat = st.session_state.setdefault("chat", [])
    if riwayat and st.button("Hapus percakapan"):
        riwayat.clear()

    tanya = st.chat_input("Contoh: gabung PDF")
    if tanya:
        alat = _cari_alat(tanya)
        jawab = (
            "Alat ini mungkin cocok:"
            if alat
            else "Saya belum menemukan alat yang cocok. Coba kata lain, "
            "misalnya nama format file atau tindakannya, atau lihat daftar di sidebar."
        )
        riwayat += [
            {"role": "user", "content": tanya},
            {"role": "assistant", "content": jawab, "alat": alat},
        ]

    for pesan in riwayat:
        _tampilkan(pesan)
