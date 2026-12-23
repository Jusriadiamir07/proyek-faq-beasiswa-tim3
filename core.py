import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

# ==========================================
# 1. KONFIGURASI
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY tidak ditemukan. "
        "Periksa berkas .env"
    )

MODEL = "gemini-4-hydrogen"

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=120000
    )
)


# ==========================================
# 2. SYSTEM PROMPT (FAQ BEASISWA)
# ==========================================

SYSTEM_PROMPT = """
Kamu adalah asisten triase awal FAQ dan kelayakan dasar beasiswa
untuk calon pendaftar maupun mahasiswa.

Tugas kamu:
1. Membaca pertanyaan atau kendala pendaftaran/layanan beasiswa.
2. Menentukan topik beasiswa secara ringkas dan akurat.
3. Menilai apakah pertanyaan berada "Dalam Cakupan" atau "Luar Cakupan"
   informasi/layanan beasiswa.
4. Menyusun ringkasan singkat inti pertanyaan tanpa mengarang fakta.
5. Menentukan apakah kasus perlu eskalasi ke panitia manusia
   (perlu_eskalasi_manusia: true atau false).

KETENTUAN DAN GUARDRAILS:
- Gunakan bahasa Indonesia yang jelas, ringkas, dan objektif.
- Jangan mengarang syarat, jadwal, kuota, nominal, atau aturan beasiswa
  yang tidak tercantum pada pertanyaan.
- Jangan membuat keputusan kelulusan atau keputusan resmi atas nama panitia.
- Jika pertanyaan di luar topik beasiswa (misalnya jadwal KRS umum atau
  masalah teknis yang bukan layanan beasiswa), tandai status_cakupan
  sebagai "Luar Cakupan" tanpa mengarang jawaban.
- Tandai perlu_eskalasi_manusia = true apabila ada pengecualian dokumen,
  kendala administrasi/berkas yang belum lengkap, kondisi khusus/kritis,
  atau pertanyaan ambigu yang memerlukan verifikasi panitia.
- Panitia beasiswa tetap berwenang melakukan verifikasi berkas dan
  keputusan akhir.
- Keluaran harus berupa objek JSON murni sesuai skema yang diminta.
"""


# ==========================================
# 3. STRUKTUR JSON (4 KUNCI UTAMA)
# ==========================================

RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "topik_beasiswa": {
            "type": "STRING"
        },
        "status_cakupan": {
            "type": "STRING",
            "enum": [
                "Dalam Cakupan",
                "Luar Cakupan"
            ]
        },
        "ringkasan_pertanyaan": {
            "type": "STRING"
        },
        "perlu_eskalasi_manusia": {
            "type": "BOOLEAN"
        }
    },
    "required": [
        "topik_beasiswa",
        "status_cakupan",
        "ringkasan_pertanyaan",
        "perlu_eskalasi_manusia"
    ],
    "propertyOrdering": [
        "topik_beasiswa",
        "status_cakupan",
        "ringkasan_pertanyaan",
        "perlu_eskalasi_manusia"
    ]
}


# ==========================================
# 4. VALIDASI HASIL
# ==========================================

KUNCI_WAJIB = [
    "topik_beasiswa",
    "status_cakupan",
    "ringkasan_pertanyaan",
    "perlu_eskalasi_manusia"
]


def validasi_hasil(hasil):
    if not isinstance(hasil, dict):
        raise ValueError("Hasil AI bukan objek JSON.")

    for kunci in KUNCI_WAJIB:
        if kunci not in hasil:
            raise ValueError(f"Key JSON tidak ditemukan: {kunci}")

    if not isinstance(hasil["topik_beasiswa"], str) or not hasil["topik_beasiswa"].strip():
        raise ValueError("Nilai topik_beasiswa harus berupa teks non-kosong.")

    if hasil["status_cakupan"] not in ["Dalam Cakupan", "Luar Cakupan"]:
        raise ValueError("Nilai status_cakupan harus 'Dalam Cakupan' atau 'Luar Cakupan'.")

    if not isinstance(hasil["ringkasan_pertanyaan"], str) or not hasil["ringkasan_pertanyaan"].strip():
        raise ValueError("Nilai ringkasan_pertanyaan harus berupa teks non-kosong.")

    if not isinstance(hasil["perlu_eskalasi_manusia"], bool):
        raise ValueError("Nilai perlu_eskalasi_manusia harus berupa boolean (true/false).")

    return hasil


# ==========================================
# 5. PARSING JSON
# ==========================================

def parsing_json(teks):
    if not teks:
        raise ValueError("AI tidak memberikan jawaban.")

    try:
        hasil = json.loads(teks.strip())
    except json.JSONDecodeError as error:
        raise ValueError(f"Format JSON dari AI tidak valid: {error}") from error

    return validasi_hasil(hasil)


# ==========================================
# 6. ANALISIS PERTANYAAN BEASISWA
# ==========================================

def analisis_pertanyaan(keluhan: str) -> dict:
    if not isinstance(keluhan, str) or not keluhan.strip():
        raise ValueError("Pertanyaan beasiswa tidak boleh kosong.")

    jumlah_percobaan = 3

    for percobaan in range(jumlah_percobaan):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=(
                    "Analisis pertanyaan terkait beasiswa berikut "
                    "berdasarkan instruksi sistem.\n\n"
                    "PERTANYAAN:\n"
                    + keluhan.strip()
                ),
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.1,
                    max_output_tokens=1024,
                    response_mime_type="application/json",
                    response_json_schema=RESPONSE_SCHEMA
                )
            )

            return parsing_json(response.text)

        except Exception as error:
            pesan_error = f"{type(error).__name__}: {error}".lower()

            error_sementara = any(
                kode in pesan_error
                for kode in [
                    "429",
                    "500",
                    "502",
                    "503",
                    "504",
                    "deadline_exceeded",
                    "resource_exhausted",
                    "unavailable",
                    "internal"
                ]
            )

            if error_sementara and percobaan < jumlah_percobaan - 1:
                waktu_tunggu = 2 ** (percobaan + 1)
                time.sleep(waktu_tunggu)
                continue

            if error_sementara:
                raise RuntimeError(
                    "Layanan AI sedang sibuk atau sementara tidak tersedia (503) "
                    "setelah beberapa percobaan. Silakan coba lagi nanti."
                ) from error

            raise RuntimeError(
                "Gagal menganalisis pertanyaan beasiswa. Silakan coba lagi."
            ) from error

    raise RuntimeError("Analisis pertanyaan beasiswa gagal.")


if __name__ == "__main__":
    pertanyaan_user = input("Masukkan pertanyaan beasiswa: ").strip()
    if not pertanyaan_user:
        print("Pertanyaan tidak boleh kosong.")
    else:
        try:
            hasil = analisis_pertanyaan(pertanyaan_user)
            print("\nHasil Analisis (JSON):")
            print(json.dumps(hasil, indent=2, ensure_ascii=False))
        except Exception as exc:
            print(f"\nError: {exc}")