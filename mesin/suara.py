"""Merapikan voice over dan menambahkan efek suara buatan (tanpa musik) sesuai adegan."""
import subprocess, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(3)
T = lambda d: np.arange(int(SR * d)) / SR


def pita(m, lo, hi):
    X = np.fft.rfft(rng.standard_normal(m)); q = np.fft.rfftfreq(m, 1 / SR)
    X *= np.exp(-((np.log(q + 1) - np.log((lo * hi) ** .5)) / np.log(hi / lo) * 2) ** 2)
    y = np.fft.irfft(X, m); return y / np.abs(y).max()


def desir(d=.45, lo=300, hi=2600): t = T(d); return pita(len(t), lo, hi) * np.sin(np.pi * t / d) ** 2
def letup(f=420): t = T(.13); return np.sin(2 * np.pi * np.cumsum(f + 500 * np.exp(-t * 45)) / SR) * np.exp(-t * 30)
def denting(f=880, d=1.1): t = T(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 4.5) * np.minimum(1, t * 200) * .7
def debam(): t = T(.45); return np.sin(2 * np.pi * np.cumsum(48 + 50 * np.exp(-t * 25)) / SR) * np.exp(-t * 9)
def ketuk(): t = T(.09); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 55) + .2 * rng.standard_normal(len(t)) * np.exp(-t * 120)
def jangkrik(d): t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 22 * t) > 0) * (((t * .9) % 1) < .42)


def burung(d):
    y = np.zeros(int(d * SR))
    for k in range(int(d * 1.6)):
        t = T(.14); s = np.sin(2 * np.pi * np.cumsum(2700 + 700 * np.sin(2 * np.pi * 15 * t + k)) / SR) * np.sin(np.pi * t / .14) ** 2
        i = int(rng.uniform(0, max(.01, d - .2)) * SR); s = s[:len(y) - i]; y[i:i + len(s)] += s
    return y


LATAR = dict(kamar=("jangkrik", .010), malam=("jangkrik", .018), taman=("jangkrik", .018), jalan=("kota", .05), teras=("jangkrik", .012), tamu=("hujan", .04),
             pondok=("jangkrik", .018), fajar=("burung", .045), pagi=("burung", .045), senja=("burung", .02), warung=("kota", .04), kantor=("kota", .025))


def campur(vo, rencana, keluar, efek=True):
    dur = rencana["durasi"]; n = round(SR * dur)
    h = subprocess.run(["ffmpeg", "-v", "error", "-i", vo, "-af", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-2:LRA=7",
                        "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(h.stdout, np.float32)[:n]; v = np.zeros(n); v[:len(x)] = x
    L, R = np.zeros(n), np.zeros(n)

    def taruh(t, s, g, pan=0):
        i = max(0, int(t * SR)); s = s[:max(0, n - i)]; L[i:i + len(s)] += s * g * (1 - max(0, pan)); R[i:i + len(s)] += s * g * (1 + min(0, pan))

    if efek:
        A = rencana["adegan"]; i = 0
        taruh(0, debam(), .4)
        while i < len(A):                                   # suasana per tempat, menyambung antar adegan
            j = i
            while j + 1 < len(A) and (A[j + 1]["tempat"], A[j + 1]["cuaca"]) == (A[i]["tempat"], A[i]["cuaca"]): j += 1
            a, b = A[i]["mulai"], A[j]["selesai"]; m = int((b - a) * SR); jenis, g = LATAR[A[i]["tempat"]]
            if A[i]["cuaca"] == "hujan": jenis, g = "hujan", .09
            s = dict(jangkrik=lambda: jangkrik(b - a), burung=lambda: burung(b - a), kota=lambda: pita(m, 90, 420), hujan=lambda: pita(m, 900, 7000) * .7 + pita(m, 200, 1200) * .5)[jenis]()[:m]
            t = np.arange(len(s)) / SR; taruh(a, s * np.clip(np.minimum(t / .7, (b - a - t) / .7), 0, 1), g); i = j + 1
        for a in A:
            if a["no"] > 1: taruh(a["mulai"] - .06, desir(.8, 200, 1500) if a["transisi"] in ("fade", "warm") else desir(.38), .10 if a["transisi"] == "fade" else .14)
            for k, (nama, t) in enumerate(a["benda"]): taruh(t - .08, letup(420 + 80 * k), .17, .3 - .6 * k)
            if a["angka"]: taruh(a["mulai"] + .12, denting(784, 1.0), .10)
            if a["tata"] in ("berjalan", "ramai"):
                for q in np.arange(a["mulai"] + .2, a["selesai"] - .1, PI_7): taruh(q, ketuk(), .13)
            if a["datang"]:
                for q in np.arange(a["mulai"] + .1, min(a["mulai"] + 1.1, a["selesai"]), .22): taruh(q, ketuk(), .2, .4)
            if a["tata"] == "hp":
                for q in np.arange(a["mulai"] + .7, a["selesai"] - .2, 1.3): taruh(q, desir(.22, 700, 4000), .08)
        if rencana["penutup"]: taruh(rencana["akhir_vo"] + .4, debam(), .5); taruh(rencana["akhir_vo"] + .42, denting(523, 1.6), .09); taruh(rencana["akhir_vo"] + .5, denting(784, 1.4), .06)
    e = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); d = 1 - .45 * np.clip(e / .06, 0, 1)
    o = np.stack([v + L * d * .9, v + R * d * .9], 1); o *= np.clip((dur - np.arange(n) / SR) / .4, 0, 1)[:, None]
    p = np.abs(o).max(); o = o * (.97 / p) if p > .97 else o
    with wave.open(keluar, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32000).astype(np.int16).tobytes())


PI_7 = np.pi / 7.2
