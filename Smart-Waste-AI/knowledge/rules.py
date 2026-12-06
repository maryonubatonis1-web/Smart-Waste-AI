"""
Modul Aturan IF-THEN untuk Smart Waste AI.
Mendefinisikan aturan dasar R1 sampai R6 serta aturan tambahan yang terdokumentasi secara transparan.
"""

# Saran penanganan standar berdasarkan kategori sampah
SARAN_PENANGANAN = {
    "Organik": (
        "Dapat diolah menjadi kompos jika sesuai kondisi (misalnya melalui pembuatan "
        "pupuk kompos mandiri, komposter rumahan, atau lubang biopori)."
    ),
    "Anorganik Daur Ulang": (
        "Bersihkan dari sisa kotoran, keringkan, dan pilah sesuai jenis bahan. "
        "Serahkan ke bank sampah atau fasilitas daur ulang terdekat. "
        "Catatan: penerimaan bahan tertentu bergantung pada fasilitas daur ulang setempat."
    ),
    "Limbah Khusus": (
        "Pisahkan secara ketat dari sampah rumah tangga biasa. Simpan di tempat yang aman "
        "dan serahkan ke fasilitas pengelolaan limbah B3 atau drop point resmi yang sesuai."
    ),
    "Residu": (
        "Kemas dengan rapi dan buang melalui jalur pengelolaan sampah residu yang berlaku "
        "menuju Tempat Pemrosesan Akhir (TPA)."
    ),
    "Perlu Klarifikasi": (
        "Informasi karakteristik sampah belum memadai. Silakan lengkapi atau perjelas nama sampah, "
        "jenis bahan, kondisi kebersihan, atau potensi kandungan berbahayanya agar sistem dapat menentukan kategori."
    )
}

# Basis Aturan Pengetahuan (Rules)
RULES = [
    {
        "id": "R5",
        "nama": "Aturan Limbah Khusus / B3 (Prioritas Keselamatan)",
        "deskripsi": (
            "IF objek berupa baterai, lampu bekas, atau obat kedaluwarsa "
            "ATAU bahan berupa baterai ATAU mengandung zat berbahaya "
            "THEN kategori = Limbah Khusus"
        ),
        "target_kategori": "Limbah Khusus",
        "alasan": (
            "Objek mengandung bahan berbahaya, racun, atau logam berat (B3) yang berisiko "
            "mencemari lingkungan dan membahayakan petugas kebersihan jika dicampur dengan sampah biasa."
        )
    },
    {
        "id": "R6",
        "nama": "Aturan Validasi Kelengkapan Informasi",
        "deskripsi": (
            "IF informasi karakteristik sampah belum cukup atau nama tidak jelas "
            "THEN sistem meminta informasi tambahan dan tidak memaksakan hasil identifikasi"
        ),
        "target_kategori": "Perlu Klarifikasi",
        "alasan": (
            "Data masukan pengguna tidak memiliki informasi yang cukup untuk ditarik kesimpulan "
            "secara logis tanpa menimbulkan risiko kesalahan pemilahan."
        )
    },
    {
        "id": "R4",
        "nama": "Aturan Sampah Residu / Terkontaminasi",
        "deskripsi": (
            "IF objek berupa tisu bekas kotor atau kemasan sangat kotor / berminyak "
            "ATAU bahan kertas dalam kondisi kotor/rusak yang tidak layak daur ulang "
            "THEN kategori = Residu"
        ),
        "target_kategori": "Residu",
        "alasan": (
            "Material telah terkontaminasi oleh minyak, lemak, cairan biologis, atau kotoran berat sehingga "
            "seratnya rusak dan tidak dapat didaur ulang maupun dikomposkan secara aman."
        )
    },
    {
        "id": "R1",
        "nama": "Aturan Sampah Organik Alami",
        "deskripsi": (
            "IF objek merupakan sisa makanan atau daun kering "
            "ATAU bahan berupa Organik dengan kondisi tidak berbahaya "
            "THEN kategori = Organik"
        ),
        "target_kategori": "Organik",
        "alasan": (
            "Objek merupakan bahan biologis alami yang mudah terurai (biodegradable) "
            "oleh mikroorganisme tanah."
        )
    },
    {
        "id": "R2",
        "nama": "Aturan Daur Ulang Kertas dan Kardus",
        "deskripsi": (
            "IF bahan berupa kertas atau kardus AND kondisi bersih dan kering "
            "THEN kategori = Anorganik Daur Ulang"
        ),
        "target_kategori": "Anorganik Daur Ulang",
        "alasan": (
            "Serat selulosa pada kertas dan kardus masih dalam kondisi baik, kering, dan bersih "
            "sehingga memiliki nilai ekonomi tinggi untuk didaur ulang."
        )
    },
    {
        "id": "R3",
        "nama": "Aturan Daur Ulang Plastik",
        "deskripsi": (
            "IF bahan berupa plastik AND kondisi bersih AND diterima fasilitas daur ulang "
            "THEN kategori = Anorganik Daur Ulang"
        ),
        "target_kategori": "Anorganik Daur Ulang",
        "alasan": (
            "Plastik dalam keadaan bersih dan memenuhi standar penerimaan fasilitas daur ulang "
            "dapat dicacah dan diolah kembali menjadi biji plastik daur ulang."
        )
    },
    {
        "id": "R_PLASTIK_DITOLAK",
        "nama": "Aturan Tambahan: Plastik Ditolak Fasilitas Daur Ulang",
        "deskripsi": (
            "IF bahan berupa plastik AND penerimaan fasilitas daur ulang = Ditolak "
            "THEN kategori = Residu"
        ),
        "target_kategori": "Residu",
        "alasan": (
            "Meskipun material berupa plastik, jenis kemasan atau plastik ini tidak diterima oleh "
            "fasilitas pengolahan daur ulang setempat sehingga harus dialihkan ke jalur sampah residu."
        )
    },
    {
        "id": "R_EXTRA_ANORGANIK",
        "nama": "Aturan Tambahan: Logam dan Kaca Bersih",
        "deskripsi": (
            "IF bahan berupa logam atau kaca AND kondisi bersih "
            "THEN kategori = Anorganik Daur Ulang"
        ),
        "target_kategori": "Anorganik Daur Ulang",
        "alasan": (
            "Bahan kaca dan logam dalam keadaan bersih memiliki nilai daur ulang tinggi dan dapat dilebur kembali."
        )
    }
]


def get_rule_by_id(rule_id):
    """Mengambil definisi aturan berdasarkan ID."""
    for rule in RULES:
        if rule["id"] == rule_id:
            return rule
    return None
