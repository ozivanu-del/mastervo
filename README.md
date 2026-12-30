# Master VO Henri

Alurnya: buat voice over di Colab, lalu jadikan video di aplikasi web.

1. **Voice over:** [buka notebook di Colab](https://colab.research.google.com/github/ozivanu-del/mastervo/blob/main/VO-Henri-Menu-Ekspresi.ipynb), pilih GPU T4, jalankan, lalu unduh MP3-nya.
2. **Video:** buka aplikasi web, tempel naskah yang sama, unggah MP3 tadi, klik **Buat video**, lalu unduh hasilnya.

## Aplikasi web video motion

Memasang di [Streamlit Community Cloud](https://share.streamlit.io) (gratis, cukup sekali):

1. Masuk dengan akun GitHub, klik **Create app**, lalu pilih bahwa aplikasinya sudah ada.
2. Isi repository `ozivanu-del/mastervo`, branch `main`, dan file `streamlit_app.py`.
3. Di **Advanced settings**, pilih Python 3.12, lalu simpan dan jalankan.

Setiap perubahan di `main` otomatis masuk ke aplikasi. Naskah dan audio yang diunggah tidak disimpan ke repo ini, dan hasil video di server hanya sementara.

Menjalankan di komputer sendiri: pasang ffmpeg dan cairo, lalu `pip install -r requirements.txt` dan `streamlit run streamlit_app.py`.

| Berkas | Isi |
|---|---|
| `streamlit_app.py` | Tampilan aplikasi |
| `pekerjaan.py` | Antrean dan proses pembuatan video |
| `mesin/` | Mesin gambar, subtitle, dan efek suara. Asalnya dari `Video-Motion-Henri-v2.ipynb`, jadi perubahan di sini tidak ikut ke notebook |
| `huruf/` | Huruf Poppins (lisensi OFL) |

## Notebook

Klik tautan untuk membuka versi terbaru langsung di Google Colab.

| Notebook | Kegunaan | Buka |
|---|---|---|
| `VO-Henri-Menu-Ekspresi.ipynb` | Membuat voice over dengan suara sendiri, ekspresi diketik di naskah seperti `[haru, pelan]` (perlu GPU T4) | [Buka di Colab](https://colab.research.google.com/github/ozivanu-del/mastervo/blob/main/VO-Henri-Menu-Ekspresi.ipynb) |
| `Video-Motion-Henri-v2.ipynb` | Mengubah naskah dan audio menjadi video 9:16 | [Buka di Colab](https://colab.research.google.com/github/ozivanu-del/mastervo/blob/main/Video-Motion-Henri-v2.ipynb) |

- Setelah ada update, buka lagi dari tautan di atas. Tab Colab yang sudah terbuka tidak ikut berubah.
- Naskah yang diketik di Colab tidak tersimpan ke GitHub. Simpan salinannya sendiri.
- Jangan unggah rekaman suara ke repo ini. Rekaman dipilih dari komputer saat notebook dijalankan.
