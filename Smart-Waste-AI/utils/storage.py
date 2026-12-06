"""
Modul penyimpanan riwayat identifikasi ke dalam format JSON.
Dilengkapi fitur penambahan ID unik, pencarian, penghapusan satuan, dan penghapusan seluruh data.
"""

import json
import os
import uuid
from datetime import datetime

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "history.json")


def ensure_storage_exists():
    """Memastikan direktori data dan file history.json sudah ada."""
    dir_name = os.path.dirname(DATA_PATH)
    if not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)
    if not os.path.exists(DATA_PATH):
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)


def load_history():
    """Membaca riwayat identifikasi dari history.json dengan penanganan kesalahan yang aman."""
    ensure_storage_exists()
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, IOError, OSError):
        return []


def save_record(record_data):
    """
    Menyimpan satu record riwayat identifikasi baru.
    Menambahkan timestamp dan id unik secara otomatis jika belum ada.
    Mencegah penyimpanan duplikat persis secara berturut-turut.
    """
    ensure_storage_exists()
    history = load_history()
    
    # Tambahkan ID unik untuk mempermudah penghapusan satuan
    if "id" not in record_data or not record_data["id"]:
        record_data["id"] = str(uuid.uuid4())[:8]

    # Tambahkan metadata waktu jika belum ada
    if "timestamp" not in record_data or not record_data["timestamp"]:
        record_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    # Validasi pencegahan duplikat langsung berturut-turut
    if history:
        top = history[0]
        if (top.get("objek") == record_data.get("objek") and
            top.get("kategori") == record_data.get("kategori") and
            top.get("aturan") == record_data.get("aturan")):
            return top
            
    history.insert(0, record_data)  # Record terbaru di paling awal
    
    try:
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4, ensure_ascii=False)
    except (IOError, OSError):
        pass
        
    return record_data


def delete_record_by_id(record_id):
    """Menghapus satu data riwayat berdasarkan ID."""
    ensure_storage_exists()
    history = load_history()
    awal = len(history)
    history = [r for r in history if str(r.get("id")) != str(record_id)]
    
    if len(history) < awal:
        try:
            with open(DATA_PATH, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=4, ensure_ascii=False)
            return True
        except (IOError, OSError):
            return False
    return False


def search_records(query):
    """Mencari riwayat berdasarkan kata kunci nama objek."""
    history = load_history()
    if not query or not str(query).strip():
        return history
    q = str(query).strip().lower()
    return [r for r in history if q in str(r.get("objek", "")).lower()]


def clear_history():
    """Mengosongkan seluruh riwayat identifikasi."""
    ensure_storage_exists()
    try:
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)
        return True
    except (IOError, OSError):
        return False
