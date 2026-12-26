"""Ruang Dokumen Studio, titik masuk aplikasi (multi-halaman).

Jalankan dengan:  streamlit run app.py
Tiap alat punya halaman dan alamat URL sendiri, misalnya /gabung-pdf.
"""
import streamlit as st

import chat_page
import home
import chat_page
import pages_tools
import registry
import theme

st.set_page_config(
    page_title=f"{registry.APP_TITLE} — {registry.OWNER_NAME}",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

home_page = st.Page(home.page_home, title="Beranda", icon="🏠", default=True)
asisten_page = st.Page(chat_page.page_chat, title="Asisten", icon="💬", url_path="asisten")
tool_pages = {
    tool["slug"]: st.Page(
        pages_tools.PAGE_FUNCS[tool["slug"]],
        title=tool["title"],
        icon=tool["icon"],
        url_path=tool["slug"],
    )
    for tool in registry.TOOL_LIST
}

navigasi = {"Beranda": [home_page, asisten_page]}
for grup in registry.GROUPS:
    navigasi[grup] = [tool_pages[t["slug"]] for t in registry.TOOL_LIST if t["group"] == grup]

try:
    pg = st.navigation(navigasi, position="hidden")
except TypeError:  # Streamlit lama: navigasi bawaan tetap dibuat lalu disembunyikan lewat CSS
    pg = st.navigation(navigasi)

# Daftarkan objek halaman agar bisa dipakai st.page_link di beranda dan halaman alat.
registry.PAGES.clear()
registry.PAGES["home"] = home_page
registry.PAGES.update(tool_pages)

theme.inject_global()

with st.sidebar:
    st.markdown(
        f'<div class="sidebar-brand">{theme.SIDEBAR_BADGE_SVG}<div>'
        f'<div class="sidebar-brand-title">{registry.APP_TITLE}</div>'
        f'<p class="sidebar-brand-sub">Official Build • {registry.OWNER_NAME}</p></div></div>'
        '<div class="side-status"><span class="side-dot"></span>Mesin konversi siap digunakan</div>',
        unsafe_allow_html=True,
    )
    st.page_link(home_page, label="Beranda", icon="🏠")
    st.page_link(asisten_page, label="Asisten", icon="💬")
    for grup in registry.GROUPS:
        st.markdown(f'<div class="side-group">{grup}</div>', unsafe_allow_html=True)
        for tool in registry.TOOL_LIST:
            if tool["group"] == grup:
                st.page_link(tool_pages[tool["slug"]], label=tool["title"], icon=tool["icon"])
    st.markdown("---")
    st.caption(f"Total alat aktif: {len(registry.TOOL_LIST)}")
    st.caption(f"Berkas selesai sesi ini: {len(st.session_state.get('riwayat', []))}")
    st.caption(f"Hak cipta antarmuka: © {registry.OWNER_NAME}")
    st.caption("Semua file diproses di folder sementara lalu otomatis dihapus.")

pg.run()
