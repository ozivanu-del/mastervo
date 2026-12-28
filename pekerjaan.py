"""Menjalankan mesin video di latar belakang, supaya render tetap jalan walau halaman dimuat ulang."""
import json, os, re, secrets, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path

AKAR = Path(__file__).resolve().parent
MESIN = AKAR / "mesin"
RUANG = Path(tempfile.gettempdir()) / "video-henri"
DURASI_MAKS = 5 * 60          # detik
UMUR_MAKS = 3 * 3600          # hasil lama dihapus setelah 3 jam
PROSES = "2"                  # Streamlit Community Cloud memberi paling banyak 2 inti


class Gagal(Exception):
    """Pesan yang boleh ditampilkan apa adanya ke pengguna."""


def bersihkan_naskah(teks):
    """Tanda *penekanan* dari notebook voice over tidak ikut tampil di subtitle."""
    return teks.replace("*", "").strip()


def nama_aman(nama):
    return re.sub(r"[^\w -]", "", nama).strip() or "Video-Henri"


def _lingkungan():
    """Daftarkan huruf Poppins dari repo tanpa memasangnya ke sistem."""
    RUANG.mkdir(parents=True, exist_ok=True)
    atur = RUANG / "fonts.conf"
    isi = ('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
           f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{AKAR / "huruf"}</dir>'
           f'<cachedir>{RUANG / "cache-huruf"}</cachedir></fontconfig>')
    if not atur.exists() or atur.read_text(encoding="utf-8") != isi:
        atur.write_text(isi, encoding="utf-8")
    return {**os.environ, "FONTCONFIG_FILE": str(atur), "HENRI_PROSES": PROSES, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}


def _jalankan(perintah, tiap_baris=None):
    p = subprocess.Popen([str(x) for x in perintah], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         text=True, encoding="utf-8", errors="replace", env=_lingkungan())
    catatan = []
    for baris in p.stdout:
        catatan.append(baris)
        if tiap_baris:
            tiap_baris(baris)
    kode = p.wait()
    tulisan = "".join(catatan)
    if kode:
        pesan = [b for b in tulisan.splitlines() if b.startswith("❌")]
        if pesan:
            raise Gagal(pesan[-1].removeprefix("❌").strip())
        raise RuntimeError(f"kode {kode}\n{tulisan[-3000:]}")
    return tulisan


class Pekerjaan:
    def __init__(self, naskah, audio, judul, akun, penutup, efek, nama, render):
        self.id = secrets.token_urlsafe(12)
        self.naskah, self.audio = bersihkan_naskah(naskah), audio
        self.judul, self.akun, self.penutup, self.efek = judul, akun, penutup, efek
        self.nama, self.render = nama_aman(nama), render
        self.dibuat = time.time()
        self.selesai_pada = self.mulai_render = None
        self.tahap, self.persen = "Menunggu giliran", 0
        self.peringatan, self.adegan, self.durasi = [], [], 0
        self.galat = self.rincian = None
        self.folder = RUANG / self.id
        self.pratinjau, self.hasil = self.folder / "pratinjau.png", self.folder / "hasil.mp4"

    @property
    def selesai(self):
        return self.selesai_pada is not None

    def kerjakan(self, giliran):
        try:
            with giliran:
                self._susun()
                if self.render:
                    self._render()
            self.tahap = "Selesai"
        except Gagal as e:
            self.galat = str(e)
        except Exception as e:                                # rincian teknis ditampilkan terpisah
            self.galat, self.rincian = "Ada kesalahan saat membuat video.", f"{type(e).__name__}: {e}"
        finally:
            self.audio = None
            for sisa in ("asli", "vo.wav", "mix.wav"):
                (self.folder / sisa).unlink(missing_ok=True)
            shutil.rmtree(self.folder / "potongan", ignore_errors=True)
            self.selesai_pada = time.time()

    def _susun(self):
        d = self.folder
        d.mkdir(parents=True)
        self.tahap = "Membaca audio"
        (d / "asli").write_bytes(self.audio)
        self.audio = None
        try:
            _jalankan(["ffmpeg", "-v", "error", "-y", "-i", d / "asli", "-vn", "-t", DURASI_MAKS + 1, "-ac", 1, "-ar", 48000, d / "vo.wav"])
        except RuntimeError as e:
            raise Gagal("File audionya tidak bisa dibaca. Coba unggah ulang sebagai MP3 atau WAV.") from e
        if (d / "vo.wav").stat().st_size > DURASI_MAKS * 48000 * 2 + 4096:
            raise Gagal(f"Audionya lebih dari {DURASI_MAKS // 60} menit. Bagi menjadi beberapa video.")
        self.tahap = "Menyusun adegan"
        (d / "naskah.txt").write_text(self.naskah, encoding="utf-8")
        (d / "atur.json").write_text(json.dumps(dict(
            naskah=str(d / "naskah.txt"), vo=str(d / "vo.wav"), judul=self.judul, akun=self.akun, penutup=self.penutup,
            efek=self.efek, rencana=str(d / "rencana.json"), mix=str(d / "mix.wav"))), encoding="utf-8")
        tulisan = _jalankan([sys.executable, MESIN / "rencana.py", d / "atur.json"])
        self.peringatan = [b.removeprefix("⚠️").strip() for b in tulisan.splitlines() if b.startswith("⚠️")]
        rencana = json.loads((d / "rencana.json").read_text(encoding="utf-8"))
        self.adegan, self.durasi = rencana["adegan"], rencana["durasi"]
        self.tahap = "Menggambar pratinjau"
        _jalankan([sys.executable, MESIN / "mesin.py", "pratinjau", d / "rencana.json", self.pratinjau])

    def _render(self):
        d = self.folder
        self.tahap, self.mulai_render = "Merender video", time.time()

        def baca(baris):
            if m := re.match(r"PERSEN (\d+)", baris):
                self.persen = int(m[1])

        sementara = d / "sementara.mp4"
        _jalankan([sys.executable, "-u", MESIN / "mesin.py", "render", d / "rencana.json", d / "mix.wav", sementara, d / "potongan"], baca)
        sementara.rename(self.hasil)

    def sisa_detik(self):
        """Perkiraan sisa waktu render, atau None kalau belum cukup data."""
        if not self.mulai_render or self.persen < 5:
            return None
        return (time.time() - self.mulai_render) * (100 - self.persen) / self.persen


class Antrean:
    """Satu untuk seluruh aplikasi. Video dibuat bergantian supaya memori server cukup."""

    def __init__(self):
        self._daftar, self._kunci, self._giliran = {}, threading.Lock(), threading.Semaphore(1)

    def tambah(self, **isian):
        k = Pekerjaan(**isian)
        with self._kunci:
            for lama in [x for x in self._daftar.values() if x.selesai and time.time() - x.selesai_pada > UMUR_MAKS]:
                shutil.rmtree(lama.folder, ignore_errors=True)
                del self._daftar[lama.id]
            self._daftar[k.id] = k
        threading.Thread(target=k.kerjakan, args=(self._giliran,), daemon=True).start()
        return k

    def ambil(self, id_):
        return self._daftar.get(id_)
