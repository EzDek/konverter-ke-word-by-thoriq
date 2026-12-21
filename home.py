import streamlit as st

import registry
import theme
from registry import APP_TITLE, OWNER_NAME


def _kartu(tool):
    badge = '<span class="new-badge">BARU</span>' if tool["new"] else ""
    st.markdown(
        f'<div class="tool-card wm-protected" style="--accent:{tool["accent"]};">'
        f"{badge}"
        f'<div class="tool-card-icon">{tool["icon"]}</div>'
        f'<div class="tool-card-title">{tool["title"]}</div>'
        f'<div class="tool-card-desc">{tool["desc"]}</div>'
        f'<div class="tool-card-tags"><span>{tool["output"]}</span><span>{tool["engine"]}</span></div>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.page_link(
        registry.PAGES[tool["slug"]],
        label="Buka alat →",
        use_container_width=True,
    )


def _cocok(tool, kata):
    gudang = " ".join(
        [tool["title"], tool["desc"], tool["output"], tool["engine"], tool["group"], " ".join(tool["formats"])]
    ).lower()
    return all(k in gudang for k in kata.lower().split())


def page_home():
    # Layar Welcome hanya muncul sekali per sesi, di beranda.
    if not st.session_state.get("splash_done"):
        st.markdown(theme.SPLASH_HTML, unsafe_allow_html=True)
        st.session_state["splash_done"] = True

    jumlah = len(registry.TOOL_LIST)
    st.markdown(theme.ticker_html(), unsafe_allow_html=True)
    chips = "".join(f'<span class="format-chip">{g}</span>' for g in registry.GROUPS)
    st.markdown(
        '<div class="hero-banner wm-protected">'
        '<div class="hero-text">'
        f'<div class="hero-badge">{theme.salam_waktu()}, selamat datang!</div>'
        f'<div class="hero-title">{APP_TITLE}</div>'
        f'<p class="hero-sub">{jumlah} alat dokumen dalam satu tempat. Pilih alat di bawah, '
        "setiap alat dibuka di halamannya sendiri.</p>"
        f'<div class="chip-row">{chips}</div>'
        "</div>"
        '<div class="hero-mascot-wrap">'
        '<div class="speech-bubble">Mau ubah, gabung, kompres, atau kunci dokumen? Pilih saja!</div>'
        f"{theme.MODERN_BOT_SVG}"
        "</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="home-stats wm-protected">'
        f'<div class="stat-card"><div class="stat-num">{jumlah}</div><div class="stat-label">Alat Siap Pakai</div></div>'
        f'<div class="stat-card"><div class="stat-num">{len(registry.GROUPS)}</div><div class="stat-label">Kategori</div></div>'
        '<div class="stat-card"><div class="stat-num">0</div><div class="stat-label">File Disimpan</div></div>'
        '<div class="stat-card"><div class="stat-num">100%</div><div class="stat-label">Gratis</div></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    kata = st.text_input(
        "Cari alat",
        placeholder="🔍 Cari alat: word, kompres, gabung, password...",
        label_visibility="collapsed",
        key="cari_alat",
    )

    ada_hasil = False
    for grup in registry.GROUPS:
        alat_grup = [t for t in registry.TOOL_LIST if t["group"] == grup and (not kata.strip() or _cocok(t, kata))]
        if not alat_grup:
            continue
        ada_hasil = True
        st.markdown(
            f'<div class="sec-head wm-protected">{grup} <span class="sec-count">{len(alat_grup)}</span></div>',
            unsafe_allow_html=True,
        )
        for awal in range(0, len(alat_grup), 3):
            kolom = st.columns(3, gap="medium")
            for col, tool in zip(kolom, alat_grup[awal : awal + 3]):
                with col:
                    _kartu(tool)
    if not ada_hasil:
        st.info("Tidak ada alat yang cocok dengan kata kunci itu. Coba kata lain, misalnya 'pdf' atau 'word'.")

    st.markdown('<div class="sec-head wm-protected">Seputar Ruang Dokumen</div>', unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        st.markdown(theme.fact_card_html(), unsafe_allow_html=True)
    with k2:
        st.markdown(theme.safe_card_html(), unsafe_allow_html=True)
    with k3:
        st.markdown(theme.riwayat_card_html(), unsafe_allow_html=True)
    st.markdown(theme.footer_html(), unsafe_allow_html=True)
