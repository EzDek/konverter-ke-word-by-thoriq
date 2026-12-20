import importlib
import tempfile
from pathlib import Path

import streamlit as st

import converter

importlib.reload(converter)

st.set_page_config(
    page_title="Ruang Dokumen",
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="expanded",
)

CAT_LIBRARIAN_SVG = """
<svg class="cat-svg" viewBox="0 0 180 165" width="146" height="134" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Karakter Kucing Pustakawan">
  <defs>
    <linearGradient id="catFur" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFE3B3"/>
      <stop offset="100%" stop-color="#F6B26B"/>
    </linearGradient>
    <linearGradient id="scarfGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0D9488"/>
      <stop offset="100%" stop-color="#0F3D37"/>
    </linearGradient>
  </defs>
  <ellipse cx="90" cy="150" rx="44" ry="8" fill="rgba(15, 23, 42, 0.24)" class="shadow-anim"/>
  <g class="star-spin st-a">
    <path d="M22 30 L25 38 L33 41 L25 44 L22 52 L19 44 L11 41 L19 38 Z" fill="#FDE68A"/>
  </g>
  <g class="star-spin st-b">
    <path d="M156 26 L159 33 L166 36 L159 39 L156 46 L153 39 L146 36 L153 33 Z" fill="#99F6E4"/>
  </g>
  <g class="cat-tail">
    <path d="M126 124 Q158 118 156 88 Q154 74 144 78" fill="none" stroke="#E69138" stroke-width="11" stroke-linecap="round"/>
  </g>
  <g class="cat-float">
    <path d="M52 54 L44 22 L76 42 Z" fill="url(#catFur)" stroke="#0F3D37" stroke-width="3.8" stroke-linejoin="round"/>
    <path d="M54 47 L49 29 L68 41 Z" fill="#FCA5A5"/>
    <path d="M128 54 L136 22 L104 42 Z" fill="url(#catFur)" stroke="#0F3D37" stroke-width="3.8" stroke-linejoin="round"/>
    <path d="M126 47 L131 29 L112 41 Z" fill="#FCA5A5"/>
    <rect x="52" y="96" width="76" height="44" rx="22" fill="url(#catFur)" stroke="#0F3D37" stroke-width="3.8"/>
    <rect x="50" y="94" width="80" height="16" rx="8" fill="url(#scarfGrad)" stroke="#0F3D37" stroke-width="3"/>
    <path d="M110 108 L120 128 L104 126 Z" fill="#0D9488" stroke="#0F3D37" stroke-width="2.8" stroke-linejoin="round"/>
    <ellipse cx="90" cy="70" rx="42" ry="34" fill="url(#catFur)" stroke="#0F3D37" stroke-width="3.8"/>
    <g class="cat-blink">
      <circle cx="73" cy="68" r="10.5" fill="#FFFFFF" stroke="#0F3D37" stroke-width="3"/>
      <circle cx="107" cy="68" r="10.5" fill="#FFFFFF" stroke="#0F3D37" stroke-width="3"/>
      <line x1="83.5" y1="68" x2="96.5" y2="68" stroke="#0F3D37" stroke-width="3"/>
      <circle cx="74" cy="68" r="4.6" fill="#0F3D37"/>
      <circle cx="72.3" cy="66" r="1.6" fill="#FFFFFF"/>
      <circle cx="108" cy="68" r="4.6" fill="#0F3D37"/>
      <circle cx="106.3" cy="66" r="1.6" fill="#FFFFFF"/>
    </g>
    <ellipse cx="58" cy="80" rx="6" ry="3.4" fill="#F87171" opacity="0.65"/>
    <ellipse cx="122" cy="80" rx="6" ry="3.4" fill="#F87171" opacity="0.65"/>
    <path d="M86 78 L94 78 L90 83 Z" fill="#E11D48"/>
    <path d="M82 86 Q86 91 90 86 Q94 91 98 86" fill="none" stroke="#0F3D37" stroke-width="2.8" stroke-linecap="round"/>
    <g class="paw-wave">
      <rect x="28" y="88" width="26" height="32" rx="4" fill="#FFFFFF" stroke="#0F3D37" stroke-width="2.8"/>
      <line x1="33" y1="97" x2="49" y2="97" stroke="#0D9488" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="33" y1="104" x2="46" y2="104" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="33" y1="111" x2="48" y2="111" stroke="#94A3B8" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="52" cy="112" r="8" fill="#FFE3B3" stroke="#0F3D37" stroke-width="3"/>
    </g>
  </g>
</svg>
"""

OWL_SIDEBAR_SVG = """
<svg class="owl-bob" viewBox="0 0 64 64" width="48" height="48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="32" cy="34" r="22" fill="#FEF3C7" stroke="#0D9488" stroke-width="3"/>
  <path d="M16 19 L22 10 L28 16 Z" fill="#F59E0B" stroke="#0F3D37" stroke-width="2.2"/>
  <path d="M48 19 L42 10 L36 16 Z" fill="#F59E0B" stroke="#0F3D37" stroke-width="2.2"/>
  <circle cx="24" cy="31" r="7" fill="#FFFFFF" stroke="#0F3D37" stroke-width="2.5"/>
  <circle cx="40" cy="31" r="7" fill="#FFFFFF" stroke="#0F3D37" stroke-width="2.5"/>
  <circle cx="24" cy="31" r="3" fill="#0F3D37"/>
  <circle cx="40" cy="31" r="3" fill="#0F3D37"/>
  <path d="M29 38 L35 38 L32 44 Z" fill="#EA580C"/>
</svg>
"""

PIPELINE_SVG = """
<div class="pipeline-strip">
  <div class="pipe-node">📄<span>Berkas Masuk</span></div>
  <div class="pipe-track"><div class="pipe-runner"></div></div>
  <div class="pipe-node pipe-mid">⚙️<span>Mesin Konversi</span></div>
  <div class="pipe-track"><div class="pipe-runner delay-runner"></div></div>
  <div class="pipe-node">✅<span>Siap Unduh</span></div>
</div>
"""

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
    }
    @keyframes catFloat {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
    }
    @keyframes shadowScale {
        0%, 100% { transform: scaleX(1); opacity: 0.24; }
        50% { transform: scaleX(0.84); opacity: 0.13; }
    }
    @keyframes tailWag {
        0%, 100% { transform: rotate(-6deg); }
        50% { transform: rotate(12deg); }
    }
    @keyframes pawBounce {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(-10deg); }
    }
    @keyframes blinkAnim {
        0%, 91%, 100% { transform: scaleY(1); }
        95% { transform: scaleY(0.12); }
    }
    @keyframes spinTwinkle {
        0%, 100% { transform: scale(0.75) rotate(0deg); opacity: 0.45; }
        50% { transform: scale(1.2) rotate(35deg); opacity: 1; }
    }
    @keyframes slidePacket {
        0% { left: 0%; opacity: 0.2; }
        20% { opacity: 1; }
        80% { opacity: 1; }
        100% { left: calc(100% - 14px); opacity: 0.2; }
    }
    @keyframes tickerMove {
        0% { transform: translateX(0%); }
        100% { transform: translateX(-50%); }
    }
    @keyframes bgFlow {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .cat-float {
        transform-origin: 90px 85px;
        animation: catFloat 3s ease-in-out infinite;
    }
    .shadow-anim {
        transform-origin: 90px 150px;
        animation: shadowScale 3s ease-in-out infinite;
    }
    .cat-tail {
        transform-origin: 126px 124px;
        animation: tailWag 2.1s ease-in-out infinite;
    }
    .paw-wave {
        transform-origin: 52px 112px;
        animation: pawBounce 2.2s ease-in-out infinite;
    }
    .cat-blink {
        transform-origin: 90px 68px;
        animation: blinkAnim 4.1s ease-in-out infinite;
    }
    .star-spin.st-a {
        transform-origin: 22px 41px;
        animation: spinTwinkle 2.5s ease-in-out infinite;
    }
    .star-spin.st-b {
        transform-origin: 156px 36px;
        animation: spinTwinkle 2.5s ease-in-out 1.1s infinite;
    }
    .owl-bob {
        animation: catFloat 2.8s ease-in-out infinite;
        flex-shrink: 0;
    }
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"] {
        background:
            radial-gradient(circle at 12% 10%, rgba(245, 158, 11, 0.14), transparent 34%),
            radial-gradient(circle at 88% 14%, rgba(13, 148, 136, 0.16), transparent 36%),
            radial-gradient(circle at 80% 88%, rgba(37, 99, 235, 0.10), transparent 34%),
            #F3F7F6 !important;
        color: #16302B !important;
    }
    [data-testid="stMain"] label,
    [data-testid="stMain"] p,
    [data-testid="stMain"] span,
    [data-testid="stMain"] div[data-testid="stMarkdownContainer"] * {
        color: #16302B;
    }
    [data-testid="stMain"] [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #16302B !important;
        border: 1.5px solid #B7CCC5 !important;
        border-radius: 12px !important;
    }
    [data-testid="stMain"] [data-baseweb="select"] span,
    [data-testid="stMain"] [data-baseweb="select"] input {
        color: #16302B !important;
        -webkit-text-fill-color: #16302B !important;
    }
    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea {
        background-color: #FFFFFF !important;
        color: #16302B !important;
        -webkit-text-fill-color: #16302B !important;
        border: 1.5px solid #B7CCC5 !important;
        border-radius: 12px !important;
    }
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(135deg, #FFFFFF 0%, #F0FAF7 100%) !important;
        border: 2px dashed #14B8A6 !important;
        border-radius: 16px !important;
        padding: 18px !important;
        color: #16302B !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(13, 148, 136, 0.16);
    }
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] * {
        color: #16302B !important;
    }
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(135deg, #0F3D37 0%, #0D9488 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] button * {
        color: #FFFFFF !important;
    }
    [data-testid="stMain"] [data-testid="stFileUploaderFile"] * {
        color: #16302B !important;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E2623 0%, #143A35 60%, #1B4942 100%) !important;
        color: #EEF5F3 !important;
    }
    section[data-testid="stSidebar"] * {
        color: #EEF5F3 !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background-color: rgba(255, 255, 255, 0.07) !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 12px;
        padding: 9px 12px;
        margin-bottom: 6px;
        transition: transform 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(245, 158, 11, 0.25) !important;
        border-color: #F59E0B !important;
        transform: translateX(4px);
    }
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="collapsedControl"] button {
        background-color: #122B27 !important;
        color: #FFFFFF !important;
    }
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 14px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .sidebar-brand-title {
        font-size: 17px;
        font-weight: 800;
        color: #FFFFFF !important;
        margin: 0 0 2px 0;
    }
    .sidebar-brand-sub {
        font-size: 11.5px;
        color: #CDE6DF !important;
        margin: 0;
    }
    .ticker-box {
        overflow: hidden;
        white-space: nowrap;
        background: #0F3D37 !important;
        color: #FEF3C7 !important;
        border-radius: 12px;
        padding: 7px 0;
        margin-bottom: 14px;
        border: 1px solid rgba(254, 243, 199, 0.22);
    }
    .ticker-track {
        display: inline-block;
        padding-left: 14px;
        font-size: 12px;
        font-weight: 700;
        color: #FEF3C7 !important;
        animation: tickerMove 20s linear infinite;
    }
    .hero-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        flex-wrap: wrap;
        background: linear-gradient(120deg, #0F3D37, #0D6E63, #D97706, #0F3D37) !important;
        background-size: 240% 240% !important;
        animation: bgFlow 10s ease infinite;
        padding: 22px 28px;
        border-radius: 20px;
        color: #FFFFFF !important;
        margin-bottom: 14px;
        box-shadow: 0 12px 28px rgba(15, 61, 55, 0.18);
    }
    .hero-text {
        flex: 1 1 300px;
    }
    .hero-mascot-wrap {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .speech-bubble {
        background: #FFFFFF !important;
        color: #0F3D37 !important;
        font-size: 12.5px;
        font-weight: 700;
        padding: 10px 14px;
        border-radius: 14px;
        max-width: 195px;
        line-height: 1.35;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.16);
        animation: catFloat 3.4s ease-in-out 0.4s infinite;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.18) !important;
        color: #FEF3C7 !important;
        border: 1px solid rgba(254, 243, 199, 0.45);
        font-size: 12px;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .hero-title {
        font-size: 29px;
        font-weight: 800;
        margin: 0 0 6px 0;
        color: #FFFFFF !important;
    }
    .hero-sub {
        font-size: 14px;
        margin: 0 0 12px 0;
        color: #ECFDF5 !important;
    }
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    .format-chip {
        background: rgba(15, 23, 42, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #FFFFFF !important;
        font-size: 11px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
    }
    .pipeline-strip {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: #FFFFFF !important;
        border: 1px solid #D5E4DF;
        border-radius: 14px;
        padding: 10px 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(18, 43, 39, 0.04);
    }
    .pipe-node {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12.5px;
        font-weight: 700;
        color: #0F3D37 !important;
        white-space: nowrap;
    }
    .pipe-track {
        flex: 1;
        height: 4px;
        background: #E2ECE8;
        border-radius: 999px;
        position: relative;
        overflow: hidden;
    }
    .pipe-runner {
        position: absolute;
        top: -4px;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #D97706;
        box-shadow: 0 0 8px rgba(217, 119, 6, 0.7);
        animation: slidePacket 2.2s ease-in-out infinite;
    }
    .pipe-runner.delay-runner {
        background: #0D9488;
        box-shadow: 0 0 8px rgba(13, 148, 136, 0.7);
        animation-delay: 1.1s;
    }
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 16px;
    }
    .kpi-card {
        background: #FFFFFF !important;
        border: 1px solid #D5E4DF;
        border-top: 4px solid var(--accent, #0D9488);
        border-radius: 14px;
        padding: 12px 16px;
        box-shadow: 0 4px 12px rgba(18, 43, 39, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 20px rgba(18, 43, 39, 0.10);
    }
    .kpi-label {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        color: #4D6B65 !important;
        margin-bottom: 3px;
    }
    .kpi-value {
        font-size: 16px;
        font-weight: 800;
        color: #0F3D37 !important;
    }
    .dock-title {
        font-size: 13px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #0F3D37 !important;
        margin: 4px 0 8px 0;
    }
    .panel-card {
        background-color: #FFFFFF !important;
        border: 1px solid #D5E4DF;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 6px 16px rgba(18, 43, 39, 0.05);
    }
    .panel-title {
        font-size: 16px;
        font-weight: 800;
        color: #0F3D37 !important;
        margin: 0 0 10px 0;
    }
    .step-item {
        font-size: 13px;
        color: #24403B !important;
        padding: 8px 10px;
        margin-bottom: 7px;
        background: #F4FAF8 !important;
        border-left: 3px solid #0D9488;
        border-radius: 8px;
    }
    .history-item {
        font-size: 12px;
        color: #24403B !important;
        padding: 7px 10px;
        margin-bottom: 6px;
        background: #FFFBEB !important;
        border-left: 3px solid #D97706;
        border-radius: 8px;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #D97706 0%, #EA580C 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 18px !important;
        box-shadow: 0 6px 14px rgba(217, 119, 6, 0.25) !important;
        transition: transform 0.16s ease !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
    }
    div.stButton > button[kind="primary"] * {
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        border: 1.5px solid #C2D6D0 !important;
        color: #0F3D37 !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        padding: 7px 8px !important;
        transition: transform 0.16s ease, background-color 0.16s ease !important;
    }
    div.stButton > button[kind="secondary"] * {
        color: #0F3D37 !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #E6F4F1 !important;
        border-color: #0D9488 !important;
        transform: translateY(-2px);
    }
    div.stDownloadButton > button {
        background: linear-gradient(135deg, #0F3D37 0%, #0D9488 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        width: 100%;
        padding: 11px 18px !important;
    }
    div.stDownloadButton > button * {
        color: #FFFFFF !important;
    }
    ul[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
    }
    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li * {
        background-color: #FFFFFF !important;
        color: #16302B !important;
    }
    ul[data-baseweb="menu"] li:hover,
    ul[data-baseweb="menu"] li:hover * {
        background-color: #E6EFEC !important;
        color: #0F3D37 !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

TOOLS = {
    "Gambar / PDF ke Word": {
        "short": "📝 Ke Word",
        "badge": "OCR & Tata Letak",
        "desc": "Ubah foto dokumen, PNG, maupun PDF menjadi file Word (.docx) yang bisa diedit.",
        "bubble": "Meow! Taruh foto atau PDF di sini, aku salinkan ke Word!",
        "formats": ["JPG", "PNG", "WEBP", "TIFF", "PDF"],
        "output": ".DOCX",
        "engine": "Tesseract / pdf2docx",
        "tips": [
            "PDF berisi teks langsung dikonversi tanpa OCR agar tata letak terjaga.",
            "Gambar dan PDF hasil scan otomatis dibaca memakai Tesseract OCR.",
            "Gunakan foto yang lurus, terang, dan tajam supaya ejaan makin akurat.",
        ],
    },
    "Word ke PDF": {
        "short": "📕 Word→PDF",
        "badge": "Dokumen Siap Kirim",
        "desc": "Ekspor file .docx atau .doc menjadi PDF dengan margin dan susunan halaman rapi.",
        "bubble": "Biar aku rapikan file Word kamu jadi PDF siap kirim!",
        "formats": ["DOCX", "DOC"],
        "output": ".PDF",
        "engine": "LibreOffice Headless",
        "tips": [
            "Cocok untuk mengirim berkas lamaran, laporan, atau surat resmi.",
            "Mendukung file Word format .docx maupun .doc lama.",
            "Hasil langsung tersedia sebagai file PDF siap unduh.",
        ],
    },
    "Word ke JPG": {
        "short": "🖼️ Word→JPG",
        "badge": "Ekspor Visual",
        "desc": "Ubah tiap halaman dokumen Word menjadi gambar JPG beresolusi pilihan.",
        "bubble": "Pilih DPI favoritmu, tiap halaman langsung jadi JPG!",
        "formats": ["DOCX", "DOC"],
        "output": ".JPG / .ZIP",
        "engine": "LibreOffice + PyMuPDF",
        "tips": [
            "Pilih 150 DPI untuk ukuran ringan atau 300 DPI untuk cetakan tajam.",
            "Dokumen 1 halaman langsung diunduh sebagai file .jpg.",
            "Dokumen lebih dari 1 halaman otomatis dikemas dalam satu .zip.",
        ],
    },
    "PDF ke JPG": {
        "short": "📸 PDF→JPG",
        "badge": "Ekspor Visual",
        "desc": "Render halaman PDF menjadi gambar JPG yang mudah dibagikan lewat chat.",
        "bubble": "Mau kirim halaman PDF lewat chat? Ubah ke JPG di sini!",
        "formats": ["PDF"],
        "output": ".JPG / .ZIP",
        "engine": "PyMuPDF",
        "tips": [
            "Atur ketajaman gambar antara 150, 200, atau 300 DPI.",
            "File 1 halaman keluar sebagai .jpg, banyak halaman sebagai .zip.",
            "Teks dan grafik dirender langsung dari halaman PDF asli.",
        ],
    },
    "Gambar ke PDF": {
        "short": "📚 Img→PDF",
        "badge": "Susun Berkas",
        "desc": "Satukan satu atau banyak foto JPG/PNG menjadi satu dokumen PDF berurutan.",
        "bubble": "Pilih beberapa foto sekaligus, aku ikat jadi satu PDF!",
        "formats": ["JPG", "PNG", "BMP", "WEBP"],
        "output": ".PDF",
        "engine": "Pillow PDF",
        "tips": [
            "Urutan halaman mengikuti urutan file yang kamu pilih.",
            "Mendukung JPG, JPEG, PNG, BMP, TIFF, dan WEBP.",
            "Latar transparan pada PNG otomatis diubah menjadi putih bersih.",
        ],
    },
    "Gabung PDF": {
        "short": "🔗 Gabung",
        "badge": "Kelola Halaman",
        "desc": "Rangkai dua atau lebih file PDF terpisah menjadi satu dokumen utuh.",
        "bubble": "Masukkan 2 PDF atau lebih, langsung menyatu rapi!",
        "formats": ["PDF × 2+"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            "Unggah minimal 2 file PDF sesuai urutan yang diinginkan.",
            "Isi halaman asli dipertahankan tanpa proses OCR ulang.",
            "Hasil tersimpan sebagai satu file pdf_gabungan.pdf.",
        ],
    },
    "Pisah PDF": {
        "short": "✂️ Pisah",
        "badge": "Kelola Halaman",
        "desc": "Ambil halaman tertentu saja atau pecah seluruh halaman PDF menjadi file terpisah.",
        "bubble": "Sebutkan nomor halamannya, sisanya aku pisahkan!",
        "formats": ["PDF"],
        "output": ".PDF / .ZIP",
        "engine": "PyMuPDF",
        "tips": [
            "Gunakan tanda koma dan strip untuk rentang, misalnya: 1-3, 5.",
            "Mode pecah semua halaman menghasilkan arsip .zip berisi PDF satuan.",
            "File asli tidak berubah dan diproses sementara saja.",
        ],
    },
}

TOOL_NAMES = list(TOOLS.keys())

if "active_tool" not in st.session_state:
    st.session_state["active_tool"] = TOOL_NAMES[0]
if "riwayat" not in st.session_state:
    st.session_state["riwayat"] = []


def catat_riwayat(alat, nama_file):
    st.session_state["riwayat"].insert(0, f"{alat} — {nama_file}")
    st.session_state["riwayat"] = st.session_state["riwayat"][:5]


with st.sidebar:
    st.markdown(
        f"""
        <div class="sidebar-brand">
            {OWL_SIDEBAR_SVG}
            <div>
                <div class="sidebar-brand-title">Ruang Dokumen</div>
                <p class="sidebar-brand-sub">Kucing & burung hantu siap bantu</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    pilihan_sidebar = st.radio(
        "Daftar alat",
        options=TOOL_NAMES,
        index=TOOL_NAMES.index(st.session_state["active_tool"]),
    )
    if pilihan_sidebar != st.session_state["active_tool"]:
        st.session_state["active_tool"] = pilihan_sidebar
        st.rerun()
    st.markdown("---")
    st.caption(f"Total alat aktif: {len(TOOL_NAMES)} fitur")
    st.caption(f"Proses di sesi ini: {len(st.session_state['riwayat'])} file")
    st.caption("Berkas diproses di folder sementara lalu otomatis dihapus.")

fitur = st.session_state["active_tool"]
info = TOOLS[fitur]
chips_html = "".join(f'<span class="format-chip">{fmt}</span>' for fmt in info["formats"])

ticker_text = (
    "🐾 7 Alat Dokumen Aktif  •  OCR Bahasa Indonesia & Inggris  •  "
    "Word ke PDF & JPG  •  Gabung & Pisah PDF Cepat  •  Otomatis Hapus File Sementara  •  "
)
st.markdown(
    f'<div class="ticker-box"><div class="ticker-track">{ticker_text}{ticker_text}</div></div>',
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-text">
            <div class="hero-badge">✨ {info["badge"]}</div>
            <div class="hero-title">{fitur}</div>
            <p class="hero-sub">{info["desc"]}</p>
            <div class="chip-row">{chips_html}</div>
        </div>
        <div class="hero-mascot-wrap">
            <div class="speech-bubble">{info["bubble"]}</div>
            {CAT_LIBRARIAN_SVG}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(PIPELINE_SVG, unsafe_allow_html=True)

st.markdown('<div class="dock-title">Pindah Cepat Antar Alat</div>', unsafe_allow_html=True)
dock_cols = st.columns(len(TOOL_NAMES), gap="small")
for col, nama_alat in zip(dock_cols, TOOL_NAMES):
    with col:
        jenis = "primary" if nama_alat == fitur else "secondary"
        if st.button(
            TOOLS[nama_alat]["short"],
            key=f"dock_{nama_alat}",
            type=jenis,
            use_container_width=True,
        ):
            st.session_state["active_tool"] = nama_alat
            st.rerun()

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card" style="--accent: #0D9488;">
            <div class="kpi-label">Format Keluaran</div>
            <div class="kpi-value">{info["output"]}</div>
        </div>
        <div class="kpi-card" style="--accent: #D97706;">
            <div class="kpi-label">Mesin Pemroses</div>
            <div class="kpi-value">{info["engine"]}</div>
        </div>
        <div class="kpi-card" style="--accent: #2563EB;">
            <div class="kpi-label">Selesai di Sesi Ini</div>
            <div class="kpi-value">{len(st.session_state["riwayat"])} berkas</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

col_main, col_info = st.columns([1.65, 1], gap="large")

with col_info:
    tips_html = "".join(
        f'<div class="step-item"><strong>{idx}.</strong> {t}</div>'
        for idx, t in enumerate(info["tips"], start=1)
    )
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">🧭 Alur & Catatan</div>
            {tips_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state["riwayat"]:
        hist_html = "".join(
            f'<div class="history-item">✓ {item}</div>' for item in st.session_state["riwayat"]
        )
    else:
        hist_html = '<div class="history-item">Belum ada file diproses pada sesi ini.</div>'
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">🕒 Aktivitas Terbaru</div>
            {hist_html}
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
            with st.spinner("Kucing pustakawan sedang membaca dokumen..."):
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
