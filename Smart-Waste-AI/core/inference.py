"""
Modul Mesin Inferensi Forward Chaining untuk Smart Waste AI.
Menjalankan penalaran berbasis fakta dan aturan IF-THEN secara bertahap dan terstruktur.
"""

from knowledge.frames import create_waste_frame, update_frame_category
from knowledge.rules import RULES, SARAN_PENANGANAN, get_rule_by_id


def forward_chaining_identify(
    nama_objek, 
    bahan, 
    kondisi, 
    kandungan_berbahaya, 
    penerimaan_daur_ulang="Diterima",
    informasi_tambahan="",
    dapat_didaur_ulang_lokal=None
):
    """
    Menjalankan proses inferensi Forward Chaining.
    
    Urutan proses:
    1. Menerima data karakteristik sampah dari pengguna.
    2. Membentuk Frame representasi pengetahuan.
    3. Memeriksa fakta yang tersedia (Working Memory).
    4. Memeriksa aturan R1 sampai R6 serta aturan tambahan yang relevan.
    5. Menentukan aturan yang sesuai (fired rule).
    6. Menghasilkan kategori sampah dan memperbarui slot Frame.
    7. Mengembalikan hasil komprehensif, alasan penalaran, dan saran penanganan.
    """
    
    # Normalisasi parameter penerimaan daur ulang (mendukung backward compatibility boolean)
    status_penerimaan = str(penerimaan_daur_ulang).strip()
    if dapat_didaur_ulang_lokal is not None:
        if dapat_didaur_ulang_lokal is True:
            status_penerimaan = "Diterima"
        elif dapat_didaur_ulang_lokal is False:
            status_penerimaan = "Ditolak"
            
    if status_penerimaan not in ["Diterima", "Ditolak", "Belum diketahui"]:
        status_penerimaan = "Diterima"

    # 1 & 2. Inisialisasi Frame
    frame = create_waste_frame(
        objek=nama_objek,
        bahan=bahan,
        kondisi_kebersihan=kondisi,
        kandungan_berbahaya=kandungan_berbahaya,
        penerimaan_daur_ulang=status_penerimaan,
        informasi_tambahan=informasi_tambahan
    )
    
    # 3. Ekstraksi Fakta Awal ke Working Memory
    objek_clean = str(nama_objek).strip()
    objek_lower = objek_clean.lower()
    info_clean = str(informasi_tambahan).strip().lower()
    gabungan_teks = f"{objek_lower} {info_clean}"
    
    fakta = {
        "nama_objek": objek_clean,
        "nama_lower": objek_lower,
        "gabungan_teks": gabungan_teks,
        "bahan": str(bahan).strip(),
        "kondisi": str(kondisi).strip(),
        "kandungan_berbahaya": str(kandungan_berbahaya).strip(),
        "penerimaan_daur_ulang": status_penerimaan,
        "sifat_terurai": frame["sifat_terurai"],
        "informasi_tambahan": informasi_tambahan
    }
    
    jejak_inferensi = []
    jejak_inferensi.append(
        "Fakta awal dimuat ke Working Memory: "
        f"Objek='{fakta['nama_objek']}', Bahan='{fakta['bahan']}', "
        f"Kondisi='{fakta['kondisi']}', Bahaya='{fakta['kandungan_berbahaya']}', "
        f"FasilitasDaurUlang='{fakta['penerimaan_daur_ulang']}'."
    )
    
    aturan_terpilih = None
    kategori_hasil = None
    alasan_inferensi = ""
    catatan_khusus = ""
    
    # Kata kunci semantik
    KATA_KUNCI_B3 = [
        "baterai", "battery", "aki", "accu", "lampu", "bohlam", "neon", 
        "obat", "kedaluwarsa", "kadaluarsa", "pestisida", "insektisida", 
        "kimia", "racun", "termometer", "merkuri", "oli", "thinner", "cat"
    ]
    
    KATA_KUNCI_ORGANIK = [
        "sisa makanan", "daun", "daun kering", "ranting", "sayur", 
        "sayuran", "buah", "kulit buah", "nasi", "lauk", "tulang", 
        "makanan", "ampas kopi", "ampas teh", "bunga", "kulit telur"
    ]
                          
    KATA_KUNCI_RESIDU = [
        "tisu", "tissue", "pembalut", "popok", "diaper", "diapers", 
        "styrofoam", "stirofoam", "puntung", "puntung rokok", 
        "kemasan sachet", "bungkus snack kotor", "karet bekas"
    ]
                         
    KATA_KUNCI_KERTAS = ["kertas", "kardus", "karton", "buku", "majalah", "koran", "paper", "hvs"]
    KATA_KUNCI_PLASTIK = ["botol plastik", "plastik", "gelas plastik", "jerigen", "galon", "kresek"]

    # 4. Evaluasi Aturan (Matching Phase)
    
    # ATURAN R5: Prioritas Tertinggi (Limbah Khusus / B3)
    jejak_inferensi.append("Memeriksa Aturan R5 (Limbah Khusus / B3)...")
    ada_indikasi_b3 = (
        fakta["kandungan_berbahaya"] == "Ya" or
        fakta["bahan"] == "Baterai" or
        any(k in gabungan_teks for k in KATA_KUNCI_B3)
    )
    
    if ada_indikasi_b3:
        aturan_terpilih = get_rule_by_id("R5")
        kategori_hasil = "Limbah Khusus"
        alasan_inferensi = (
            f"Objek '{objek_clean}' terindikasi mengandung unsur berbahaya/beracun (B3) "
            f"(bahan: {fakta['bahan']}, status bahaya: {fakta['kandungan_berbahaya']}). "
            f"Berdasarkan prinsip kehati-hatian, limbah B3 wajib diprioritaskan untuk penanganan khusus terpisah "
            f"terlepas dari kondisi fisik kebersihannya."
        )
        jejak_inferensi.append("-> Cocok dengan Aturan R5: Fakta memenuhi indikasi Limbah B3 Khusus.")
    
    # ATURAN R6: Validasi Kelengkapan Fakta & Penanganan Ketidakpastian
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan R6 (Kelengkapan Informasi)...")
        nama_kurang_spesifik = (
            len(objek_clean) < 2 or 
            objek_lower in ["?", "-", "sampah", "benda", "barang", "tidak tahu", "unknown", "apa saja"]
        )
        kondisi_tidak_jelas = (
            fakta["kondisi"] == "Tidak diketahui" and 
            fakta["bahan"] in ["Lainnya", "Tidak diketahui"]
        )
        informasi_kurang = (
            nama_kurang_spesifik or
            (fakta["bahan"] == "Lainnya" and fakta["kandungan_berbahaya"] == "Tidak diketahui" and not any(k in gabungan_teks for k in KATA_KUNCI_ORGANIK + KATA_KUNCI_RESIDU + KATA_KUNCI_KERTAS + KATA_KUNCI_PLASTIK)) or
            kondisi_tidak_jelas
        )
        
        if informasi_kurang:
            aturan_terpilih = get_rule_by_id("R6")
            kategori_hasil = "Perlu Klarifikasi"
            alasan_inferensi = (
                "Karakteristik sampah yang dimasukkan belum mencukupi untuk menarik kesimpulan logis yang valid. "
                "Sistem tidak memaksakan penentuan kategori demi mencegah risiko kesalahan pemilahan sampah."
            )
            catatan_khusus = "Mohon lengkapi nama spesifik sampah, bahan dasar, dan kondisinya."
            jejak_inferensi.append("-> Cocok dengan Aturan R6: Informasi fakta tidak mencukupi, memerlukan klarifikasi pengguna.")

    # ATURAN TAMBAHAN: Plastik Ditolak Fasilitas Daur Ulang (R_PLASTIK_DITOLAK)
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan Tambahan (Plastik Ditolak Fasilitas)...")
        adalah_plastik = (
            fakta["bahan"] == "Plastik" or 
            any(k in gabungan_teks for k in KATA_KUNCI_PLASTIK)
        )
        if adalah_plastik and fakta["penerimaan_daur_ulang"] == "Ditolak":
            aturan_terpilih = get_rule_by_id("R_PLASTIK_DITOLAK")
            kategori_hasil = "Residu"
            alasan_inferensi = (
                f"Meskipun objek '{objek_clean}' berbahan plastik, fasilitas daur ulang setempat menolak "
                f"atau tidak memiliki teknologi untuk memproses jenis plastik ini, sehingga wajib dialihkan ke jalur residu."
            )
            catatan_khusus = "Penerimaan daur ulang plastik sangat bergantung pada ketersediaan fasilitas pengolah di wilayah Anda."
            jejak_inferensi.append("-> Cocok dengan Aturan Tambahan R_PLASTIK_DITOLAK: Plastik ditolak fasilitas lokal dialihkan ke residu.")

    # ATURAN R4: Sampah Residu / Terkontaminasi
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan R4 (Sampah Residu)...")
        adalah_objek_residu_kotor = any(k in gabungan_teks for k in KATA_KUNCI_RESIDU)
        kondisi_berminyak = (fakta["kondisi"] == "Berminyak")
        anorganik_terkontaminasi = (
            fakta["bahan"] in ["Kertas", "Plastik"] and 
            fakta["kondisi"] in ["Kotor", "Berminyak"] and
            (adalah_objek_residu_kotor or kondisi_berminyak)
        )
        
        if adalah_objek_residu_kotor or kondisi_berminyak or anorganik_terkontaminasi:
            aturan_terpilih = get_rule_by_id("R4")
            kategori_hasil = "Residu"
            alasan_inferensi = (
                f"Objek '{objek_clean}' terindikasi sebagai material terkontaminasi atau sulit didaur ulang "
                f"(kondisi: {fakta['kondisi']}). Kontaminasi minyak, lemak, atau kotoran merusak nilai serat "
                f"dan sterilitas sehingga tidak layak didaur ulang maupun dikomposkan."
            )
            jejak_inferensi.append("-> Cocok dengan Aturan R4: Material terkontaminasi/residu tidak layak daur ulang.")

    # ATURAN R1: Sampah Organik
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan R1 (Sampah Organik)...")
        adalah_nama_organik = any(k in gabungan_teks for k in KATA_KUNCI_ORGANIK)
        adalah_bahan_organik = (fakta["bahan"] == "Organik")
        
        if adalah_nama_organik or adalah_bahan_organik:
            aturan_terpilih = get_rule_by_id("R1")
            kategori_hasil = "Organik"
            alasan_inferensi = (
                f"Objek '{objek_clean}' (bahan: {fakta['bahan']}) merupakan material biologis alami yang "
                f"mudah terurai (biodegradable). Sangat cocok untuk pengolahan organik seperti pengomposan."
            )
            jejak_inferensi.append("-> Cocok dengan Aturan R1: Objek terverifikasi sebagai bahan organik biodegradable.")

    # ATURAN R2: Kertas dan Kardus Bersih
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan R2 (Kertas & Kardus Daur Ulang)...")
        adalah_kertas_kardus = (
            fakta["bahan"] == "Kertas" or 
            any(k in gabungan_teks for k in KATA_KUNCI_KERTAS)
        )
        
        if adalah_kertas_kardus:
            if fakta["kondisi"] == "Bersih":
                aturan_terpilih = get_rule_by_id("R2")
                kategori_hasil = "Anorganik Daur Ulang"
                alasan_inferensi = (
                    f"Objek '{objek_clean}' berbahan kertas/kardus dalam kondisi bersih dan kering. "
                    f"Serat kertas dalam keadaan prima sehingga sangat layak untuk diproses daur ulang."
                )
                jejak_inferensi.append("-> Cocok dengan Aturan R2: Kertas/kardus bersih dan kering siap daur ulang.")
            else:
                # Kertas dalam kondisi basah atau kotor
                aturan_terpilih = get_rule_by_id("R4")
                kategori_hasil = "Residu"
                alasan_inferensi = (
                    f"Objek berbahan kertas dalam kondisi '{fakta['kondisi']}' mengalami kerusakan serat "
                    f"atau pembusukan sehingga tidak lagi memenuhi standar daur ulang kertas."
                )
                jejak_inferensi.append("-> Dialihkan ke Aturan R4: Kertas rusak karena kotor/basah.")

    # ATURAN R3: Plastik Daur Ulang
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan R3 (Plastik Daur Ulang)...")
        adalah_plastik = (
            fakta["bahan"] == "Plastik" or 
            any(k in gabungan_teks for k in KATA_KUNCI_PLASTIK)
        )
        
        if adalah_plastik:
            if fakta["kondisi"] == "Bersih" and fakta["penerimaan_daur_ulang"] in ["Diterima", "Belum diketahui"]:
                aturan_terpilih = get_rule_by_id("R3")
                kategori_hasil = "Anorganik Daur Ulang"
                alasan_inferensi = (
                    f"Objek '{objek_clean}' berbahan plastik dalam kondisi bersih dan dapat diterima "
                    f"oleh fasilitas daur ulang."
                )
                if fakta["penerimaan_daur_ulang"] == "Belum diketahui":
                    catatan_khusus = "Pastikan jenis plastik (PET, HDPE, dsb.) diterima oleh bank sampah terdekat Anda."
                else:
                    catatan_khusus = "Penerimaan plastik daur ulang bergantung pada jenis polimer dan ketentuan fasilitas setempat."
                jejak_inferensi.append("-> Cocok dengan Aturan R3: Plastik bersih memenuhi kriteria daur ulang.")
            else:
                aturan_terpilih = get_rule_by_id("R4")
                kategori_hasil = "Residu"
                alasan_inferensi = (
                    f"Objek plastik dalam kondisi '{fakta['kondisi']}' tercemar dan tidak memenuhi syarat bersih "
                    f"fasilitas daur ulang, sehingga dialihkan ke residu."
                )
                jejak_inferensi.append("-> Dialihkan ke Aturan R4: Plastik kotor dialihkan ke residu.")

    # ATURAN TAMBAHAN: Logam dan Kaca Bersih (R_EXTRA_ANORGANIK)
    if not aturan_terpilih:
        jejak_inferensi.append("Memeriksa Aturan Tambahan Logam & Kaca...")
        if fakta["bahan"] in ["Logam", "Kaca"]:
            if fakta["kondisi"] == "Bersih":
                aturan_terpilih = get_rule_by_id("R_EXTRA_ANORGANIK")
                kategori_hasil = "Anorganik Daur Ulang"
                alasan_inferensi = (
                    f"Objek berbahan {fakta['bahan'].lower()} dalam kondisi bersih memiliki nilai daur ulang tinggi "
                    f"dan dapat dilebur kembali oleh industri manufaktur."
                )
                jejak_inferensi.append("-> Cocok dengan Aturan R_EXTRA_ANORGANIK: Logam/kaca bersih bernilai daur ulang.")
            else:
                aturan_terpilih = get_rule_by_id("R4")
                kategori_hasil = "Residu"
                alasan_inferensi = (
                    f"Objek {fakta['bahan'].lower()} dalam kondisi kotor/tercemar dialihkan ke residu jika tidak dibersihkan."
                )
                jejak_inferensi.append("-> Dialihkan ke Aturan R4: Logam/kaca tercemar.")

    # Fallback jika tidak ada aturan yang terpicu sama sekali
    if not aturan_terpilih:
        jejak_inferensi.append("Tidak ada aturan spesifik yang cocok. Memicu Aturan R6...")
        aturan_terpilih = get_rule_by_id("R6")
        kategori_hasil = "Perlu Klarifikasi"
        alasan_inferensi = (
            "Kombinasi karakteristik objek dan bahan tidak dapat dipetakan secara pasti ke basis aturan yang ada. "
            "Disarankan untuk melengkapi deskripsi objek sampah."
        )

    # 5 & 6. Pembaruan Frame
    update_frame_category(frame, kategori_hasil)
    
    # 7. Penyiapan Saran Penanganan
    saran = SARAN_PENANGANAN.get(kategori_hasil, "Ikuti petunjuk pengelolaan sampah setempat.")
    if catatan_khusus and kategori_hasil != "Perlu Klarifikasi":
        saran += f" ({catatan_khusus})"
        
    jejak_inferensi.append(f"Hasil Inferensi Selesai: Kategori='{kategori_hasil}', Aturan={aturan_terpilih['id']}.")

    return {
        "status": "clarification_needed" if kategori_hasil == "Perlu Klarifikasi" else "success",
        "objek": objek_clean,
        "kategori": kategori_hasil,
        "alasan": alasan_inferensi,
        "aturan_id": aturan_terpilih["id"],
        "aturan_nama": aturan_terpilih["nama"],
        "aturan_deskripsi": aturan_terpilih["deskripsi"],
        "saran_penanganan": saran,
        "frame": frame,
        "jejak_inferensi": jejak_inferensi,
        "catatan_khusus": catatan_khusus
    }
