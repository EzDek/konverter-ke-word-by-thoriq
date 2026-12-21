OWNER_NAME = "Thoriq Firdaus"
APP_TITLE = "Ruang Dokumen Studio"

# Metadata alat lama (diambil dari versi satu-halaman)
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



# ---------------------------------------------------------------------------
# Alat baru
# ---------------------------------------------------------------------------
NEW_TOOLS = {
    "Hapus Halaman PDF": {
        "short": "🗑️ Hapus",
        "badge": "Kelola Halaman",
        "desc": "Buang halaman yang tidak diperlukan dari PDF cukup dengan menyebut nomor atau rentangnya.",
        "bubble": "Ada halaman nyasar? Sebut nomornya, langsung kubuang!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            "Gunakan koma dan strip untuk rentang, misalnya: 2, 4-6.",
            "Minimal satu halaman harus tersisa di dokumen hasil.",
            "File asli tidak berubah, hasilnya diunduh sebagai file baru.",
        ],
    },
    "Nomor Halaman PDF": {
        "short": "🔢 Nomor",
        "badge": "Rapikan Dokumen",
        "desc": "Tambahkan nomor halaman otomatis dengan posisi, format, dan angka awal pilihanmu.",
        "bubble": "Skripsi atau laporan tanpa nomor? Aku bereskan!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            "Pilih format: 1, Halaman 1, 1 / total, atau Halaman 1 dari total.",
            "Aktifkan 'lewati halaman pertama' agar sampul tidak bernomor.",
            "Angka awal bisa diatur, misalnya mulai dari 3 untuk bab lanjutan.",
        ],
    },
    "Kompres PDF": {
        "short": "🗜️ Kompres",
        "badge": "Hemat Ukuran",
        "desc": "Perkecil ukuran PDF agar mudah dikirim lewat email atau diunggah ke portal yang membatasi ukuran.",
        "bubble": "PDF kegemukan? Aku bikin langsing tanpa ribet!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF",
        "tips": [
            "Tingkat Sedang paling seimbang untuk hampir semua dokumen.",
            "Hasil paling terasa pada PDF hasil scan atau berisi banyak foto.",
            "Jika PDF sudah ringkas, file asli dikembalikan agar tidak membesar.",
        ],
    },
    "Kunci & Buka Kunci PDF": {
        "short": "🔐 Password",
        "badge": "Keamanan",
        "desc": "Pasang password pada PDF, atau buka kunci PDF yang passwordnya kamu ketahui.",
        "bubble": "Dokumen penting? Kunci dulu sebelum dikirim!",
        "formats": ["PDF"],
        "output": ".PDF",
        "engine": "PyMuPDF (AES-256)",
        "tips": [
            "Enkripsi AES-256 dipakai untuk mengunci dokumen.",
            "Password tidak disimpan dan file diproses sementara saja.",
            "Jika password terlupa, PDF tidak bisa dipulihkan, jadi catat baik-baik.",
        ],
    },
}
TOOLS.update(NEW_TOOLS)

GROUPS = ["Konversi Dokumen", "Kelola Halaman PDF", "Proteksi & Optimasi"]

# judul: (slug url, ikon, grup, warna aksen, nama fungsi halaman)
META = {
    "Gambar / PDF ke Word": ("gambar-pdf-ke-word", "📝", GROUPS[0], "#6366F1", "page_word"),
    "Word ke PDF": ("word-ke-pdf", "📕", GROUPS[0], "#EF4444", "page_word_pdf"),
    "Word ke JPG": ("word-ke-jpg", "🖼️", GROUPS[0], "#F59E0B", "page_word_jpg"),
    "PDF ke JPG": ("pdf-ke-jpg", "📸", GROUPS[0], "#EC4899", "page_pdf_jpg"),
    "Gambar ke PDF": ("gambar-ke-pdf", "📚", GROUPS[0], "#06B6D4", "page_gambar_pdf"),
    "Gabung PDF": ("gabung-pdf", "🔗", GROUPS[1], "#8B5CF6", "page_gabung"),
    "Pisah PDF": ("pisah-pdf", "✂️", GROUPS[1], "#14B8A6", "page_pisah"),
    "Hapus Halaman PDF": ("hapus-halaman-pdf", "🗑️", GROUPS[1], "#F43F5E", "page_hapus"),
    "Putar & Info PDF": ("putar-info-pdf", "🔄", GROUPS[1], "#0EA5E9", "page_putar"),
    "Nomor Halaman PDF": ("nomor-halaman-pdf", "🔢", GROUPS[1], "#84CC16", "page_nomor"),
    "Kompres PDF": ("kompres-pdf", "🗜️", GROUPS[2], "#F97316", "page_kompres"),
    "Kunci & Buka Kunci PDF": ("kunci-buka-kunci-pdf", "🔐", GROUPS[2], "#4F46E5", "page_password"),
    "Watermark PDF": ("watermark-pdf", "🛡️", GROUPS[2], "#0F172A", "page_watermark"),
}

NEW_TITLES = set(NEW_TOOLS)

TOOL_LIST = []
for _title, (_slug, _icon, _group, _accent, _func) in META.items():
    _tool = dict(TOOLS[_title])
    _tool.update(
        title=_title,
        slug=_slug,
        icon=_icon,
        group=_group,
        accent=_accent,
        func=_func,
        new=_title in NEW_TITLES,
    )
    TOOL_LIST.append(_tool)

BY_SLUG = {t["slug"]: t for t in TOOL_LIST}

# Diisi oleh app.py pada setiap run: slug -> objek st.Page (kunci "home" untuk beranda).
PAGES = {}
