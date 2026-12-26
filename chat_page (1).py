"""Chatbot melayang gratis: mencocokkan kata kunci dengan daftar alat, tanpa API."""
import re

import streamlit as st

import registry
import theme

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


CSS_CHAT = """
<style>
.stApp [data-testid="stElementContainer"]:has(.chat-css) { display: none; }
.stApp .st-key-chat_melayang {
    position: fixed !important; right: 18px; bottom: 58px; z-index: 10000;
    width: auto !important; animation: none !important; transform: none !important;
}
.stApp .st-key-chat_melayang [data-testid="stElementContainer"] { animation: none !important; transform: none !important; }
.stApp .st-key-chat_melayang button {
    background: linear-gradient(135deg, #4F46E5, #0891B2) !important; color: #FFFFFF !important;
    border: none !important; border-radius: 999px !important; padding: 12px 20px !important;
    box-shadow: 0 10px 24px rgba(0,0,0,.4) !important;
}
.stApp .st-key-chat_melayang button * { color: #FFFFFF !important; }
[data-testid="stPopoverBody"] { width: min(360px, 92vw) !important; }
.stApp .st-key-chat_melayang button::before {
    content: ""; width: 44px; height: 36px; margin-right: 8px; flex-shrink: 0;
    background: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjMwIDAgMTI0IDEwMCI+PGxpbmUgeDE9IjkyIiB5MT0iMTIiIHgyPSI5MiIgeTI9IjI2IiBzdHJva2U9IiNBNUI0RkMiIHN0cm9rZS13aWR0aD0iNCIvPjxjaXJjbGUgY3g9IjkyIiBjeT0iMTAiIHI9IjciIGZpbGw9IiNFQzQ4OTkiLz48cmVjdCB4PSI0NCIgeT0iMjYiIHdpZHRoPSI5NiIgaGVpZ2h0PSI2OCIgcng9IjMwIiBmaWxsPSIjZmZmIiBzdHJva2U9IiMzMTJFODEiIHN0cm9rZS13aWR0aD0iNCIvPjxyZWN0IHg9IjMzIiB5PSI0OCIgd2lkdGg9IjExIiBoZWlnaHQ9IjI0IiByeD0iNSIgZmlsbD0iIzYzNjZGMSIvPjxyZWN0IHg9IjE0MCIgeT0iNDgiIHdpZHRoPSIxMSIgaGVpZ2h0PSIyNCIgcng9IjUiIGZpbGw9IiMwNkI2RDQiLz48cmVjdCB4PSI1NiIgeT0iNDAiIHdpZHRoPSI3MiIgaGVpZ2h0PSIzOCIgcng9IjE2IiBmaWxsPSIjMEYxNzJBIi8+PGNpcmNsZSBjeD0iNzciIGN5PSI1OSIgcj0iNyIgZmlsbD0iIzIyRDNFRSIvPjxjaXJjbGUgY3g9IjEwNyIgY3k9IjU5IiByPSI3IiBmaWxsPSIjMjJEM0VFIi8+PHBhdGggZD0iTTg0IDY5UTkyIDc0IDEwMCA2OSIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjRjQ3MkI2IiBzdHJva2Utd2lkdGg9IjMiLz48L3N2Zz4=") center / contain no-repeat;
    animation: floatSoft 3s ease-in-out infinite;
}
[data-testid="stPopoverBody"] {
    background: linear-gradient(180deg, #0F172A, #1E1B4B) !important;
    border: 1px solid #6366F1 !important; border-radius: 22px !important;
}
.chat-kepala { display: flex; align-items: center; gap: 10px; border-radius: 16px; padding: 4px 12px;
    background: linear-gradient(125deg, #312E81, #4F46E5, #0891B2); }
.chat-kepala svg { width: 92px; height: 80px; flex-shrink: 0; }
.chat-kepala b { color: #FFFFFF; font-size: 15px; }
.chat-kepala small { display: block; color: #BAE6FD; }
[data-testid="stPopoverBody"] [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #4F46E5, #06B6D4) !important; border: none !important;
    color: #FFFFFF !important; border-radius: 12px !important;
}
[data-testid="stPopoverBody"] [data-testid="stColumn"] button {
    background: #1B2440 !important; border: 1px solid #6366F1 !important;
    border-radius: 999px !important; color: #E5E9F5 !important;
}
</style>
<span class="chat-css"></span>
"""

SALAM = {"role": "assistant", "content": "Halo! Mau melakukan apa dengan dokumen Anda?"}


def _tampilkan(pesan):
    avatar = "🤖" if pesan["role"] == "assistant" else "🙂"
    with st.chat_message(pesan["role"], avatar=avatar):
        st.markdown(pesan["content"])
        for slug in pesan.get("alat", []):
            alat = next(t for t in registry.TOOL_LIST if t["slug"] == slug)
            st.page_link(registry.PAGES[slug], label=alat["title"], icon=alat["icon"])


# Kata saran yang tampil sebagai tombol. Silakan ganti sesuai alat Anda.
SARAN = ["Gabung PDF", "Pisah PDF", "Kompres PDF", "PDF ke Word"]


@st.fragment  # hanya bagian chat yang dimuat ulang saat mengirim pesan
def _isi_chat():
    riwayat = st.session_state.setdefault("chat", [])
    robot = " ".join(theme.MODERN_BOT_SVG.split())
    st.markdown(
        f'<div class="chat-kepala">{robot}<div><b>Robot Asisten</b>'
        '<small>Siap bantu cari alat</small></div></div>',
        unsafe_allow_html=True,
    )
    kotak = st.container(height=300)

    with st.form("form_chat", clear_on_submit=True, border=False):
        tanya = st.text_input("Pesan", placeholder="Contoh: gabung PDF", label_visibility="collapsed")
        kirim = st.form_submit_button("Kirim")

    st.caption("Coba tanyakan:")
    kolom = st.columns(2)
    for i, saran in enumerate(SARAN):
        if kolom[i % 2].button(saran, key=f"saran_{i}", use_container_width=True):
            tanya, kirim = saran, True

    if kirim and tanya.strip():
        alat = _cari_alat(tanya)
        jawab = (
            "Alat ini mungkin cocok:"
            if alat
            else "Saya belum menemukan alat yang cocok. Coba kata lain, "
            "misalnya nama format file atau tindakannya."
        )
        riwayat += [
            {"role": "user", "content": tanya},
            {"role": "assistant", "content": jawab, "alat": alat},
        ]

    with kotak:
        for pesan in [SALAM, *riwayat]:
            _tampilkan(pesan)


def chat_mengambang():
    st.markdown(CSS_CHAT, unsafe_allow_html=True)
    with st.container(key="chat_melayang"):
        with st.popover("💬 Chat"):
            _isi_chat()
