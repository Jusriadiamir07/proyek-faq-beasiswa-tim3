Sistem Triase FAQ Beasiswa (Sprint 1: Core Logic)

Proyek ini merupakan purwarupa core logic (otak sistem) berbasis AI untuk melakukan triase otomatis terhadap pertanyaan pendaftar beasiswa. Sistem ini dirancang untuk mengekstrak informasi penting ke dalam format JSON terstruktur guna mengurangi beban penanganan pertanyaan berulang bagi pengelola informasi, dilengkapi dengan guardrails dan mekanisme human-in-the-loop.

📂 Struktur Direktori Proyek

proyek-faq-beasiswa-tim3/
│
├── core.py             # Modul otak sistem (System Prompt, API Call, Parsing & Validasi JSON)
├── app.py              # ntarmuka pengguna Streamlit yang mengimpor fungsi dari `core.py`
├── .env                # Berkas kredensial lokal (Wajib dijaga rahasia, tidak di-commit ke Git)
├── .env.example        # Berkas templat variabel lingkungan tanpa kunci API asli
├── .gitignore          # Pengaman berkas sensitif (.env), venv, dan cache Python
├── requirements.txt    # Daftar pustaka/dependensi inti Python
└── README.md           # Dokumentasi resmi dan panduan instalasi proyek



🚀 Panduan Instalasi & Konfigurasi Lokal

Ikuti langkah-langkah berikut untuk menyiapkan dan menjalankan proyek ini di komputer lokal Anda:

1. Clone Repositori

Salin repositori ini ke komputer lokal Anda, lalu masuk ke direktori proyek:

git clone https://github.com/Jusriadiamir07/proyek-faq-beasiswa-tim3.git
cd proyek-faq-beasiswa-tim3



2. Buat dan Aktifkan Virtual Environment (venv)

Isolasikan pustaka proyek menggunakan virtual environment agar tidak bentrok dengan proyek lain:

Windows (PowerShell):

python -m venv .venv
.\.venv\Scripts\Activate.ps1



Windows (Command Prompt / CMD):

python -m venv .venv
.venv\Scripts\activate.bat



macOS / Linux:

python3 -m venv .venv
source .venv/bin/activate



3. Instalasi Dependensi

Pasang pustaka inti yang dibutuhkan sistem (requests dan python-dotenv):

pip install -r requirements.txt



4. Konfigurasi Kunci API (.env)

Salin berkas templat .env.example menjadi berkas lokal .env:

Windows (PowerShell / CMD):

copy .env.example .env



macOS / Linux:

cp .env.example .env



Setelah berkas .env terbentuk, buka berkas tersebut dan masukkan kunci API Gemini Anda secara lokal (jangan pernah mengunggah atau menuliskan kunci API asli ke dalam repositori Git):

GEMINI_API_KEY=isi_dengan_api_key_lokal_anda



Cara Menjalankan Uji Coba di Terminal

Pastikan virtual environment (.venv) dalam keadaan aktif, lalu jalankan modul otak sistem langsung melalui terminal:

python core.py



Skema & Contoh Keluaran JSON

Ketika program dijalankan, masukkan teks pertanyaan pendaftar beasiswa pada prompt terminal. Sistem akan memproses masukan dan menghasilkan keluaran JSON dengan 4 kunci wajib:

Contoh Masukan:
Min, berapa minimal syarat IPK untuk mendaftar beasiswa ini?

Contoh Keluaran JSON Valid:

{
  "topik_beasiswa": "Persyaratan IPK",
  "status_cakupan": "Dalam Cakupan",
  "ringkasan_pertanyaan": "Menanyakan persyaratan minimal IPK untuk pendaftaran beasiswa.",
  "perlu_eskalasi_manusia": false
}



Batasan Sistem & Tata Kelola (Guardrails)

Pencegahan Halusinasi: Pertanyaan di luar domain program beasiswa akan otomatis ditandai sebagai "Luar Cakupan" tanpa mengarang informasi kelulusan.

Human-in-the-Loop: Pertanyaan spesifik, sensitif, atau kasus pengecualian (seperti kendala legalisir berkas) akan ditandai "perlu_eskalasi_manusia": true untuk ditinjau langsung oleh panitia.

markdown
### Menjalankan Antarmuka Web (Streamlit — Sprint 2)
Pastikan *virtual environment* (`.venv`) sudah aktif dan dependensi (termasuk `streamlit`) sudah terpasang, lalu jalankan:

bash
streamlit run app.py
