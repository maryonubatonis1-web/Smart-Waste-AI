"""
Modul Representasi Pengetahuan berbasis Frame untuk Smart Waste AI.
Frame digunakan untuk menyimpan slot atribut dari objek sampah yang dianalisis.
"""

from knowledge.ontology import get_default_biodegradability


def create_waste_frame(
    objek, 
    bahan, 
    kondisi_kebersihan, 
    kandungan_berbahaya, 
    penerimaan_daur_ulang="Diterima",
    informasi_tambahan=""
):
    """
    Membuat instance Frame karakteristik sampah berdasarkan input pengguna.
    Slot 'sifat_terurai' diisi secara otomatis dari ontologi bahan.
    Slot 'kategori_hasil' bernilai None sebelum proses inferensi dijalankan.
    """
    sifat_terurai = get_default_biodegradability(bahan)
    
    frame = {
        "objek": str(objek).strip(),
        "bahan": str(bahan).strip(),
        "kondisi_kebersihan": str(kondisi_kebersihan).strip(),
        "sifat_terurai": sifat_terurai,
        "kandungan_berbahaya": str(kandungan_berbahaya).strip(),
        "penerimaan_daur_ulang": str(penerimaan_daur_ulang).strip(),
        "informasi_tambahan": str(informasi_tambahan).strip(),
        "kategori_hasil": None
    }
    return frame


def update_frame_category(frame, kategori):
    """Memperbarui slot kategori_hasil setelah aturan inferensi terpicu."""
    frame["kategori_hasil"] = kategori
    return frame
