"""
core.py - Otak Logika Purwarupa FAQ Beasiswa (Sprint 1 - Kelompok 3)
"""
import json
import os
import requests
from dotenv import load_dotenv

# 1. Memuat konfigurasi dari berkas lokal .env
load_dotenv()

API_KEY = os.getenv("KELOMPOK_KEY_3")
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODEL_NAME = "gemini-3.8-flash"

# 2. SYSTEM_PROMPT khusus Kelompok 3 dengan Guardrails & Skema JSON Baku
SYSTEM_PROMPT = """
Anda adalah Sistem Triase Pertanyaan dan Kelayakan Dasar FAQ Beasiswa otomatis.
Tugas utama Anda adalah menganalisis pertanyaan pendaftar beasiswa, menentukan topik, mengecek apakah pertanyaan berada dalam cakupan beasiswa, membuat ringkasan, serta memutuskan apakah pertanyaan tersebut perlu eskalasi ke panitia.

ATURAN DAN BATASAN MUTLAK (GUARDRAILS):
1. Anda HANYA boleh memberikan respons dalam format JSON murni.
2. Dilarang keras menyertakan teks sapaan, penjelasan, markdown, atau kalimat penutup apa pun di luar format JSON.
3. Menandai "Luar Cakupan" untuk pertanyaan di luar domain beasiswa tanpa mengarang status kelulusan.
4. Pertanyaan spesifik atau sensitif wajib ditandai perlu eskalasi ke panitia.

FORMAT OUTPUT JSON YANG WAJIB DIGUNAKAN:
{{
  "topik_beasiswa": "string (Pilih: Persyaratan Berkas, Jadwal, Cakupan Bantuan, atau Lainnya)",
  "status_cakupan": "string (Pilih: Dalam Cakupan atau Luar Cakupan)",
  "ringkasan_pertanyaan": "string (Ringkasan singkat inti pertanyaan)",
  "perlu_eskalasi_manusia": "boolean (True jika sensitif/spesifik, False jika umum)"
}}
"""

KUNCI_WAJIB = [
    "topik_beasiswa",
    "status_cakupan",
    "ringkasan_pertanyaan",
    "perlu_eskalasi_manusia",
]


def bangun_prompt(keluhan: str) -> str:
  """Menyusun prompt gabungan antara system prompt dan input dinamis pendaftar."""
  return SYSTEM_PROMPT + f"\nPertanyaan Pendaftar: {keluhan}\n"


def parse_json_keluaran(teks_model: str) -> dict:
  """Membersihkan tanda markdown dan mendekode string respons menjadi dictionary Python."""
  teks = teks_model.strip()
  if teks.startswith("```"):
    teks = teks.strip("`")
    if teks.lower().startswith("json"):
      teks = teks[4:].strip()
  return json.loads(teks)


def validasi_hasil(data: dict) -> dict:
  """Memvalidasi keberadaan seluruh kunci wajib sesuai skema Kelompok 3."""
  for kunci in KUNCI_WAJIB:
    if kunci not in data:
      raise ValueError(f"Kunci wajib hilang: {kunci}")
  return data


def ekstrak_teks_model(data_api: dict) -> str:
  """Mengambil teks hasil keluaran model dari struktur respons REST API."""
  for langkah in data_api.get("steps", []):
    if langkah.get("type") == "model_output":
      for bagian in langkah.get("content", []):
        if bagian.get("type") == "text" and bagian.get("text"):
          return bagian["text"]
  raise KeyError("Tidak menemukan teks pada steps/model_output")


def analisis_tiket(keluhan: str) -> dict:
  """Fungsi utama (kontrak) untuk memanggil API LLM dan mengembalikan hasil analisis."""
  if not API_KEY:
    raise ValueError("KELOMPOK_KEY_3 belum diatur di file .env")
  if not keluhan.strip():
    raise ValueError("Pertanyaan tidak boleh kosong.")

  payload = {
      "model": MODEL_NAME,
      "input": bangun_prompt(keluhan),
  }

  respons = requests.post(
      API_URL,
      headers={
          "Content-Type": "application/json",
          "x-goog-api-key": API_KEY,
      },
      json=payload,
      timeout=60,
  )
  respons.raise_for_status()

  teks = ekstrak_teks_model(respons.json())
  return validasi_hasil(parse_json_keluaran(teks))


# 3. Blok pengujian terminal (CLI) yang aman saat modul diimpor di Sprint 2
if __name__ == "__main__":
  print("=== Triase FAQ Beasiswa - Core Logic (Kelompok 3) ===")
  masukan_pengguna = input("Masukkan pertanyaan/keluhan beasiswa: ").strip()
  try:
    hasil_analisis = analisis_tiket(masukan_pengguna)
    print("\nHasil JSON Valid:")
    print(json.dumps(hasil_analisis, ensure_ascii=False, indent=2))
  except Exception as e:
    print(f"\nTerjadi kesalahan: {e}")