import os
import json
import requests
from dotenv import load_dotenv

# 1. Muat kunci rahasia dari file .env
load_dotenv()

# 2. System Prompt khusus FAQ Beasiswa ber-Guardrails
SYSTEM_PROMPT = """Anda adalah Sistem Triase otomatis untuk layanan FAQ Beasiswa.
Tugas utama Anda adalah menganalisis pertanyaan pendaftar dan mengekstrak informasi sesuai skema baku.

ATURAN DAN BATASAN MUTLAK (GUARDRAILS):
- Anda HANYA boleh memberikan respons dalam format JSON murni.
- Dilarang keras menyertakan teks sapaan, penjelasan, atau markdown.
- Jika pertanyaan tidak ada hubungannya dengan beasiswa (misal: jadwal KRS, nilai ujian, cuaca), tandai status_cakupan sebagai "Luar Cakupan" tanpa mengarang jawaban.
- Jika pertanyaan sangat spesifik, menyangkut data sensitif, dokumen pribadi, atau permohonan khusus, tandai perlu_eskalasi_manusia menjadi true.

FORMAT OUTPUT JSON YANG WAJIB DIGUNAKAN:
{
  "topik_beasiswa": "string (Topik utama pertanyaan)",
  "status_cakupan": "string (Pilih salah satu: Dalam Cakupan, Luar Cakupan)",
  "ringkasan_pertanyaan": "string (Inti singkat dari pertanyaan pengguna)",
  "perlu_eskalasi_manusia": boolean (true atau false)
}"""

# 3. Kontrak Fungsi Utama Otak Sistem
def analisis_pertanyaan(keluhan: str) -> dict:
    """Menerima teks pertanyaan pendaftar dan mengembalikan dictionary hasil analisis AI."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur di file .env")

    # Endpoint Interactions API sesuai referensi dokumen terkini
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    
    # Menggabungkan System Prompt dan input dinamis pendaftar
    prompt_lengkap = f"{SYSTEM_PROMPT}\n\nPertanyaan Pengguna: {keluhan}"
    
    payload = {
        "model": "gemini-4-hydrogen",  # Sesuaikan dengan model Flash aktif di akun/kelas Anda
        "input": prompt_lengkap,
    }

    try:
        # Memanggil API nyata dengan timeout
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        data = response.json()
        
        # Mengekstrak teks dari struktur respons Interactions API
        teks_hasil = None
        for langkah in data.get("steps", []):
            if langkah.get("type") == "model_output":
                for bagian in langkah.get("content", []):
                    if bagian.get("type") == "text":
                        teks_hasil = bagian.get("text")
                        break
            if teks_hasil:
                break
                
        if not teks_hasil:
            raise KeyError("Tidak menemukan teks pada respons model.")
            
        # Membersihkan format blok markdown (misal ```json ... ```) jika disertakan oleh model
        teks_hasil = teks_hasil.strip()
        if teks_hasil.startswith("```"):
            teks_hasil = teks_hasil.strip("`")
            if teks_hasil.lower().startswith("json"):
                teks_hasil = teks_hasil[4:].strip()
                
        # Mendekode JSON menjadi dictionary Python
        hasil_dict = json.loads(teks_hasil)
        return hasil_dict
        
    except requests.exceptions.RequestException as e:
        return {"error": f"Koneksi ke AI gagal: {str(e)}"}
    except (KeyError, json.JSONDecodeError, TypeError) as e:
        return {"error": f"Gagal memproses respons AI: {str(e)}"}

# 4. Blok Pengujian Terminal (Hanya berjalan saat file dieksekusi langsung)
if __name__ == "__main__":
    print("=== Sistem Triase FAQ Beasiswa (Uji Terminal) ===")
    teks_input = input("Masukkan pertanyaan beasiswa: ").strip()
    
    if teks_input:
        print("\nMemproses ke AI... Mohon tunggu.\n")
        hasil_akhir = analisis_pertanyaan(teks_input)
        
        print("Keluaran JSON Aktual:")
        print(json.dumps(hasil_akhir, ensure_ascii=False, indent=2))
    else:
        print("Pertanyaan tidak boleh kosong.")