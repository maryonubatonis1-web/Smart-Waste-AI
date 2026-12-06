# Smart Waste AI – Sistem AI untuk Menentukan Jenis dan Penanganan Sampah

Proyek Kelompok Mahasiswa Informatika – Mata Kuliah **Kecerdasan Artifisial (Artificial Intelligence)**  
Tema Besar: **Green Technology & Sustainable Waste Management**

---

## 1. Deskripsi Proyek

**Smart Waste AI** adalah aplikasi web berbasis kecerdasan artifisial (Knowledge-Based System / Rule-Based Expert System) yang membantu pengguna menentukan kategori sampah dan saran penanganannya secara terstruktur.

Identifikasi dilakukan berdasarkan karakteristik sampah yang dimasukkan:
- Nama objek sampah
- Jenis bahan (Organik, Plastik, Kertas, Logam, Kaca, Baterai, Lainnya)
- Kondisi kebersihan (Bersih, Kotor, Basah, Berminyak, Tidak diketahui)
- Kandungan berbahaya (Ya, Tidak, Tidak diketahui)
- Informasi tambahan (opsional)
- Penerimaan fasilitas daur ulang setempat (Diterima, Ditolak, Belum diketahui)

Sistem menggunakan penalaran logis **Forward Chaining** berbasis fakta dan basis aturan **IF–THEN**, bukan penentuan acak atau probabilitas machine learning hitam (*black-box*). Seluruh penalaran dapat ditelusuri secara ilmiah untuk kebutuhan akademik.

### Dukungan Terhadap Sustainable Development Goals (SDGs):
- **SDG 11 (Sustainable Cities and Communities):** Target 11.6 yaitu mengurangi dampak lingkungan perkotaan melalui pemilahan sampah tepat guna dari sumbernya.
- **SDG 12 (Responsible Consumption and Production):** Target 12.5 yaitu pengurangan timbulan sampah melalui pencegahan, daur ulang material, dan pemilahan residu.

---

## 2. 4 Kategori Hasil Identifikasi

1. **Organik:** Sampah biologis yang mudah terurai secara alami (*biodegradable*), seperti sisa makanan, kulit buah, dan daun kering.
2. **Anorganik Daur Ulang:** Sampah material bernilai ekonomis dalam kondisi bersih yang diterima industri/fasilitas daur ulang, seperti botol plastik bersih, kardus kering, kaleng logam, dan kaca.
3. **Limbah Khusus:** Sampah bahan berbahaya dan beracun (B3) yang wajib dipisahkan secara ketat demi keselamatan, seperti baterai bekas, lampu neon, dan obat kedaluwarsa.
4. **Residu:** Sampah yang tidak dapat didaur ulang atau terkontaminasi minyak/kotoran berat, seperti tisu bekas kotor, kemasan sachet berlapis, dan plastik yang ditolak fasilitas daur ulang.
*(Jika karakteristik tidak memadai, sistem menjalankan aturan R6 untuk meminta klarifikasi tanpa menebak secara acak).*

---

## 3. Representasi Pengetahuan

Sistem menerapkan tiga model representasi pengetahuan:

1. **Ontologi & Semantic Network (`knowledge/ontology.py`):**
   - Mendefinisikan konsep kategori sampah, sifat keteruraian (*biodegradability*), dan relasi semantik (*merupakan_jenis*, *memerlukan_kondisi*, *dapat_ditangani_dengan*).
2. **Frame (`knowledge/frames.py`):**
   - Menggunakan model slot-and-filler untuk menampung karakteristik sampah:
     - `objek`
     - `bahan`
     - `kondisi_kebersihan`
     - `sifat_terurai`
     - `kandungan_berbahaya`
     - `penerimaan_daur_ulang`
     - `kategori_hasil`
3. **Basis Aturan IF–THEN (`knowledge/rules.py`):**
   - **R5 (Prioritas Keselamatan):** IF objek berupa baterai/lampu/obat ATAU bahan baterai ATAU beracun THEN kategori = Limbah Khusus.
   - **R6 (Validasi Informasi):** IF informasi tidak cukup atau ambigu THEN minta klarifikasi (tidak memaksakan hasil).
   - **R_PLASTIK_DITOLAK (Aturan Tambahan):** IF bahan berupa plastik AND penerimaan fasilitas daur ulang = Ditolak THEN kategori = Residu.
   - **R4 (Residu / Terkontaminasi):** IF objek tisu kotor ATAU kemasan sangat kotor / berminyak ATAU kertas kotor THEN kategori = Residu.
   - **R1 (Organik Alami):** IF sisa makanan ATAU daun kering ATAU bahan organik tidak berbahaya THEN kategori = Organik.
   - **R2 (Kertas/Kardus Daur Ulang):** IF bahan kertas/kardus AND kondisi bersih dan kering THEN kategori = Anorganik Daur Ulang.
   - **R3 (Plastik Daur Ulang):** IF bahan plastik AND kondisi bersih AND diterima fasilitas daur ulang THEN kategori = Anorganik Daur Ulang.
   - **R_EXTRA_ANORGANIK (Aturan Tambahan):** IF bahan berupa logam atau kaca AND kondisi bersih THEN kategori = Anorganik Daur Ulang.

---

## 4. Alur Inferensi Forward Chaining (`core/inference.py`)

Proses inferensi berjalan secara bertahap:
1. **Penerimaan Masukan:** Mengambil fakta karakteristik sampah dari form pengguna.
2. **Pembentukan Frame:** Membentuk slot atribut objek dan mengisi nilai default sifat keteruraian dari ontologi.
3. **Pemuatan Fakta (Working Memory):** Memuat fakta ke dalam basis kerja sistem.
4. **Pencocokan Aturan (Matching):** Mengevaluasi aturan dengan urutan prioritas: R5 (keamanan B3) $\rightarrow$ R6 (kelengkapan) $\rightarrow$ R_PLASTIK_DITOLAK $\rightarrow$ R4 (residu) $\rightarrow$ R1 (organik) $\rightarrow$ R2 (kertas) $\rightarrow$ R3 (plastik) $\rightarrow$ R_EXTRA_ANORGANIK (logam/kaca).
5. **Pemicuan Aturan (Firing):** Aturan pertama yang seluruh premisnya cocok akan terpicu.
6. **Kesimpulan & Pembaruan Frame:** Menetapkan `kategori_hasil` pada Frame dan menyusun alasan penalaran serta saran penanganan.

---

## 5. Struktur Folder Proyek

```text
Smart-Waste-AI/
│
├── app.py                  # Antarmuka web Streamlit (5 halaman navigasi)
├── requirements.txt        # Dependensi library (streamlit, pandas)
├── README.md               # Dokumentasi lengkap sistem
├── test_app.py             # Skrip pengujian otomatis 17 skenario
│
├── knowledge/              # Basis Pengetahuan
│   ├── ontology.py         # Ontologi, taksonomi 4 kategori, dan Semantic Network
│   ├── frames.py           # Struktur Frame (slot-and-filler)
│   └── rules.py            # Aturan IF–THEN (R1-R6, aturan tambahan plastik & logam/kaca)
│
├── core/                   # Mesin Inferensi AI
│   └── inference.py        # Forward Chaining Engine & pelacak jejak inferensi
│
├── data/                   # Penyimpanan Data Persisten
│   └── history.json        # Berkas riwayat identifikasi JSON
│
└── utils/                  # Utilitas Sistem
    └── storage.py          # Modul load, save, delete satuan, search, dan clear riwayat
```

---

## 6. Navigasi Aplikasi Web (5 Halaman)

1. **Beranda:** Penjelasan Smart Waste AI, ringkasan 4 kategori sampah, alur kerja sistem, hubungan SDG 11 & 12, ringkasan riwayat nyata, dan tombol pintas ke halaman Identifikasi.
2. **Identifikasi Sampah:** Formulir input karakteristik, mesin inferensi Forward Chaining, tampilan hasil ramah pengguna, ringkasan slot Frame, jejak penalaran, tombol simpan riwayat, dan tombol identifikasi baru.
3. **Riwayat:** Menampilkan daftar riwayat dari `history.json`, filter pencarian berdasarkan nama objek, tombol hapus satu data spesifik, dan tombol hapus seluruh riwayat dengan konfirmasi.
4. **Panduan Pemilahan:** Edukasi praktis 4 kategori sampah (Organik, Anorganik Daur Ulang, Limbah Khusus, Residu) beserta contoh konkret dan langkah pemilahannya.
5. **Tentang Sistem:** Dokumentasi ilmiah sistem berbasis aturan, penjelasan metode representasi pengetahuan, Forward Chaining, dan catatan transparansi (tanpa klaim palsu Computer Vision/Machine Learning).

---

## 7. Cara Menjalankan Aplikasi

### Langkah 1: Buka Terminal / PowerShell
Masuk ke direktori proyek:
```bash
cd "d:\SEMESTER 3\Smart-Waste-AI"
```

### Langkah 2: Install Dependensi (jika belum)
```bash
pip install -r requirements.txt
```

### Langkah 3: Jalankan Aplikasi Streamlit
```bash
streamlit run app.py
```
Aplikasi akan terbuka otomatis di peramban web pada alamat:  
`http://localhost:8501`

---

## 8. Hasil Pengujian Otomatis (`test_app.py`)

Pengujian otomatis mencakup 17 skenario (9 skenario utama aturan, 3 kasus khusus/ketidakpastian, dan 5 operasi penyimpanan JSON):

| No | Kategori Uji | Deskripsi Skenario | Hasil Aktual | Status |
|:--:|:---|:---|:---:|:---:|
| 1 | Skenario Inti 1 | Sisa makanan (Organik, Basah) | Organik (R1) | **PASSED** |
| 2 | Skenario Inti 2 | Daun kering (Organik, Bersih) | Organik (R1) | **PASSED** |
| 3 | Skenario Inti 3 | Botol plastik bersih & diterima fasilitas | Anorganik Daur Ulang (R3) | **PASSED** |
| 4 | Skenario Inti 4 | Kardus bersih dan kering | Anorganik Daur Ulang (R2) | **PASSED** |
| 5 | Skenario Inti 5 | Tisu bekas yang kotor | Residu (R4) | **PASSED** |
| 6 | Skenario Inti 6 | Baterai bekas (Limbah B3) | Limbah Khusus (R5) | **PASSED** |
| 7 | Skenario Inti 7 | Objek ambigu / tidak jelas ("?") | Perlu Klarifikasi (R6) | **PASSED** |
| 8 | Skenario Inti 8 | Baterai remote (kondisi tak diketahui) | Limbah Khusus (R5) | **PASSED** |
| 9 | Skenario Inti 9 | Plastik sachet (ditolak fasilitas setempat) | Residu (R_PLASTIK_DITOLAK) | **PASSED** |
| 10 | Kasus Khusus | Input nama sampah kosong | Perlu Klarifikasi (R6) | **PASSED** |
| 11 | Kasus Khusus | Objek tidak dikenal / abstrak | Perlu Klarifikasi (R6) | **PASSED** |
| 12 | Kasus Khusus | Fakta bertentangan (lampu neon diklaim bersih/non-bahaya) | Limbah Khusus (R5) | **PASSED** |
| 13 | Operasi JSON | Pembacaan riwayat saat data kosong | List kosong [] | **PASSED** |
| 14 | Operasi JSON | Penyimpanan record dengan ID & Timestamp | 2 record tersimpan | **PASSED** |
| 15 | Operasi JSON | Pencarian record kata kunci "pisang" | 1 data ditemukan | **PASSED** |
| 16 | Operasi JSON | Penghapusan satu data spesifik berdasarkan ID | Data terhapus | **PASSED** |
| 17 | Operasi JSON | Pembersihan seluruh riwayat secara permanen | Riwayat kosong | **PASSED** |

**Tingkat Keberhasilan:** 17/17 (100% SUKSES).
