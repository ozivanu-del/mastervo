"""Aplikasi web: naskah + voice over -> video motion Henri 9:16."""
import streamlit as st

from pekerjaan import DURASI_MAKS, Antrean

COLAB_VO = "https://colab.research.google.com/github/ozivanu-del/mastervo/blob/main/VO-Henri-Menu-Ekspresi.ipynb"
CONTOH = """Pernah merasa lelah, padahal seharian tidak melakukan apa-apa?
Setiap malam aku scroll HP, melihat hidup orang lain.

[warung, duduk] Suatu sore, seorang teman mengajakku duduk di warung kopi."""
LABEL = """
Tempat, pose, emosi, dan benda dipilih otomatis dari kata-kata di naskah. Kalau ingin menentukan sendiri,
tulis label dalam kurung siku di awal baris. Label tidak muncul di subtitle.
Contoh: `[warung, menyapa, senang] Halo, apa kabar?`

| | Label yang bisa dipakai |
|---|---|
| **Tempat** | kamar, pagi, jalan, taman, teras, tamu, warung, kantor, senja, fajar, pondok, malam |
| **Pose Henri** | menyapa, menjelaskan, ide, berpikir, laptop, kotak, antar, berhasil, berdoa, dada, tunjuk, bahu, lesu, panik, ketiduran |
| **Adegan** | berdiri, dekat, duduk, berjalan, teman, hp, ramai, kasur, meja, kursi kosong |
| **Emosi** | netral, sedih, lelah, kaget, senang, senyum, tenang |
| **Benda** | chat, hati, patah, jam, kalender, rumah, uang, kopi, koper, tanya, masjid, bunga, bintang, gunung, awan, centang, silang, orang, buku, api, matahari, follow, bagikan, tanpa benda |
| **Cuaca** | hujan, salju |
| **Tokoh** | henri, pegawai, bos |

**Tokoh:** tanpa label, pemerannya Henri. Tulis dua tokoh untuk menampilkan keduanya, misalnya
`[kantor, henri, bos, meja, kaget] Bosnya datang.` Tokoh pertama yang memakai pose dan emosinya. Kalau menulis dua emosi atau dua pose,
yang kedua untuk tokoh kedua. Dua tokoh bisa dipakai di adegan berdiri, dekat, teman, berjalan, meja, dan kursi kosong.

- `datang`: tokoh berjalan masuk dari kanan. Kalau ada dua tokoh, yang masuk tokoh kedua.
- `bicara`: mulut tokoh pertama bergerak. Tanpa label ini hanya mulut Henri yang bergerak, karena suaranya milik Henri.

**Jam:** kalimat seperti "Jam sembilan, ..." otomatis menampilkan jam pukul 9.00. Bisa juga ditulis sendiri: `jam 9`, `jam 15.30`.

**Pindah baris** untuk memisahkan kalimat, dan **beri baris kosong** untuk ganti bagian cerita.
"""

st.set_page_config(page_title="Video Motion Henri", page_icon="🎬")


@st.cache_resource
def antrean():
    return Antrean()


def lama(detik):
    m, d = divmod(round(detik), 60)
    return f"{m} menit {d} detik" if m else f"{d} detik"


def tampilkan_hasil(k):
    if k.galat:
        st.error(k.galat)
        if k.rincian:
            with st.expander("Rincian untuk dikirim ke Claude"):
                st.code(k.rincian)
    for p in k.peringatan:
        st.warning(p)
    if k.hasil.exists():
        st.success(f"Video siap: {lama(k.durasi)}, {k.hasil.stat().st_size / 1e6:.0f} MB.")
        _, tengah, _ = st.columns([1, 2, 1])
        tengah.video(str(k.hasil))
        with open(k.hasil, "rb") as f:
            st.download_button("Unduh video", f, file_name=k.nama + ".mp4", mime="video/mp4", type="primary",
                               width="stretch", on_click="ignore")
        st.caption("Segera unduh, karena video tidak disimpan permanen. Nyalakan label konten AI saat memposting di TikTok.")
    if k.pratinjau.exists():
        with st.expander("Pratinjau adegan", expanded=not k.hasil.exists()):
            st.image(str(k.pratinjau))
            st.caption("Kalau ada adegan yang kurang pas, tambahkan label di naskah, lalu klik tombolnya lagi.")
            st.dataframe([{"No": a["no"], "Mulai (detik)": round(a["mulai"], 1), "Tempat": a["tempat"],
                           "Tokoh": a.get("tokoh", "henri") + (f" + {a['teman']['tokoh']}" if a.get("teman") else ""), "Adegan": a["tata"],
                           "Pose": a["pose"], "Emosi": a["emosi"], "Benda": ", ".join(b[0] for b in a["benda"]), "Teks": a["teks"]}
                          for a in k.adegan], hide_index=True)


@st.fragment(run_every=2)
def pantau(k):
    if k.selesai:
        st.rerun()                       # muat ulang seluruh halaman supaya pemantauan berhenti
    sisa = k.sisa_detik()
    st.progress(k.persen / 100, f"{k.tahap}..." + (f" {k.persen}%" if k.mulai_render else "") + (f", sekitar {lama(sisa)} lagi" if sisa else ""))
    st.caption("Halaman ini boleh ditutup. Simpan alamat (link) halamannya untuk kembali melihat hasilnya.")


st.title("Video Motion Henri")
st.write(f"Tempel naskah, unggah voice over, lalu unduh video 9:16. Belum punya audionya? [Buat voice over di Colab]({COLAB_VO}).")

with st.form("isian"):
    naskah = st.text_area("Naskah", height=260, placeholder=CONTOH, help="Kata-katanya harus sama dengan isi audio, supaya subtitle pas.")
    audio = st.file_uploader(f"Voice over (maksimal {DURASI_MAKS // 60} menit)", type=["mp3", "wav", "m4a"])
    kiri, kanan = st.columns(2)
    judul = kiri.text_input("Judul di adegan pertama", "RUANG SINGGAH")
    akun = kanan.text_input("Nama akun", "@ruangsinggahku1")
    penutup = kiri.text_input("Tulisan penutup", "Tulis di komentar")
    nama = kanan.text_input("Nama file", "Video-Henri")
    efek = st.checkbox("Tambahkan efek suara", True)
    kiri, kanan = st.columns(2)
    lihat = kiri.form_submit_button("Lihat pratinjau", width="stretch")
    buat = kanan.form_submit_button("Buat video", type="primary", width="stretch")

with st.expander("Cara mengatur adegan sendiri"):
    st.markdown(LABEL)

if lihat or buat:
    if not naskah.strip():
        st.error("Naskahnya masih kosong.")
    elif not audio:
        st.error("Unggah dulu file voice over-nya.")
    else:
        k = antrean().tambah(naskah=naskah, audio=audio.getvalue(), judul=judul, akun=akun, penutup=penutup, efek=efek, nama=nama, render=buat)
        st.query_params["video"] = k.id

if id_ := st.query_params.get("video"):
    k = antrean().ambil(id_)
    if k is None:
        st.info("Hasil sebelumnya sudah terhapus. Silakan buat videonya lagi.")
    elif k.selesai:
        tampilkan_hasil(k)
    else:
        pantau(k)
