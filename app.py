import streamlit as st
from core import analisis_pertanyaan

st.set_page_config(page_title="Triase FAQ Beasiswa", layout="centered")
st.title("Triase FAQ Beasiswa")
st.caption(
    "Masukkan pertanyaan pendaftar beasiswa. Sistem membantu mengenali topik, "
    "status cakupan, ringkasan, dan kebutuhan eskalasi ke panitia. "
    "Keputusan akhir dan kasus khusus tetap memerlukan tinjauan panitia."
)

with st.sidebar:
    st.header("Petunjuk singkat")
    st.markdown(
        "- Ajukan satu pertanyaan per analisis\n"
        "- Hindari menulis data pribadi sensitif (NIK, nomor rekening, atau password)\n"
        "- Pertanyaan sensitif, pengecualian berkas, atau di luar cakupan perlu ditinjau panitia"
    )

contoh_klik = st.button("Isi contoh pertanyaan")
if contoh_klik:
    st.session_state["input_pertanyaan"] = (
        "Min, IPK saya 3.4, tapi SKTM saya belum dilegalisir karena kantor kelurahan tutup, "
        "apakah masih bisa diproses?"
    )
    st.rerun()

pertanyaan = st.text_area(
    "Pertanyaan pendaftar beasiswa",
    height=130,
    placeholder="Contoh: Berapa minimal syarat IPK untuk mendaftar beasiswa prestasi?",
    key="input_pertanyaan",
)

analisis_klik = st.button("Periksa Pertanyaan", type="primary")

if analisis_klik:
    if not pertanyaan or not pertanyaan.strip():
        st.warning("Pertanyaan tidak boleh kosong. Silakan isi teks pertanyaan terlebih dahulu.")
    else:
        with st.spinner("Menganalisis pertanyaan... mohon tunggu."):
            try:
                hasil = analisis_pertanyaan(pertanyaan.strip())
                if not isinstance(hasil, dict) or "error" in hasil:
                    pesan_err = hasil.get("error") if isinstance(hasil, dict) else "Respons tidak valid."
                    st.error(f"Gagal memproses pertanyaan: {pesan_err}")
                else:
                    st.session_state["hasil_terakhir"] = hasil
            except Exception:
                st.error("Koneksi ke AI gagal atau respons tidak valid. Silakan coba lagi.")

if "hasil_terakhir" in st.session_state:
    hasil = st.session_state["hasil_terakhir"]
    st.subheader("Hasil Triase")

    topik = hasil.get("topik_beasiswa", "Tidak Diketahui")
    cakupan = hasil.get("status_cakupan", "Tidak Diketahui")
    ringkasan = hasil.get("ringkasan_pertanyaan", "Tidak Diketahui")
    eskalasi = bool(hasil.get("perlu_eskalasi_manusia", False))

    c1, c2, c3 = st.columns(3)
    c1.metric("Topik Beasiswa", str(topik))
    c2.metric("Status Cakupan", str(cakupan))
    c3.metric("Perlu Eskalasi", "Ya (Panitia)" if eskalasi else "Tidak")

    st.markdown("**Ringkasan Pertanyaan:**")
    st.write(str(ringkasan))

    if eskalasi or str(cakupan).strip().lower() == "luar cakupan":
        st.info(
            "Perhatian Panitia (Human-in-the-Loop): Pertanyaan ini memerlukan rujukan atau "
            "konfirmasi panitia beasiswa sebelum diberikan tindak lanjut atau keputusan."
        )

    with st.expander("Lihat data teknis (JSON)"):
        st.json(hasil)