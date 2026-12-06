"""
Skrip Pengujian Otomatis Komprehensif untuk Smart Waste AI.
Menguji 9 Skenario Utama, Kasus Khusus/Edge Cases, serta Pengujian Penyimpanan JSON.
"""

from core.inference import forward_chaining_identify
from utils.storage import (
    load_history, 
    save_record, 
    delete_record_by_id, 
    clear_history, 
    search_records
)


def run_all_tests():
    print("=" * 75)
    print("MEMULAI PENGUJIAN OTOMATIS SISTEM SMART WASTE AI")
    print("=" * 75)

    passed_count = 0
    total_tests = 0

    # =========================================================================
    # BAGIAN 1: PENGUJIAN 9 SKENARIO UTAMA
    # =========================================================================
    print("\n--- BAGIAN 1: PENGUJIAN 9 SKENARIO UTAMA ATURAN INFERENSI ---")

    core_scenarios = [
        {
            "id": 1,
            "nama": "Sisa makanan",
            "bahan": "Organik",
            "kondisi": "Basah",
            "berbahaya": "Tidak",
            "penerimaan": "Diterima",
            "expected_kategori": "Organik",
            "expected_rule": "R1"
        },
        {
            "id": 2,
            "nama": "Daun kering",
            "bahan": "Organik",
            "kondisi": "Bersih",
            "berbahaya": "Tidak",
            "penerimaan": "Diterima",
            "expected_kategori": "Organik",
            "expected_rule": "R1"
        },
        {
            "id": 3,
            "nama": "Botol plastik bersih",
            "bahan": "Plastik",
            "kondisi": "Bersih",
            "berbahaya": "Tidak",
            "penerimaan": "Diterima",
            "expected_kategori": "Anorganik Daur Ulang",
            "expected_rule": "R3"
        },
        {
            "id": 4,
            "nama": "Kardus bersih dan kering",
            "bahan": "Kertas",
            "kondisi": "Bersih",
            "berbahaya": "Tidak",
            "penerimaan": "Diterima",
            "expected_kategori": "Anorganik Daur Ulang",
            "expected_rule": "R2"
        },
        {
            "id": 5,
            "nama": "Tisu bekas yang kotor",
            "bahan": "Kertas",
            "kondisi": "Kotor",
            "berbahaya": "Tidak",
            "penerimaan": "Ditolak",
            "expected_kategori": "Residu",
            "expected_rule": "R4"
        },
        {
            "id": 6,
            "nama": "Baterai bekas",
            "bahan": "Baterai",
            "kondisi": "Kotor",
            "berbahaya": "Ya",
            "penerimaan": "Ditolak",
            "expected_kategori": "Limbah Khusus",
            "expected_rule": "R5"
        },
        {
            "id": 7,
            "nama": "?",
            "bahan": "Lainnya",
            "kondisi": "Kotor",
            "berbahaya": "Tidak diketahui",
            "penerimaan": "Belum diketahui",
            "expected_kategori": "Perlu Klarifikasi",
            "expected_rule": "R6"
        },
        {
            "id": 8,
            "nama": "Baterai bekas remote",
            "bahan": "Lainnya",
            "kondisi": "Tidak diketahui",
            "berbahaya": "Tidak diketahui",
            "penerimaan": "Belum diketahui",
            "expected_kategori": "Limbah Khusus",
            "expected_rule": "R5"
        },
        {
            "id": 9,
            "nama": "Plastik sachet",
            "bahan": "Plastik",
            "kondisi": "Bersih",
            "berbahaya": "Tidak",
            "penerimaan": "Ditolak",
            "expected_kategori": "Residu",
            "expected_rule": "R_PLASTIK_DITOLAK"
        }
    ]

    for sc in core_scenarios:
        total_tests += 1
        res = forward_chaining_identify(
            nama_objek=sc["nama"],
            bahan=sc["bahan"],
            kondisi=sc["kondisi"],
            kandungan_berbahaya=sc["berbahaya"],
            penerimaan_daur_ulang=sc["penerimaan"]
        )
        kat_ok = (res["kategori"] == sc["expected_kategori"])
        rule_ok = (res["aturan_id"] == sc["expected_rule"])

        if kat_ok and rule_ok:
            passed_count += 1
            print(f"  [PASSED] Skenario #{sc['id']}: '{sc['nama']}' -> Kategori: {res['kategori']} (Aturan: {res['aturan_id']})")
        else:
            print(f"  [FAILED] Skenario #{sc['id']}: '{sc['nama']}' -> Harap: {sc['expected_kategori']}/{sc['expected_rule']}, Hasil: {res['kategori']}/{res['aturan_id']}")

    # =========================================================================
    # BAGIAN 2: PENGUJIAN KASUS KHUSUS (INPUT KOSONG, TIDAK DIKENAL, KONFLIK)
    # =========================================================================
    print("\n--- BAGIAN 2: PENGUJIAN KASUS KHUSUS & KETIDAKPASTIAN ---")

    # Kasus A: Input Kosong
    total_tests += 1
    res_empty = forward_chaining_identify(
        nama_objek="",
        bahan="Lainnya",
        kondisi="Tidak diketahui",
        kandungan_berbahaya="Tidak diketahui"
    )
    if res_empty["kategori"] == "Perlu Klarifikasi" and res_empty["aturan_id"] == "R6":
        passed_count += 1
        print("  [PASSED] Input Kosong ditangani dengan aman -> Aturan R6 (Perlu Klarifikasi)")
    else:
        print(f"  [FAILED] Input Kosong tidak ditangani dengan benar: {res_empty}")

    # Kasus B: Input Tidak Dikenal / Objek Abstrak
    total_tests += 1
    res_unknown = forward_chaining_identify(
        nama_objek="benda misterius x",
        bahan="Lainnya",
        kondisi="Tidak diketahui",
        kandungan_berbahaya="Tidak diketahui"
    )
    if res_unknown["kategori"] == "Perlu Klarifikasi" and res_unknown["aturan_id"] == "R6":
        passed_count += 1
        print("  [PASSED] Input Tidak Dikenal ditangani secara objektif -> Aturan R6 (Perlu Klarifikasi)")
    else:
        print(f"  [FAILED] Input Tidak Dikenal gagal: {res_unknown}")

    # Kasus C: Informasi Bertentangan (Lampu neon / merkuri tetapi diklaim Bersih & Tidak Berbahaya)
    # Sistem wajib mengutamakan aturan keselamatan B3 (R5)
    total_tests += 1
    res_conflict = forward_chaining_identify(
        nama_objek="Lampu neon bekas pecah",
        bahan="Kaca",
        kondisi="Bersih",
        kandungan_berbahaya="Tidak"
    )
    if res_conflict["kategori"] == "Limbah Khusus" and res_conflict["aturan_id"] == "R5":
        passed_count += 1
        print("  [PASSED] Informasi Bertentangan: Objek B3 ('Lampu neon') diprioritaskan sebagai Limbah Khusus (R5)")
    else:
        print(f"  [FAILED] Prioritas B3 gagal pada kasus bertentangan: {res_conflict}")

    # =========================================================================
    # BAGIAN 3: PENGUJIAN PENYIMPANAN DAN MANAJEMEN RIWAYAT (JSON)
    # =========================================================================
    print("\n--- BAGIAN 3: PENGUJIAN PENYIMPANAN RIWAYAT (JSON STORAGE) ---")

    # 1. Bersihkan riwayat awal untuk pengujian
    clear_history()
    
    # 2. Pengujian Riwayat Kosong
    total_tests += 1
    h_empty = load_history()
    if isinstance(h_empty, list) and len(h_empty) == 0:
        passed_count += 1
        print("  [PASSED] Riwayat Kosong: load_history() mengembalikan list kosong [] tanpa error.")
    else:
        print("  [FAILED] Riwayat Kosong mengembalikan data tidak valid.")

    # 3. Pengujian Penyimpanan JSON (save_record)
    total_tests += 1
    rec1 = {
        "objek": "Botol air mineral PET",
        "bahan": "Plastik",
        "kondisi": "Bersih",
        "berbahaya": "Tidak",
        "kategori": "Anorganik Daur Ulang",
        "aturan": "R3",
        "alasan": "Plastik bersih layak daur ulang"
    }
    saved_rec1 = save_record(rec1)
    
    rec2 = {
        "objek": "Kulit pisang",
        "bahan": "Organik",
        "kondisi": "Basah",
        "berbahaya": "Tidak",
        "kategori": "Organik",
        "aturan": "R1",
        "alasan": "Bahan organik mudah terurai"
    }
    saved_rec2 = save_record(rec2)

    h_after_save = load_history()
    if len(h_after_save) == 2 and "id" in saved_rec1 and "timestamp" in saved_rec1:
        passed_count += 1
        print(f"  [PASSED] Penyimpanan JSON: Berhasil menyimpan {len(h_after_save)} data dengan ID & Timestamp.")
    else:
        print(f"  [FAILED] Penyimpanan JSON gagal: {h_after_save}")

    # 4. Pengujian Pencarian Riwayat (search_records)
    total_tests += 1
    search_res = search_records("pisang")
    if len(search_res) == 1 and search_res[0]["objek"] == "Kulit pisang":
        passed_count += 1
        print("  [PASSED] Pencarian Riwayat: Berhasil menemukan objek berdasarkan kata kunci 'pisang'.")
    else:
        print(f"  [FAILED] Pencarian Riwayat gagal: {search_res}")

    # 5. Pengujian Penghapusan Satuan (delete_record_by_id)
    total_tests += 1
    id_to_del = saved_rec1["id"]
    del_ok = delete_record_by_id(id_to_del)
    h_after_del = load_history()
    if del_ok and len(h_after_del) == 1 and h_after_del[0]["id"] == saved_rec2["id"]:
        passed_count += 1
        print("  [PASSED] Penghapusan Satuan: Berhasil menghapus 1 data spesifik berdasarkan ID.")
    else:
        print(f"  [FAILED] Penghapusan satuan gagal.")

    # 6. Pengujian Penghapusan Seluruh Riwayat (clear_history)
    total_tests += 1
    clear_ok = clear_history()
    h_final = load_history()
    if clear_ok and len(h_final) == 0:
        passed_count += 1
        print("  [PASSED] Penghapusan Seluruh Riwayat: Berhasil mengosongkan riwayat secara tuntas.")
    else:
        print("  [FAILED] Pembersihan riwayat gagal.")

    # =========================================================================
    # REKAPITULASI HASIL
    # =========================================================================
    print("\n" + "=" * 75)
    print(f"HASIL AKHIR PENGUJIAN: {passed_count}/{total_tests} PENGUJIAN BERHASIL (PASSED).")
    print("=" * 75)

    assert passed_count == total_tests, f"Terdapat {total_tests - passed_count} pengujian yang gagal!"
    print("STATUS SISTEM: 100% SUKSES DAN TERVERIFIKASI.")


if __name__ == "__main__":
    run_all_tests()
