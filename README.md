# Sistem Triase FAQ Beasiswa (Sprint 1)

Proyek ini merupakan purwarupa *core logic* (otak sistem) berbasis AI untuk melakukan triase otomatis terhadap pertanyaan pendaftar beasiswa. Sistem mengekstrak informasi penting ke dalam format JSON yang terstruktur guna mengurangi beban penanganan pertanyaan berulang bagi pengelola informasi.

---

## 📂 Struktur Direktori Proyek

proyek-faq-beasiswa-tim3/
│
├── core.py             # Modul otak sistem (System Prompt, API Call, Parsing JSON)
├── .env                # Berkas kredensial lokal (Wajib dijaga rahasia, tidak di-commit)
├── .env.example        # Berkas templat variabel lingkungan
├── .gitignore          # Pengaman berkas sensitif, venv, dan cache
├── requirements.txt    # Daftar pustaka/dependensi Python
└── README.md           # Dokumentasi resmi proyek