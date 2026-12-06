import html

import streamlit as st
import pandas as pd
from core.inference import forward_chaining_identify
from utils.storage import (
    load_history, 
    save_record, 
    delete_record_by_id, 
    clear_history, 
    search_records
)

# 1. Konfigurasi Halaman Dasar Streamlit
st.set_page_config(
    page_title="Smart Waste AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Gaya visual yang konsisten, ringan, dan responsif.
st.markdown(
    """
    <style>
    :root {
        --green-900: #173c2b;
        --green-700: #28734c;
        --green-100: #e7f2e9;
        --ink: #203128;
        --muted: #66756c;
        --line: #e3eae4;
        --surface: #ffffff;
    }

    .stApp {
        background: #f5f8f5;
        color: var(--ink);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }

    .main .block-container {
        max-width: 1160px;
        padding: 2rem 2.25rem 4rem;
    }

    h1, h2, h3, h4 {
        color: var(--green-900);
        letter-spacing: -0.025em;
    }

    [data-testid="stSidebar"] {
        background: #f0f5f0;
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.8rem;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 10px;
    }

    .waste-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 22px;
        margin: 0 0 16px;
        box-shadow: 0 4px 16px rgba(23, 60, 43, 0.035);
        line-height: 1.65;
    }

    .waste-card-header {
        font-size: 1.08rem;
        font-weight: 700;
        margin-bottom: 8px;
        color: var(--green-900);
    }

    .category-organik { border-top: 3px solid #4b9b66; }
    .category-daur-ulang { border-top: 3px solid #5592b8; }
    .category-khusus { border-top: 3px solid #d5a333; }
    .category-residu { border-top: 3px solid #87918a; }

    .badge-organik {
        display: inline-block;
        background: #e3f3e7;
        color: #24633a;
        padding: 5px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .badge-anorganik {
        display: inline-block;
        background: #e5f1f8;
        color: #286484;
        padding: 5px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .badge-khusus {
        display: inline-block;
        background: #fff3d4;
        color: #805a13;
        padding: 5px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .badge-residu {
        display: inline-block;
        background: #edf0ed;
        color: #4c5a50;
        padding: 5px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .badge-klarifikasi {
        display: inline-block;
        background: #fce9e5;
        color: #944536;
        padding: 5px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.9rem;
    }

    .hero {
        background: linear-gradient(125deg, #173c2b 0%, #2d7650 100%);
        color: #ffffff;
        border-radius: 22px;
        padding: 34px 38px;
        margin: 0 0 22px;
        box-shadow: 0 12px 30px rgba(23, 60, 43, 0.12);
    }

    .hero-kicker {
        color: #c9e6d1;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: clamp(2rem, 4vw, 2.8rem);
        margin: 0 0 8px;
    }

    .hero p {
        color: #e4f0e7;
        font-size: 1rem;
        max-width: 720px;
        margin: 0;
        line-height: 1.7;
    }

    div.stButton > button:first-child {
        background: var(--green-700);
        color: #ffffff;
        border: 1px solid var(--green-700);
        border-radius: 10px;
        min-height: 2.7rem;
        font-weight: 600;
        transition: background 0.15s ease, border-color 0.15s ease, transform 0.15s ease;
    }
    div.stButton > button:first-child:hover {
        background: var(--green-900);
        border-color: var(--green-900);
        color: #ffffff;
        transform: translateY(-1px);
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 14px 16px;
    }

    [data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid var(--line);
        border-radius: 12px;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        border-radius: 10px;
    }

    @media (max-width: 700px) {
        .main .block-container { padding: 1.25rem 1rem 3rem; }
        .hero { padding: 26px 22px; border-radius: 16px; }
        .waste-card { padding: 18px; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 3. Manajemen State Navigasi
PAGES = ["Beranda", "Identifikasi Sampah", "Riwayat", "Panduan Pemilahan", "Tentang Sistem"]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Beranda"

if "hasil_identifikasi" not in st.session_state:
    st.session_state.hasil_identifikasi = None

if "last_saved_id" not in st.session_state:
    st.session_state.last_saved_id = None

if st.session_state.pop("reset_clear_confirmation", False):
    st.session_state["confirm_clear_history"] = False


def set_page(page_name):
    st.session_state.active_page = page_name


# 4. Navigasi Sidebar Sederhana
st.sidebar.markdown("## Smart Waste AI")
st.sidebar.caption("Pemilahan sampah yang lebih mudah")

# Radio navigasi yang terikat dengan state
selected_page = st.sidebar.radio(
    "Pilih Menu Navigasi:",
    PAGES,
    index=PAGES.index(st.session_state.active_page) if st.session_state.active_page in PAGES else 0
)

# Sinkronisasi bila pengguna mengubah menu dari sidebar
if selected_page != st.session_state.active_page:
    st.session_state.active_page = selected_page
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("Berbasis aturan dan Forward Chaining")


# ==============================================================================
# HALAMAN 1: BERANDA
# ==============================================================================
if st.session_state.active_page == "Beranda":
    st.markdown(
        """
        <section class="hero">
            <div class="hero-kicker">Pemilahan sampah yang lebih bijak</div>
            <h1>Kenali sampah. Pilah dengan tepat.</h1>
            <p>Masukkan beberapa ciri sampah untuk mendapatkan kategori, alasan, dan saran penanganan yang mudah dipahami.</p>
        </section>
        """,
        unsafe_allow_html=True
    )
    
    if st.button("Mulai identifikasi", type="primary"):
        set_page("Identifikasi Sampah")
        st.rerun()
            
    st.markdown("---")

    riwayat_saat_ini = load_history()
    total_data = len(riwayat_saat_ini)
    
    st.subheader("Aktivitas Anda")
    if total_data > 0:
        df_stat = pd.DataFrame(riwayat_saat_ini)
        st.caption(f"{total_data} hasil identifikasi tersimpan di riwayat.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Organik", len(df_stat[df_stat["kategori"] == "Organik"]))
        c2.metric("Anorganik Daur Ulang", len(df_stat[df_stat["kategori"] == "Anorganik Daur Ulang"]))
        c3.metric("Limbah Khusus", len(df_stat[df_stat["kategori"] == "Limbah Khusus"]))
        c4.metric("Residu", len(df_stat[df_stat["kategori"] == "Residu"]))
    else:
        st.info("Riwayat masih kosong. Hasil yang Anda simpan akan dirangkum di sini.")

    st.markdown("---")

    st.subheader("Empat kategori sampah")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="waste-card category-organik">
                <div class="waste-card-header">1. Organik</div>
                <p>Sampah biologis yang berasal dari sisa makhluk hidup dan mudah terurai secara alami (biodegradable).</p>
                <small><strong>Contoh:</strong> Sisa makanan, sayuran, daun kering, kulit buah.<br>
                <strong>Penanganan:</strong> Pengomposan mandiri, komposter komunal, atau biopori.</small>
            </div>
            <div class="waste-card category-daur-ulang">
                <div class="waste-card-header">2. Anorganik Daur Ulang</div>
                <p>Sampah material anorganik bersih yang memiliki nilai daur ulang ekonomi dan dapat diproses kembali.</p>
                <small><strong>Contoh:</strong> Botol plastik bersih, kardus kering, kaleng logam, botol kaca.<br>
                <strong>Penanganan:</strong> Bersihkan, pilah sesuai jenis bahan, dan serahkan ke bank sampah.</small>
            </div>
            """, 
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
        <div class="waste-card category-khusus">
                <div class="waste-card-header">3. Limbah Khusus (B3)</div>
                <p>Limbah bahan berbahaya dan beracun yang memerlukan penanganan khusus terpisah demi keselamatan.</p>
                <small><strong>Contoh:</strong> Baterai bekas, lampu neon, obat kedaluwarsa, wadah pestisida.<br>
                <strong>Penanganan:</strong> Pisahkan dari sampah rumah tangga, serahkan ke drop point B3 resmi.</small>
            </div>
        <div class="waste-card category-residu">
                <div class="waste-card-header">4. Residu</div>
                <p>Sampah yang tidak dapat didaur ulang karena tercemar, berminyak, kotor, atau belum memiliki teknologi daur ulang.</p>
                <small><strong>Contoh:</strong> Tisu bekas kotor, kemasan sachet berminyak, popok, stirofoam kotor.<br>
                <strong>Penanganan:</strong> Kemas rapat dan buang melalui jalur pengangkutan residu ke TPA.</small>
            </div>
            """, 
            unsafe_allow_html=True
        )

    st.markdown("---")
    
    with st.expander("Bagaimana sistem ini bekerja?"):
        st.write(
            "Sistem mencocokkan nama dan karakteristik sampah dengan aturan IF–THEN menggunakan "
            "Forward Chaining. Hasilnya mencakup kategori, alasan, dan saran penanganan. "
            "Jika informasinya belum cukup, sistem akan meminta klarifikasi alih-alih menebak."
        )
        st.caption("Mendukung pemilahan dari sumbernya, sejalan dengan SDG 11 dan SDG 12.")


# ==============================================================================
# HALAMAN 2: IDENTIFIKASI SAMPAH
# ==============================================================================
elif st.session_state.active_page == "Identifikasi Sampah":
    st.title("Identifikasi Sampah")
    st.write("Lengkapi karakteristik sampah pada formulir di bawah ini untuk memulai inferensi AI.")

    with st.container():
        # Formulir Input Sederhana
        nama_objek = st.text_input(
            "A. Nama Objek Sampah *",
            placeholder="Contoh: sisa makanan, kardus, botol plastik, baterai bekas"
        )
        
        col_in1, col_in2 = st.columns(2)
        with col_in1:
            bahan = st.selectbox(
                "B. Jenis Bahan *",
                ["Organik", "Plastik", "Kertas", "Logam", "Kaca", "Baterai", "Lainnya"]
            )
            
            kondisi = st.selectbox(
                "C. Kondisi Sampah *",
                ["Bersih", "Kotor", "Basah", "Berminyak", "Tidak diketahui"]
            )

        with col_in2:
            kandungan_berbahaya = st.selectbox(
                "D. Kandungan Berbahaya / Beracun *",
                ["Tidak", "Ya", "Tidak diketahui"]
            )
            
            # Pilihan fasilitas daur ulang hanya ditampilkan jika bahan relevan
            if bahan in ["Plastik", "Kertas", "Logam", "Kaca"]:
                penerimaan_fasilitas = st.selectbox(
                    "F. Penerimaan Fasilitas Daur Ulang Setempat",
                    ["Diterima", "Ditolak", "Belum diketahui"],
                    help="Pilih 'Diterima' jika bank sampah / fasilitas setempat menerima jenis bahan ini."
                )
            else:
                penerimaan_fasilitas = "Diterima"

        informasi_tambahan = st.text_input(
            "E. Informasi Tambahan (Opsional)",
            placeholder="Keterangan ekstra, misalnya: ada sisa minyak makanan, kondisi kemasan sobek, dll."
        )

        st.caption("* Nama sampah wajib diisi. Pilih informasi yang paling sesuai.")
        
        col_btn1, col_btn2 = st.columns([1, 4])
        with col_btn1:
            tombol_proses = st.button("IDENTIFIKASI SAMPAH")

    # Proses Inferensi Ketika Tombol Ditekan
    if tombol_proses:
        if not nama_objek.strip():
            st.error("Nama objek sampah wajib diisi. Silakan masukkan nama sampah terlebih dahulu.")
        else:
            with st.spinner("Memproses karakteristik sampah dengan metode Forward Chaining..."):
                hasil = forward_chaining_identify(
                    nama_objek=nama_objek,
                    bahan=bahan,
                    kondisi=kondisi,
                    kandungan_berbahaya=kandungan_berbahaya,
                    penerimaan_daur_ulang=penerimaan_fasilitas,
                    informasi_tambahan=informasi_tambahan
                )
                st.session_state.hasil_identifikasi = hasil
                st.session_state.last_saved_id = None  # Reset status simpan baru

    # Tampilan Hasil Identifikasi
    if st.session_state.hasil_identifikasi:
        hasil = st.session_state.hasil_identifikasi
        st.markdown("---")
        st.subheader("Hasil Identifikasi Sampah")
        
        kat = hasil["kategori"]
        badge_class = "badge-residu"
        if kat == "Organik":
            badge_class = "badge-organik"
        elif kat == "Anorganik Daur Ulang":
            badge_class = "badge-anorganik"
        elif kat == "Limbah Khusus":
            badge_class = "badge-khusus"
        elif kat == "Perlu Klarifikasi":
            badge_class = "badge-klarifikasi"

        objek_html = html.escape(str(hasil["objek"]))
        kategori_html = html.escape(str(hasil["kategori"]))
        alasan_html = html.escape(str(hasil["alasan"]))
        aturan_id_html = html.escape(str(hasil["aturan_id"]))
        aturan_nama_html = html.escape(str(hasil["aturan_nama"]))
        saran_html = html.escape(str(hasil["saran_penanganan"]))

        st.markdown(
            f"""
            <div class="waste-card" style="border-left: 5px solid #15803d;">
                <p style="margin: 0; font-size: 0.95rem; color: #64748b;">Objek: <strong>{objek_html}</strong></p>
                <div style="margin: 8px 0;">
                    <span class="{badge_class}">Kategori: {kategori_html}</span>
                </div>
                <p style="margin-top: 10px;"><strong>Penjelasan Sistem:</strong> {alasan_html}</p>
                <p style="margin: 4px 0;"><strong>Aturan yang Digunakan:</strong> {aturan_id_html} – {aturan_nama_html}</p>
                <p style="margin-top: 8px; color: #166534;"><strong>Saran Penanganan:</strong> {saran_html}</p>
            </div>
            """, 
            unsafe_allow_html=True
        )

        if hasil.get("catatan_khusus"):
            st.info(f"Catatan Khusus: {hasil['catatan_khusus']}")

        # Ringkasan Karakteristik yang Diperiksa (Penyajian Frame Ramah Pengguna Tanpa Menampilkan Kode Program)
        with st.expander("Lihat Rincian Karakteristik yang Diperiksa (Representasi Frame)"):
            frame_data = hasil["frame"]
            st.write("Sistem menyusun data karakteristik ke dalam struktur Frame berikut:")
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                st.write(f"• **Objek:** {frame_data.get('objek')}")
                st.write(f"• **Bahan Dasar:** {frame_data.get('bahan')}")
                st.write(f"• **Kondisi Kebersihan:** {frame_data.get('kondisi_kebersihan')}")
                st.write(f"• **Sifat Keteruraian:** {frame_data.get('sifat_terurai')}")
            with col_f2:
                st.write(f"• **Kandungan Berbahaya:** {frame_data.get('kandungan_berbahaya')}")
                st.write(f"• **Penerimaan Fasilitas Daur Ulang:** {frame_data.get('penerimaan_daur_ulang')}")
                if frame_data.get("informasi_tambahan"):
                    st.write(f"• **Informasi Tambahan:** {frame_data.get('informasi_tambahan')}")
                st.write(f"• **Kategori Hasil:** {frame_data.get('kategori_hasil')}")

        # Jejak Penalaran Forward Chaining
        with st.expander("Lihat Alur Penalaran Forward Chaining"):
            st.write("Urutan pengujian fakta terhadap basis aturan pengetahuan:")
            for j in hasil["jejak_inferensi"]:
                st.text(f"• {j}")

        # Tombol Aksi Tambahan
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        col_act1, col_act2, col_act3 = st.columns([1.5, 1.5, 3])
        
        with col_act1:
            can_save = hasil["status"] == "success"
            already_saved = bool(st.session_state.last_saved_id)
            if st.button(
                "Tersimpan" if already_saved else "Simpan hasil",
                disabled=not can_save or already_saved
            ):
                record = {
                    "objek": hasil["objek"],
                    "bahan": hasil["frame"]["bahan"],
                    "kondisi": hasil["frame"]["kondisi_kebersihan"],
                    "berbahaya": hasil["frame"]["kandungan_berbahaya"],
                    "kategori": hasil["kategori"],
                    "aturan": hasil["aturan_id"],
                    "alasan": hasil["alasan"]
                }
                saved = save_record(record)
                st.session_state.last_saved_id = saved.get("id")
                st.success("Hasil berhasil disimpan ke dalam riwayat.")

            if not can_save:
                st.caption("Hasil perlu klarifikasi dan tidak dapat disimpan.")
            elif already_saved:
                st.caption("Hasil ini sudah tersimpan di riwayat.")

        with col_act2:
            if st.button("Identifikasi Sampah Lain"):
                st.session_state.hasil_identifikasi = None
                st.rerun()


# ==============================================================================
# HALAMAN 3: RIWAYAT
# ==============================================================================
elif st.session_state.active_page == "Riwayat":
    st.title("Riwayat Identifikasi")
    st.write("Catatan identifikasi sampah yang tersimpan secara lokal di sistem.")

    riwayat = load_history()

    if not riwayat:
        st.info("Belum ada riwayat identifikasi yang tersimpan. Hasil identifikasi yang disimpan akan muncul di halaman ini.")
    else:
        # Fitur Pencarian
        kata_kunci = st.text_input("Cari riwayat berdasarkan nama objek sampah:", placeholder="Ketik nama objek...")
        data_tampil = search_records(kata_kunci) if kata_kunci else riwayat
        
        st.caption(f"Menampilkan {len(data_tampil)} dari total {len(riwayat)} data riwayat.")

        if not data_tampil:
            st.warning("Tidak ditemukan data riwayat yang sesuai dengan kata kunci pencarian.")
        else:
            # Tampilan Daftar Riwayat dengan Tombol Hapus Satuan
            for idx, item in enumerate(data_tampil):
                rec_id = item.get("id", f"idx-{idx}")
                waktu = item.get("timestamp", "-")
                objek = item.get("objek", "-")
                bahan_item = item.get("bahan", "-")
                kondisi_item = item.get("kondisi", "-")
                kategori_item = item.get("kategori", "-")
                aturan_item = item.get("aturan", "-")
                alasan_item = item.get("alasan", "")

                objek_html = html.escape(str(objek))
                waktu_html = html.escape(str(waktu))
                bahan_html = html.escape(str(bahan_item))
                kondisi_html = html.escape(str(kondisi_item))
                kategori_html = html.escape(str(kategori_item))
                aturan_html = html.escape(str(aturan_item))
                alasan_html = html.escape(str(alasan_item))

                col_item1, col_item2 = st.columns([5, 1])
                with col_item1:
                    st.markdown(
                        f"""
                        <div class="waste-card" style="margin-bottom: 8px; padding: 12px;">
                            <strong>{objek_html}</strong> &nbsp;|&nbsp;
                            <span style="color: #64748b;">{waktu_html}</span><br>
                            <small>Bahan: <strong>{bahan_html}</strong> &nbsp;•&nbsp; Kondisi: <strong>{kondisi_html}</strong> &nbsp;•&nbsp; Kategori: <strong>{kategori_html}</strong> &nbsp;•&nbsp; Aturan: <code>{aturan_html}</code></small><br>
                            <small style="color: #475569;">Alasan: {alasan_html}</small>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col_item2:
                    st.write("")
                    if st.button("Hapus", key=f"del_{rec_id}"):
                        delete_record_by_id(rec_id)
                        st.success(f"Data '{objek}' berhasil dihapus.")
                        st.rerun()

        st.markdown("---")
        
        # Fitur Hapus Seluruh Riwayat dengan Konfirmasi
        st.markdown("##### Hapus Seluruh Riwayat")
        konfirmasi_semua = st.checkbox(
            "Saya yakin ingin menghapus seluruh data riwayat secara permanen.",
            key="confirm_clear_history"
        )
        if st.button("Hapus Seluruh Riwayat"):
            if konfirmasi_semua:
                if clear_history():
                    st.session_state.reset_clear_confirmation = True
                    st.success("Seluruh riwayat identifikasi telah berhasil dibersihkan.")
                    st.rerun()
                else:
                    st.error("Riwayat gagal dibersihkan. Silakan coba lagi.")
            else:
                st.warning("Silakan centang kotak konfirmasi terlebih dahulu sebelum menghapus seluruh riwayat.")


# ==============================================================================
# HALAMAN 4: PANDUAN PEMILAHAN
# ==============================================================================
elif st.session_state.active_page == "Panduan Pemilahan":
    st.title("Panduan Pemilahan Sampah")
    st.write("Panduan praktis untuk mengenali dan memilah 4 kategori sampah di lingkungan sehari-hari.")

    st.markdown("---")

    # Kategori 1: Organik
    st.markdown(
        """
        <div class="waste-card">
            <div class="waste-card-header">1. Sampah Organik</div>
            <p><strong>Karakteristik:</strong> Berasal dari sisa makhluk hidup (tumbuhan, hewan) dan memiliki sifat mudah terurai secara alami oleh mikroorganisme tanah.</p>
            <p><strong>Contoh Sampah:</strong></p>
            <ul>
                <li>Sisa makanan, nasi, sayuran basi, dan lauk pauk.</li>
                <li>Kulit buah, ampas kelapa, ampas kopi, dan ampas teh.</li>
                <li>Daun kering, ranting kecil, rumput taman, dan bunga layu.</li>
            </ul>
            <p><strong>Langkah Pemilahan & Penanganan:</strong></p>
            <ul>
                <li>Tiriskan sisa kuah atau cairan makanan sebelum dimasukkan ke wadah organik.</li>
                <li>Jangan mencampur sampah organik dengan plastik pembungkus atau styrofoam.</li>
                <li>Dapat diolah menjadi pupuk kompos mandiri, dimasukkan ke lubang biopori, atau komposter rumah tangga.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Kategori 2: Anorganik Daur Ulang
    st.markdown(
        """
        <div class="waste-card">
            <div class="waste-card-header">2. Sampah Anorganik Daur Ulang</div>
            <p><strong>Karakteristik:</strong> Sampah benda padat tak bernyawa yang memiliki nilai daur ulang ekonomi jika dalam keadaan bersih dan kering.</p>
            <p><strong>Contoh Sampah:</strong></p>
            <ul>
                <li>Kardus tebal, kotak karton, kertas HVS, koran, dan majalah.</li>
                <li>Botol plastik PET bening (air mineral/jus), botol detergen HDPE, galon plastik.</li>
                <li>Kaleng minuman aluminium, kaleng susu logam, sendok garpu logam bekas.</li>
                <li>Botol kaca minuman dan toples kaca dalam kondisi utuh.</li>
            </ul>
            <p><strong>Langkah Pemilahan & Penanganan:</strong></p>
            <ul>
                <li><strong>Bersihkan:</strong> Bilas sisa minuman atau kotoran yang menempel dan keringkan.</li>
                <li><strong>Pipihkan:</strong> Remas botol plastik atau lipat kardus untuk menghemat ruang penyimpanan.</li>
                <li><strong>Pilah:</strong> Pisahkan antara kertas, plastik, kaca, dan logam sebelum disetor ke Bank Sampah atau pengepul.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Kategori 3: Limbah Khusus (B3)
    st.markdown(
        """
        <div class="waste-card">
            <div class="waste-card-header">3. Limbah Khusus (Bahan Berbahaya dan Beracun)</div>
            <p><strong>Karakteristik:</strong> Sampah yang mengandung senyawa kimia beracun, logam berat, zat korosif, atau zat mudah meledak/terbakar.</p>
            <p><strong>Contoh Sampah:</strong></p>
            <ul>
                <li>Baterai bekas (batu baterai jam, remote, aki kendaraan, baterai gawai).</li>
                <li>Lampu neon, bohlam lampu, dan tabung lampu bekas.</li>
                <li>Obat-obatan kedaluwarsa atau sisa obat medis rumah tangga.</li>
                <li>Kemasan sisa pestisida, insektisida semprot, thinner, dan kaleng cat.</li>
            </ul>
            <p><strong>Langkah Pemilahan & Penanganan:</strong></p>
            <ul>
                <li><strong>Pisahkan Secara Ketat:</strong> Jangan pernah mencampur limbah B3 dengan sampah dapur atau plastik biasa.</li>
                <li><strong>Wadah Aman:</strong> Simpan di wadah khusus yang tertutup dan jauh dari jangkauan anak-anak.</li>
                <li><strong>Serahkan ke Fasilitas Resmi:</strong> Buang ke drop point limbah B3 pemerintah daerah atau pengelola berlisensi.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Kategori 4: Residu
    st.markdown(
        """
        <div class="waste-card">
            <div class="waste-card-header">4. Sampah Residu</div>
            <p><strong>Karakteristik:</strong> Sampah yang tidak dapat diolah kembali karena telah terkontaminasi berat, tercemar lemak/minyak, atau belum memiliki teknologi daur ulang yang ekonomis.</p>
            <p><strong>Contoh Sampah:</strong></p>
            <ul>
                <li>Tisu bekas kotor dan kapas wajah bekas.</li>
                <li>Plastik sachet multilayer (bungkus kopi sachet, kemasan snack berminyak).</li>
                <li>Pembalut wanita dan popok bayi sekali pakai (diapers).</li>
                <li>Styrofoam kotor sisa makanan dan puntung rokok.</li>
            </ul>
            <p><strong>Langkah Pemilahan & Penanganan:</strong></p>
            <ul>
                <li>Bungkus dengan rapi dan rapat agar tidak menimbulkan bau atau tercecer.</li>
                <li>Buang ke tempat sampah residu untuk diangkut oleh dinas kebersihan menuju TPA berizin.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==============================================================================
# HALAMAN 5: TENTANG SISTEM
# ==============================================================================
elif st.session_state.active_page == "Tentang Sistem":
    st.title("Tentang Smart Waste AI")
    st.write("Informasi arsitektur kecerdasan artifisial, metode representasi pengetahuan, dan tujuan akademik proyek.")

    st.markdown("---")

    st.markdown("##### 1. Tujuan Pembuatan Aplikasi")
    st.write(
        """
        Smart Waste AI dibuat sebagai proyek kelompok mahasiswa Informatika untuk mata kuliah 
        **Kecerdasan Artifisial (Artificial Intelligence)** dengan tema **Green Technology**. 
        Aplikasi ini mendemonstrasikan penerapan nyata Sistem Berbasis Pengetahuan (*Knowledge-Based Expert System*) 
        dalam membantu memecahkan permasalahan lingkungan hidup, khususnya kesalahan pemilahan sampah.
        """
    )

    st.markdown("##### 2. Representasi Pengetahuan yang Digunakan")
    st.write(
        """
        Sistem mengintegrasikan tiga bentuk representasi pengetahuan utama:
        
        1. **Ontologi & Semantic Network:**
           Memodelkan taksonomi sampah, sifat keteruraian hayati dari jenis bahan dasar, 
           serta relasi semantik (*merupakan_jenis*, *memerlukan_kondisi*, *dapat_ditangani_dengan*).
           
        2. **Frame (Slot and Filler):**
           Struktur data formal untuk menampung seluruh atribut karakteristik sampah dari pengguna, 
           terdiri atas slot: `objek`, `bahan`, `kondisi_kebersihan`, `sifat_terurai`, `kandungan_berbahaya`, 
           `penerimaan_daur_ulang`, dan `kategori_hasil`.
           
        3. **Basis Aturan IF–THEN:**
           Kumpulan aturan inferensi logis (R1 sampai R6 serta aturan penanganan plastik yang ditolak fasilitas) 
           yang menghubungkan premis kondisi dengan kesimpulan kategori sampah dan saran penanganannya.
        """
    )

    st.markdown("##### 3. Metode Inferensi Forward Chaining")
    st.write(
        """
        Aplikasi menerapkan penalaran maju (**Forward Chaining**):
        
        - **Pengumpulan Fakta:** Data karakteristik masukan pengguna dimasukkan ke dalam memori kerja (*Working Memory*).
        - **Pencocokan Aturan:** Mesin inferensi mencocokkan fakta dengan premis aturan dengan memprioritaskan 
          keselamatan (aturan limbah khusus B3 diperiksa terlebih dahulu), diikuti aturan validasi informasi, 
          aturan residu, aturan organik, dan aturan daur ulang kertas serta plastik.
        - **Pemicuan Aturan:** Aturan pertama yang seluruh premisnya terpenuhi akan terpicu (*fired*).
        - **Penarikan Kesimpulan:** Kategori hasil ditetapkan ke dalam Frame, disertai alasan logis dan saran penanganan.
        """
    )

    st.markdown("##### 4. Keterkaitan dengan Sasaran Pembangunan Berkelanjutan (SDGs)")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown(
            """
            <div class="waste-card">
                <strong>SDG 11: Kota dan Komunitas yang Berkelanjutan</strong>
                <p style="margin-top: 6px; font-size: 0.9rem;">
                Target 11.6: Mengurangi dampak lingkungan perkotaan per kapita dengan memberi perhatian khusus 
                pada pengelolaan sampah. Pemilahan yang benar di hulu mengurangi timbunan sampah liar di perkotaan.
                </p>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with col_s2:
        st.markdown(
            """
            <div class="waste-card">
                <strong>SDG 12: Konsumsi dan Produksi yang Bertanggung Jawab</strong>
                <p style="margin-top: 6px; font-size: 0.9rem;">
                Target 12.5: Mengurangi timbulan sampah secara substansial melalui pencegahan, pengurangan, 
                daur ulang, dan penggunaan kembali material bernilai ekonomis.
                </p>
            </div>
            """, 
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.info(
        "Catatan Transparansi: Smart Waste AI beroperasi murni menggunakan basis pengetahuan aturan logis "
        "(Knowledge-Based System & Forward Chaining). Aplikasi ini tidak menggunakan Computer Vision "
        "atau Machine Learning hitam (black-box), sehingga seluruh alur penalaran dapat ditelusuri dan dipertanggungjawabkan secara ilmiah."
    )
