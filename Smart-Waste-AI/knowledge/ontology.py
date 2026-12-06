"""
Modul Ontologi dan Semantic Network untuk Smart Waste AI.
Menyimpan konsep, taksonomi kategori sampah, relasi semantik, dan karakteristik dasar bahan.
"""

# 1. Definisi 4 Kategori Utama Sampah
KATEGORI_SAMPAH = {
    "Organik": {
        "deskripsi": "Sampah yang berasal dari sisa makhluk hidup dan mudah terurai secara alami.",
        "contoh": ["Sisa makanan", "Daun kering", "Kulit buah", "Sayuran busuk"],
        "penanganan_utama": "Pengomposan atau biopori jika kondisi memungkinkan."
    },
    "Anorganik Daur Ulang": {
        "deskripsi": "Sampah anorganik bernilai ekonomis yang dapat diproses kembali oleh industri daur ulang.",
        "contoh": ["Botol plastik bersih", "Kardus kering", "Kaleng logam", "Botol kaca"],
        "penanganan_utama": "Bersihkan, keringkan, dan pisahkan sesuai jenis bahan untuk bank sampah."
    },
    "Limbah Khusus": {
        "deskripsi": "Limbah berbahaya dan beracun (B3) atau memerlukan penanganan khusus terpisah.",
        "contoh": ["Baterai bekas", "Lampu neon/bohlam", "Obat kedaluwarsa", "Kemasan pestisida/kimia"],
        "penanganan_utama": "Pisahkan dari sampah biasa dan serahkan ke fasilitas B3 atau drop point resmi."
    },
    "Residu": {
        "deskripsi": "Sampah yang tidak dapat didaur ulang, tercemar berat, atau berbahaya jika diolah sembarangan.",
        "contoh": ["Tisu bekas kotor", "Plastik kemasan berminyak", "Pembalut/popok bekas", "Stirofoam kotor"],
        "penanganan_utama": "Kemas rapat dan buang melalui jalur pengangkutan residu ke TPA berizin."
    }
}

# 2. Relasi Default Sifat Keteruraian Berdasarkan Jenis Bahan
SIFAT_TERURAI_BAHAN = {
    "Organik": "Mudah Terurai (Biodegradable)",
    "Plastik": "Sulit Terurai (Non-biodegradable)",
    "Kertas": "Dapat Terurai Bertahap / Dapat Didaur Ulang",
    "Logam": "Tidak Dapat Terurai / Dapat Dilebur Ulang",
    "Kaca": "Tidak Dapat Terurai / Dapat Didaur Ulang",
    "Baterai": "Berbahaya / Mengandung Logam Berat",
    "Lainnya": "Bervariasi / Perlu Diperiksa"
}

# 3. Semantic Network (Jaringan Semantik Hubungan Antara Objek, Bahan, Sifat, dan Penanganan)
SEMANTIC_NETWORK = [
    {"subjek": "Sisa Makanan", "relasi": "merupakan_jenis", "objek": "Sampah Organik"},
    {"subjek": "Daun Kering", "relasi": "merupakan_jenis", "objek": "Sampah Organik"},
    {"subjek": "Sampah Organik", "relasi": "memiliki_sifat", "objek": "Mudah Terurai"},
    {"subjek": "Sampah Organik", "relasi": "dapat_ditangani_dengan", "objek": "Pengomposan"},

    {"subjek": "Kertas & Kardus", "relasi": "memerlukan_kondisi", "objek": "Bersih dan Kering"},
    {"subjek": "Plastik Daur Ulang", "relasi": "memerlukan_kondisi", "objek": "Bersih dan Diterima Fasilitas"},
    {"subjek": "Anorganik Daur Ulang", "relasi": "dapat_ditangani_dengan", "objek": "Fasilitas Daur Ulang / Bank Sampah"},

    {"subjek": "Tisu Bekas Kotor", "relasi": "merupakan_jenis", "objek": "Sampah Residu"},
    {"subjek": "Kemasan Berminyak", "relasi": "merupakan_jenis", "objek": "Sampah Residu"},
    {"subjek": "Sampah Residu", "relasi": "memiliki_sifat", "objek": "Terkontaminasi / Sulit Diproses"},
    {"subjek": "Sampah Residu", "relasi": "dapat_ditangani_dengan", "objek": "Pengelolaan Residu ke TPA"},

    {"subjek": "Baterai Bekas", "relasi": "merupakan_jenis", "objek": "Limbah B3 Khusus"},
    {"subjek": "Lampu Bekas", "relasi": "merupakan_jenis", "objek": "Limbah B3 Khusus"},
    {"subjek": "Obat Kedaluwarsa", "relasi": "merupakan_jenis", "objek": "Limbah B3 Khusus"},
    {"subjek": "Limbah Khusus", "relasi": "memiliki_sifat", "objek": "Berbahaya bagi Lingkungan dan Kesehatan"},
    {"subjek": "Limbah Khusus", "relasi": "dapat_ditangani_dengan", "objek": "Penanganan Fasilitas B3 Berlisensi"}
]


def get_default_biodegradability(bahan):
    """Mengembalikan sifat keteruraian default dari suatu bahan berdasarkan ontologi."""
    return SIFAT_TERURAI_BAHAN.get(bahan, "Tidak Diketahui")


def get_category_info(kategori):
    """Mengambil informasi detail kategori sampah dari ontologi."""
    return KATEGORI_SAMPAH.get(kategori, None)
