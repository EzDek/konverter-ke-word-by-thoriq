import hashlib
import importlib
import tempfile
from datetime import datetime
from pathlib import Path

import streamlit as st

import converter

importlib.reload(converter)

OWNER_NAME = "Thoriq Firdaus"
APP_TITLE = "Ruang Dokumen Studio"

st.set_page_config(
    page_title=f"{APP_TITLE} — {OWNER_NAME}",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODERN_BOT_SVG = """
<svg class="hero-mascot" viewBox="0 0 185 160" width="150" height="130" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Asisten Modern Ruang Dokumen">
  <defs>
    <linearGradient id="visorGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="#1E1B4B"/>
    </linearGradient>
    <linearGradient id="shellGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#E0E7FF"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6366F1"/>
      <stop offset="50%" stop-color="#06B6D4"/>
      <stop offset="100%" stop-color="#EC4899"/>
    </linearGradient>
  </defs>
  <ellipse cx="92" cy="146" rx="44" ry="8" fill="rgba(15, 23, 42, 0.28)" class="shadow-pulse"/>
  <g class="orb orb-1">
    <circle cx="24" cy="38" r="9" fill="#38BDF8" opacity="0.9"/>
    <circle cx="21" cy="35" r="2.8" fill="#FFFFFF"/>
  </g>
  <g class="orb orb-2">
    <polygon points="160,24 164,34 174,38 164,42 160,52 156,42 146,38 156,34" fill="#F472B6"/>
  </g>
  <g class="bot-float">
    <line x1="92" y1="12" x2="92" y2="26" stroke="#A5B4FC" stroke-width="4" stroke-linecap="round"/>
    <circle cx="92" cy="10" r="6" fill="url(#accentGrad)"/>
    <rect x="44" y="26" width="96" height="68" rx="30" fill="url(#shellGrad)" stroke="#312E81" stroke-width="3.5"/>
    <rect x="33" y="48" width="11" height="24" rx="5.5" fill="#6366F1"/>
    <rect x="140" y="48" width="11" height="24" rx="5.5" fill="#06B6D4"/>
    <rect x="56" y="40" width="72" height="38" rx="16" fill="url(#visorGrad)"/>
    <g class="bot-eyes">
      <circle cx="77" cy="59" r="7" fill="#22D3EE"/>
      <circle cx="75" cy="56.5" r="2.2" fill="#FFFFFF"/>
      <circle cx="107" cy="59" r="7" fill="#22D3EE"/>
      <circle cx="105" cy="56.5" r="2.2" fill="#FFFFFF"/>
    </g>
    <path d="M84 69 Q92 74 100 69" fill="none" stroke="#F472B6" stroke-width="2.8" stroke-linecap="round"/>
    <rect x="58" y="99" width="68" height="36" rx="18" fill="url(#shellGrad)" stroke="#312E81" stroke-width="3.5"/>
    <rect x="74" y="111" width="36" height="10" rx="5" fill="url(#accentGrad)"/>
    <g class="doc-wave">
      <rect x="18" y="84" width="26" height="32" rx="5" fill="#FFFFFF" stroke="#4F46E5" stroke-width="2.6"/>
      <line x1="23" y1="93" x2="39" y2="93" stroke="#6366F1" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="23" y1="100" x2="36" y2="100" stroke="#06B6D4" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="23" y1="107" x2="38" y2="107" stroke="#EC4899" stroke-width="2.2" stroke-linecap="round"/>
    </g>
  </g>
</svg>
"""

SIDEBAR_BADGE_SVG = """
<svg class="mini-orb" viewBox="0 0 60 60" width="44" height="44" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="sbGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6366F1"/>
      <stop offset="50%" stop-color="#06B6D4"/>
      <stop offset="100%" stop-color="#EC4899"/>
    </linearGradient>
  </defs>
  <rect x="6" y="6" width="48" height="48" rx="16" fill="url(#sbGrad)"/>
  <rect x="15" y="18" width="30" height="22" rx="8" fill="#0F172A"/>
  <circle cx="24" cy="29" r="3.5" fill="#22D3EE"/>
  <circle cx="36" cy="29" r="3.5" fill="#F472B6"/>
</svg>
"""

PIPELINE_HTML = """
<div class="pipeline-strip">
  <div class="pipe-node">📤<span>Unggah Berkas</span></div>
  <div class="pipe-track"><div class="pipe-dot dot-a"></div></div>
  <div class="pipe-node">⚡<span>Mesin Otomatis</span></div>
  <div class="pipe-track"><div class="pipe-dot dot-b"></div></div>
  <div class="pipe-node">🛡️<span>Watermark &amp; Unduh</span></div>
</div>
"""

WATERMARK_BG_SVG = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' width='340' height='210' viewBox='0 0 340 210'>"
    "<g transform='rotate(-24 170 105)'>"
    "<text x='18' y='96' fill='rgba(79,70,229,0.065)' font-family='Arial,sans-serif' "
    "font-size='20' font-weight='700' letter-spacing='1.5'>© Thoriq Firdaus</text>"
    "<text x='42' y='124' fill='rgba(15,23,42,0.045)' font-family='Arial,sans-serif' "
    "font-size='11' font-weight='600' letter-spacing='1.2'>RUANG DOKUMEN STUDIO</text>"
    "</g></svg>"
)

st.markdown(
    f"""
    <style>
    :root {{
        color-scheme: light;
    }}
    @keyframes floatSoft {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-8px); }}
    }}
    @keyframes pulseShadow {{
        0%, 100% {{ transform: scaleX(1); opacity: 0.26; }}
        50% {{ transform: scaleX(0.82); opacity: 0.14; }}
    }}
    @keyframes blinkVisor {{
        0%, 91%, 100% {{ transform: scaleY(1); }}
        95% {{ transform: scaleY(0.12); }}
    }}
    @keyframes waveCard {{
        0%, 100% {{ transform: rotate(-4deg); }}
        50% {{ transform: rotate(9deg); }}
    }}
    @keyframes spinStar {{
        0%, 100% {{ transform: scale(0.8) rotate(0deg); opacity: 0.55; }}
        50% {{ transform: scale(1.2) rotate(32deg); opacity: 1; }}
    }}
    @keyframes auroraShift {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}
    @keyframes marqueeRun {{
        0% {{ transform: translateX(0%); }}
        100% {{ transform: translateX(-50%); }}
    }}
    @keyframes slideDot {{
        0% {{ left: 0%; opacity: 0.25; }}
        20% {{ opacity: 1; }}
        80% {{ opacity: 1; }}
        100% {{ left: calc(100% - 12px); opacity: 0.25; }}
    }}
    .bot-float {{
        transform-origin: 92px 84px;
        animation: floatSoft 3s ease-in-out infinite;
    }}
    .shadow-pulse {{
        transform-origin: 92px 146px;
        animation: pulseShadow 3s ease-in-out infinite;
    }}
    .bot-eyes {{
        transform-origin: 92px 59px;
        animation: blinkVisor 4s ease-in-out infinite;
    }}
    .doc-wave {{
        transform-origin: 31px 100px;
        animation: waveCard 2.2s ease-in-out infinite;
    }}
    .orb-1 {{
        transform-origin: 24px 38px;
        animation: floatSoft 2.6s ease-in-out 0.4s infinite;
    }}
    .orb-2 {{
        transform-origin: 160px 38px;
        animation: spinStar 2.5s ease-in-out infinite;
    }}
    .mini-orb {{
        animation: floatSoft 2.8s ease-in-out infinite;
        flex-shrink: 0;
    }}
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"] {{
        background-color: #F4F6FC !important;
        background-image:
            url("{WATERMARK_BG_SVG}"),
            radial-gradient(circle at 10% 8%, rgba(99, 102, 241, 0.14), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(6, 182, 212, 0.14), transparent 36%),
            radial-gradient(circle at 82% 88%, rgba(236, 72, 153, 0.10), transparent 34%) !important;
        background-repeat: repeat, no-repeat, no-repeat, no-repeat !important;
        color: #0F172A !important;
    }}
    [data-testid="stMain"] label,
    [data-testid="stMain"] p,
    [data-testid="stMain"] span,
    [data-testid="stMain"] div[data-testid="stMarkdownContainer"] * {{
        color: #0F172A;
    }}
    .wm-protected {{
        -webkit-user-select: none;
        -moz-user-select: none;
        user-select: none;
    }}
    .watermark-layer {{
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 9998;
        background-image: url("{WATERMARK_BG_SVG}");
        background-repeat: repeat;
    }}
    .owner-ribbon {{
        position: fixed;
        right: 16px;
        bottom: 14px;
        z-index: 9999;
        background: rgba(15, 23, 42, 0.90) !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(165, 180, 252, 0.45);
        border-radius: 999px;
        padding: 6px 14px;
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.3px;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.24);
        pointer-events: none;
    }}
    [data-testid="stMain"] [data-baseweb="select"] > div {{
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 12px !important;
    }}
    [data-testid="stMain"] [data-baseweb="select"] span,
    [data-testid="stMain"] [data-baseweb="select"] input {{
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
    }}
    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea {{
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 12px !important;
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] {{
        background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%) !important;
        border: 2px dashed #6366F1 !important;
        border-radius: 16px !important;
        padding: 18px !important;
        color: #0F172A !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(99, 102, 241, 0.16);
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] * {{
        color: #0F172A !important;
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] button {{
        background: linear-gradient(135deg, #4F46E5 0%, #06B6D4 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] button * {{
        color: #FFFFFF !important;
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderFile"] * {{
        color: #0F172A !important;
    }}
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0B1120 0%, #111827 58%, #1E1B4B 100%) !important;
        color: #F1F5F9 !important;
    }}
    section[data-testid="stSidebar"] * {{
        color: #F1F5F9 !important;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        background-color: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(165, 180, 252, 0.18) !important;
        border-radius: 12px;
        padding: 9px 12px;
        margin-bottom: 6px;
        transition: transform 0.16s ease, background-color 0.16s ease, border-color 0.16s ease;
    }}
    section[data-testid="stSidebar"] .stRadio label:hover {{
        background-color: rgba(99, 102, 241, 0.28) !important;
        border-color: #38BDF8 !important;
        transform: translateX(4px);
    }}
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="collapsedControl"] button {{
        background-color: #1E1B4B !important;
        color: #FFFFFF !important;
    }}
    .sidebar-brand {{
        display: flex;
        align-items: center;
        gap: 10px;
        background: rgba(255, 255, 255, 0.07);
        border: 1px solid rgba(165, 180, 252, 0.22);
        border-radius: 14px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }}
    .sidebar-brand-title {{
        font-size: 16px;
        font-weight: 800;
        color: #FFFFFF !important;
        margin: 0 0 2px 0;
    }}
    .sidebar-brand-sub {{
        font-size: 11px;
        color: #C7D2FE !important;
        margin: 0;
    }}
    .ticker-box {{
        overflow: hidden;
        white-space: nowrap;
        background: linear-gradient(90deg, #0F172A 0%, #1E1B4B 50%, #0F172A 100%) !important;
        border-radius: 12px;
        padding: 7px 0;
        margin-bottom: 14px;
        border: 1px solid rgba(129, 140, 248, 0.35);
    }}
    .ticker-track {{
        display: inline-block;
        padding-left: 14px;
        font-size: 12px;
        font-weight: 700;
        color: #E0E7FF !important;
        animation: marqueeRun 22s linear infinite;
    }}
    .hero-banner {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        flex-wrap: wrap;
        background: linear-gradient(125deg, #0F172A, #312E81, #4F46E5, #0891B2, #0F172A) !important;
        background-size: 260% 260% !important;
        animation: auroraShift 11s ease infinite;
        padding: 24px 28px;
        border-radius: 22px;
        color: #FFFFFF !important;
        margin-bottom: 14px;
        box-shadow: 0 14px 32px rgba(49, 46, 129, 0.22);
        position: relative;
        overflow: hidden;
    }}
    .hero-text {{
        flex: 1 1 300px;
        z-index: 1;
    }}
    .hero-mascot-wrap {{
        display: flex;
        align-items: center;
        gap: 10px;
        z-index: 1;
    }}
    .speech-bubble {{
        background: rgba(255, 255, 255, 0.96) !important;
        color: #1E1B4B !important;
        font-size: 12.5px;
        font-weight: 700;
        padding: 10px 14px;
        border-radius: 14px;
        max-width: 200px;
        line-height: 1.35;
        box-shadow: 0 8px 18px rgba(15, 23, 42, 0.22);
        animation: floatSoft 3.4s ease-in-out 0.35s infinite;
    }}
    .hero-badge {{
        display: inline-block;
        background: rgba(255, 255, 255, 0.16) !important;
        color: #BAE6FD !important;
        border: 1px solid rgba(186, 230, 253, 0.45);
        font-size: 11.5px;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 8px;
    }}
    .hero-title {{
        font-size: 30px;
        font-weight: 800;
        margin: 0 0 6px 0;
        color: #FFFFFF !important;
    }}
    .hero-sub {{
        font-size: 14px;
        margin: 0 0 12px 0;
        color: #E0E7FF !important;
    }}
    .chip-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .format-chip {{
        background: rgba(15, 23, 42, 0.38);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #FFFFFF !important;
        font-size: 11px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
    }}
    .pipeline-strip {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: rgba(255, 255, 255, 0.92) !important;
        border: 1px solid #DBE4F3;
        border-radius: 14px;
        padding: 10px 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    }}
    .pipe-node {{
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12.5px;
        font-weight: 700;
        color: #1E1B4B !important;
        white-space: nowrap;
    }}
    .pipe-track {{
        flex: 1;
        height: 4px;
        background: #E2E8F0;
        border-radius: 999px;
        position: relative;
        overflow: hidden;
    }}
    .pipe-dot {{
        position: absolute;
        top: -4px;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        animation: slideDot 2.2s ease-in-out infinite;
    }}
    .dot-a {{
        background: #6366F1;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.8);
    }}
    .dot-b {{
        background: #06B6D4;
        box-shadow: 0 0 10px rgba(6, 182, 212, 0.8);
        animation-delay: 1.1s;
    }}
    .bento-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 16px;
    }}
    @media (max-width: 900px) {{
        .bento-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    .bento-card {{
        background: rgba(255, 255, 255, 0.94) !important;
        border: 1px solid #DBE4F3;
        border-top: 4px solid var(--accent, #6366F1);
        border-radius: 14px;
        padding: 12px 15px;
        box-shadow: 0 6px 14px rgba(15, 23, 42, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    .bento-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 12px 22px rgba(79, 70, 229, 0.12);
    }}
    .bento-label {{
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        color: #475569 !important;
        margin-bottom: 3px;
    }}
    .bento-value {{
        font-size: 15px;
        font-weight: 800;
        color: #0F172A !important;
    }}
    .dock-title {{
        font-size: 12.5px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        color: #312E81 !important;
        margin: 4px 0 8px 0;
    }}
    .panel-card {{
        background: rgba(255, 255, 255, 0.94) !important;
        border: 1px solid #DBE4F3;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.05);
    }}
    .panel-title {{
        font-size: 15.5px;
        font-weight: 800;
        color: #1E1B4B !important;
        margin: 0 0 10px 0;
    }}
    .step-item {{
        font-size: 13px;
        color: #1E293B !important;
        padding: 8px 10px;
        margin-bottom: 7px;
        background: #F1F5FF !important;
        border-left: 3px solid #6366F1;
        border-radius: 8px;
    }}
    .history-item {{
        font-size: 12px;
        color: #1E293B !important;
        padding: 7px 10px;
        margin-bottom: 6px;
        background: #ECFEFF !important;
        border-left: 3px solid #06B6D4;
        border-radius: 8px;
    }}
    div.stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #4F46E5 0%, #06B6D4 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 10px 18px !important;
        box-shadow: 0 8px 18px rgba(79, 70, 229, 0.28) !important;
        transition: transform 0.16s ease !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        transform: translateY(-2px);
    }}
    div.stButton > button[kind="primary"] * {{
        color: #FFFFFF !important;
    }}
    div.stButton > button[kind="secondary"] {{
        background-color: #FFFFFF !important;
        border: 1.5px solid #CBD5E1 !important;
        color: #1E1B4B !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        padding: 7px 8px !important;
        transition: transform 0.16s ease, border-color 0.16s ease !important;
    }}
    div.stButton > button[kind="secondary"] * {{
        color: #1E1B4B !important;
    }}
    div.stButton > button[kind="secondary"]:hover {{
        background-color: #EEF2FF !important;
        border-color: #6366F1 !important;
        transform: translateY(-2px);
    }}
    div.stDownloadButton > button {{
        background: linear-gradient(135deg, #0F172A 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        width: 100%;
        padding: 11px 18px !important;
    }}
    div.stDownloadButton > button * {{
        color: #FFFFFF !important;
    }}
    ul[data-baseweb="menu"] {{
        background-color: #FFFFFF !important;
    }}
    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li * {{
        background-color: #FFFFFF !important;
        color: #0F172A !important;
    }}
    ul[data-baseweb="menu"] li:hover,
    ul[data-baseweb="menu"] li:hover * {{
        background-color: #EEF2FF !important;
        color: #312E81 !important;
    }}
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    </style>
    <div class="watermark-layer" aria-hidden="true"></div>
    <div class="owner-ribbon">🛡️ Karya Resmi • © {OWNER_NAME}</div>
    """,
    unsafe_allow_html=True,
)

TOOLS = {
    "Gambar / PDF ke Word": {
        "short": "📝 Ke Word",
        "badge": "OCR & Tata Letak",
        "desc": "Ubah foto dokumen, PNG, maupun PDF menjadi file Word (.docx) yang bisa diedit.",
        "bubble": "Kirim foto atau PDF, langsung aku susun jadi Word rapi!",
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
        "bubble": "Biar aku kunci tata letak Word kamu jadi PDF siap kirim!",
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
        "bubble": "Pilih beberapa foto sekaligus, aku rangkai jadi satu PDF!",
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
        "bubble": "Masukkan nomor halamannya, sisanya langsung terpisah!",
        "formats": ["PDF"],
        "output": ".PDF / .ZIP",
        "engine": "PyMuPDF",
        "tips": [
            "Gunakan tanda koma dan strip untuk rentang, misalnya: 1-3, 5.",
            "Mode pecah semua halaman menghasilkan arsip .zip berisi PDF satuan.",
            "File asli tidak berubah dan diproses sementara saja.",
        ],
    },
    "Putar & Info PDF": {
        "short": "🔄 Putar PDF",
        "badge": "Utilitas Cepat",
        "desc": "Putar orientasi halaman PDF (90°, 180°, 270°) sekaligus cek metadata & jumlah halaman.",
        "bubble": "Halaman PDF kebalik atau miring? Putar lurus di sini!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            "Pilih sudut putar 90°, 180°, atau 270° searah jarum jam.",
            "Bisa diterapkan ke semua halaman atau nomor halaman tertentu.",
            "Otomatis menampilkan jumlah halaman, ukuran kertas, dan kode SHA-256.",
        ],
    },
    "Watermark PDF": {
        "short": "🛡️ Watermark",
        "badge": "Proteksi Dokumen",
        "desc": "Tempel teks watermark diagonal di setiap halaman PDF agar tidak mudah disalin ulang.",
        "bubble": "Lindungi dokumen PDF kamu dengan cap nama resmi!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            f"Teks watermark bawaan terisi © {OWNER_NAME} dan bisa kamu sesuaikan.",
            "Atur transparansi dan ukuran huruf sesuai kebutuhan dokumen.",
            "Cocok untuk portofolio, draf kontrak, lamaran, maupun materi belajar.",
        ],
    },
}

TOOL_NAMES = list(TOOLS.keys())

if "active_tool" not in st.session_state:
    st.session_state["active_tool"] = TOOL_NAMES[0]
if "riwayat" not in st.session_state:
    st.session_state["riwayat"] = []


def catat_riwayat(alat, nama_file):
    jam = datetime.now().strftime("%H:%M")
    st.session_state["riwayat"].insert(0, f"[{jam}] {alat} — {nama_file}")
    st.session_state["riwayat"] = st.session_state["riwayat"][:6]


def inspect_pdf_bytes(pdf_bytes):
    import fitz

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        page_count = len(doc)
        size_info = "-"
        if page_count > 0:
            rect = doc[0].rect
            w_mm = round(rect.width * 25.4 / 72)
            h_mm = round(rect.height * 25.4 / 72)
            size_info = f"{w_mm} × {h_mm} mm"
    sha_short = hashlib.sha256(pdf_bytes).hexdigest()[:12].upper()
    return page_count, size_info, sha_short


def rotate_pdf_bytes(pdf_bytes, angle, target_range=""):
    import fitz

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        total = len(doc)
        if total == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        if target_range.strip():
            indices = converter.parse_page_ranges(target_range, total)
        else:
            indices = list(range(total))
        for idx in indices:
            page = doc[idx]
            page.set_rotation((page.rotation + angle) % 360)
        return doc.tobytes(garbage=4, deflate=True), len(indices), total


def apply_pdf_watermark(pdf_bytes, watermark_text, font_size=28, opacity=0.22):
    import fitz

    label = watermark_text.strip()
    if not label:
        raise ValueError("Teks watermark tidak boleh kosong.")
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if len(doc) == 0:
            raise RuntimeError("File PDF tidak memiliki halaman.")
        mat = fitz.Matrix(30)
        for page in doc:
            rect = page.rect
            step_x = max(180, font_size * 8)
            step_y = max(140, font_size * 5)
            y = 40
            while y < rect.height + 120:
                x = -40
                while x < rect.width + 120:
                    pt = fitz.Point(x, y)
                    page.insert_text(
                        pt,
                        label,
                        fontsize=font_size,
                        fontname="helv",
                        color=(0.31, 0.27, 0.90),
                        fill_opacity=opacity,
                        morph=(pt, mat),
                        overlay=True,
                    )
                    x += step_x
                y += step_y
        return doc.tobytes(garbage=4, deflate=True)


with st.sidebar:
    st.markdown(
        f"""
        <div class="sidebar-brand">
            {SIDEBAR_BADGE_SVG}
            <div>
                <div class="sidebar-brand-title">{APP_TITLE}</div>
                <p class="sidebar-brand-sub">Official Build • {OWNER_NAME}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    pilihan_sidebar = st.radio(
        "Pilih fitur",
        options=TOOL_NAMES,
        index=TOOL_NAMES.index(st.session_state["active_tool"]),
    )
    if pilihan_sidebar != st.session_state["active_tool"]:
        st.session_state["active_tool"] = pilihan_sidebar
        st.rerun()
    st.markdown("---")
    st.caption(f"Total fitur aktif: {len(TOOL_NAMES)} alat")
    st.caption(f"Berkas selesai sesi ini: {len(st.session_state['riwayat'])}")
    st.caption(f"Hak cipta antarmuka: © {OWNER_NAME}")
    st.caption("Semua file diproses di folder sementara lalu otomatis dihapus.")

fitur = st.session_state["active_tool"]
info = TOOLS[fitur]
chips_html = "".join(f'<span class="format-chip">{fmt}</span>' for fmt in info["formats"])

ticker_text = (
    f"✨ {APP_TITLE} oleh {OWNER_NAME}  •  9 Alat Dokumen Aktif  •  "
    "OCR Indonesia & Inggris  •  Word ke PDF & JPG  •  Gabung, Pisah, Putar & Watermark PDF  •  "
)
st.markdown(
    f'<div class="ticker-box wm-protected"><div class="ticker-track">{ticker_text}{ticker_text}</div></div>',
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero-banner wm-protected">
        <div class="hero-text">
            <div class="hero-badge">⚡ {info["badge"]} • © {OWNER_NAME}</div>
            <div class="hero-title">{fitur}</div>
            <p class="hero-sub">{info["desc"]}</p>
            <div class="chip-row">{chips_html}</div>
        </div>
        <div class="hero-mascot-wrap">
            <div class="speech-bubble">{info["bubble"]}</div>
            {MODERN_BOT_SVG}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(PIPELINE_HTML, unsafe_allow_html=True)

st.markdown('<div class="dock-title wm-protected">Navigasi Cepat Semua Fitur</div>', unsafe_allow_html=True)
for row_start in range(0, len(TOOL_NAMES), 5):
    chunk = TOOL_NAMES[row_start : row_start + 5]
    dock_cols = st.columns(len(chunk), gap="small")
    for col, nama_alat in zip(dock_cols, chunk):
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
    <div class="bento-grid wm-protected">
        <div class="bento-card" style="--accent: #6366F1;">
            <div class="bento-label">Format Keluaran</div>
            <div class="bento-value">{info["output"]}</div>
        </div>
        <div class="bento-card" style="--accent: #06B6D4;">
            <div class="bento-label">Mesin Pemroses</div>
            <div class="bento-value">{info["engine"]}</div>
        </div>
        <div class="bento-card" style="--accent: #EC4899;">
            <div class="bento-label">Selesai Sesi Ini</div>
            <div class="bento-value">{len(st.session_state["riwayat"])} berkas</div>
        </div>
        <div class="bento-card" style="--accent: #0F172A;">
            <div class="bento-label">Pemilik Resmi</div>
            <div class="bento-value">{OWNER_NAME}</div>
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
        <div class="panel-card wm-protected">
            <div class="panel-title">🧭 Panduan Cepat</div>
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
        <div class="panel-card wm-protected">
            <div class="panel-title">🕒 Riwayat Sesi</div>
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

    elif fitur == "Pisah PDF":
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

    elif fitur == "Putar & Info PDF":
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

    else:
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
