"""Chatbot melayang: obrolan lewat Gemini, dengan cadangan pencocokan kata kunci."""
import os
import random
import re
import time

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
@keyframes balonMuncul { from { opacity: 0; transform: translateY(10px) scale(.96); } to { opacity: 1; transform: none; } }
[data-testid="stPopoverBody"] [class*="st-key-pesan_"] [data-testid="stChatMessage"] {
    width: fit-content; max-width: 92%; padding: 10px 14px; margin-bottom: 2px;
    background: #232E52 !important; border-radius: 4px 20px 20px 20px; animation: balonMuncul .3s ease both;
}
[data-testid="stPopoverBody"] [class*="st-key-pesan_user"] [data-testid="stChatMessage"] {
    margin-left: auto; flex-direction: row-reverse;
    background: linear-gradient(135deg, #4F46E5, #0891B2) !important; border-radius: 20px 4px 20px 20px;
}
[data-testid="stPopoverBody"] [data-testid="stForm"] [data-baseweb="input"],
[data-testid="stPopoverBody"] [data-testid="stForm"] [data-baseweb="base-input"] {
    border-radius: 999px !important; background: #151C30 !important;
}
[data-testid="stPopoverBody"] button { transition: transform .15s ease; }
[data-testid="stPopoverBody"] button:hover { transform: translateY(-2px) scale(1.03); }
[data-testid="stPopoverBody"] [data-testid="stFormSubmitButton"] button { border-radius: 999px !important; }
@keyframes jendelaMuncul { from { opacity: 0; transform: translateY(18px) scale(.94); } to { opacity: 1; transform: none; } }
[data-testid="stPopoverBody"] > div { animation: jendelaMuncul .35s cubic-bezier(.22,1,.36,1) both; }
[data-testid="stPopoverBody"] [class*="st-key-pesan_"] [data-testid="stChatMessage"] {
    animation: balonMuncul .45s cubic-bezier(.22,1,.36,1) both; border: none !important;
    box-shadow: 0 4px 14px rgba(0,0,0,.25);
}
[data-testid="stPopoverBody"] [data-testid="stForm"] + div, [data-testid="stPopoverBody"] * { scroll-behavior: smooth; }
[data-testid="stPopoverBody"] [data-testid="stElementContainer"] { opacity: 1 !important; transition: none !important; }
.mengetik { display: inline-flex; gap: 5px; padding: 12px 16px; background: #232E52; border-radius: 4px 20px 20px 20px; }
.mengetik i { width: 8px; height: 8px; border-radius: 50%; background: #67E8F9; animation: titik 1.1s ease-in-out infinite; }
.mengetik i:nth-child(2) { animation-delay: .15s; }
.mengetik i:nth-child(3) { animation-delay: .3s; }
@keyframes titik { 0%,60%,100% { transform: translateY(0); opacity: .4; } 30% { transform: translateY(-6px); opacity: 1; } }
</style>
<span class="chat-css"></span>
"""

SALAM = {"role": "assistant", "content": "Halo! Mau melakukan apa dengan dokumen Anda?"}


# Obrolan ringan: (kata pemicu, pilihan jawaban). Tambahkan sesuka Anda.
OBROLAN = [
    (r"apa kabar|gimana kabar", ["Baik, baterai robot saya penuh! Ada dokumen yang mau diurus?"]),
    (r"siapa (kamu|anda)|kamu siapa|namamu", ["Saya Robot Asisten, tugasnya mencarikan alat dokumen yang pas."]),
    (r"(terima ?)?kasih|makasih|thanks", ["Sama-sama! 😊", "Dengan senang hati!"]),
    (r"selamat (pagi|siang|sore|malam)", ["Selamat juga! Mau mengerjakan dokumen apa?"]),
    (r"ha+lo+|ha+i+|hello|hei|assalamualaikum", ["Halo! Ada yang bisa saya bantu?", "Hai! Mau diapakan dokumennya?"]),
    (r"bisa apa|bantuan|tolong|bantu", ["Sebutkan yang ingin dilakukan, misalnya \"gabung PDF\", nanti saya tunjukkan alatnya."]),
    (r"bye|dadah|sampai jumpa", ["Sampai jumpa! 👋"]),
]


def _balas(tanya):
    alat = _cari_alat(tanya)
    if alat:
        return "Alat ini mungkin cocok:", alat
    for pola, jawaban in OBROLAN:
        if re.search(rf"\b(?:{pola})\b", tanya.lower()):
            return random.choice(jawaban), []
    return (
        "Saya belum paham. Coba sebutkan format file atau tindakannya, "
        "misalnya \"kompres PDF\".",
        [],
    )


MODEL_AI = "gemini-3.5-flash-lite"


def _kunci_ai():
    try:
        kunci = st.secrets.get("GEMINI_API_KEY")
    except FileNotFoundError:
        kunci = None
    return kunci or os.environ.get("GEMINI_API_KEY")


def _tanya_ai(tanya, riwayat):
    """Jawaban dari Gemini. None jika belum ada kunci atau layanan gagal."""
    kunci = _kunci_ai()
    if not kunci:
        return None
    daftar = ", ".join(t["title"] for t in registry.TOOL_LIST)
    instruksi = (
        "Kamu Robot Asisten yang ramah di aplikasi dokumen. Mengobrollah secara alami "
        "dalam bahasa pengguna, boleh tentang topik apa saja, jawab ringkas. "
        "Kamu tidak bisa membuka file. Alat yang tersedia di aplikasi: " + daftar
    )
    isi = [
        {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
        for m in riwayat[-12:]
    ]
    isi.append({"role": "user", "parts": [{"text": tanya}]})
    try:
        from google import genai

        klien = genai.Client(api_key=kunci)
        hasil = klien.models.generate_content(
            model=MODEL_AI, contents=isi, config={"system_instruction": instruksi}
        )
        return hasil.text
    except Exception as galat:  # kuota habis, jaringan, atau pustaka belum terpasang
        print("Gemini gagal:", galat)
        return None


def _ketik(teks):
    """Memunculkan jawaban sedikit demi sedikit, total paling lama sekitar 2 detik."""
    potongan = re.split(r"(?<=\s)", teks)
    jeda = min(0.04, 2 / max(len(potongan), 1))
    for kata in potongan:
        yield kata
        time.sleep(jeda)


def _tampilkan(pesan, nomor):
    avatar = "🤖" if pesan["role"] == "assistant" else "🙂"
    bungkus = st.container(key=f"pesan_{pesan['role']}_{nomor}")
    with bungkus, st.chat_message(pesan["role"], avatar=avatar):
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
        '<small>Jangan tulis data rahasia</small></div></div>',
        unsafe_allow_html=True,
    )
    try:
        kotak = st.container(height=300, autoscroll=True)  # selalu gulir ke pesan terbaru
    except TypeError:  # Streamlit versi lama belum punya autoscroll
        kotak = st.container(height=300)

    with st.form("form_chat", clear_on_submit=True, border=False):
        ketik, tombol = st.columns([5, 1], vertical_alignment="center")
        tanya = ketik.text_input("Pesan", placeholder="Tulis pesan...", label_visibility="collapsed")
        kirim = tombol.form_submit_button("➤")

    st.caption("Atau pilih salah satu 👇")
    kolom = st.columns(2)
    for i, saran in enumerate(SARAN):
        if kolom[i % 2].button(saran, key=f"saran_{i}", use_container_width=True):
            tanya, kirim = saran, True

    baru = bool(kirim and tanya.strip())
    with kotak:
        for nomor, pesan in enumerate([SALAM, *riwayat]):
            _tampilkan(pesan, nomor)
        if not baru:
            return

        nomor = len(riwayat) + 1
        _tampilkan({"role": "user", "content": tanya}, nomor)  # langsung tampil
        tempat = st.empty()
        with tempat.container():
            st.markdown('<div class="mengetik"><i></i><i></i><i></i></div>', unsafe_allow_html=True)
        jawab, alat = _balas(tanya)
        dari_ai = _tanya_ai(tanya, riwayat)
        if not dari_ai:
            time.sleep(0.6)  # jeda singkat agar terasa alami
        jawab = dari_ai or jawab

        with tempat.container(), st.container(key=f"pesan_assistant_{nomor + 1}"):
            with st.chat_message("assistant", avatar="🤖"):
                st.write_stream(_ketik(jawab))
                for slug in alat:
                    info = next(t for t in registry.TOOL_LIST if t["slug"] == slug)
                    st.page_link(registry.PAGES[slug], label=info["title"], icon=info["icon"])

    riwayat += [
        {"role": "user", "content": tanya},
        {"role": "assistant", "content": jawab, "alat": alat},
    ]


def chat_mengambang():
    st.markdown(CSS_CHAT, unsafe_allow_html=True)
    with st.container(key="chat_melayang"):
        with st.popover("💬 Chat"):
            _isi_chat()
