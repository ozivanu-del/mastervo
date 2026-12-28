"""Membaca naskah, memecahnya jadi adegan, lalu memilih tempat, pose, emosi, dan benda dari kata-katanya."""
import re

TEMPAT = {
    "kamar": "kamar kasur ranjang tidur begadang insomnia bantal",
    "pagi": "pagi bangun sarapan subuh mentari",
    "jalan": "kota jalanan trotoar keramaian lampu macet gedung",
    "taman": "taman bangku kursi duduk bulan",
    "teras": "teras tetangga mengobrol ngobrol bercerita cerita curhat",
    "tamu": "ruang tamu sofa rumah keluarga istri suami anak ibu ayah bapak orangtua",
    "warung": "warung kopi ngopi makan jualan dagang pembeli pelanggan toko pasar",
    "kantor": "kantor kerja pekerjaan bos lembur tugas karyawan rapat laptop",
    "senja": "senja sore petang",
    "fajar": "melangkah langkah harapan masa depan bangkit mulai perjalanan esok besok fajar",
    "pondok": "singgah komentar follow ikuti",
    "malam": "malam gelap sunyi sepi",
}
EMOSI = {
    "sedih": "sedih nangis menangis air mata kecewa hancur kehilangan gagal kalah luka sakit terluka menyesal patah sesak",
    "lelah": "lelah capek letih penat lemas berat beban pusing stres burnout bosan jenuh",
    "kaget": "kaget terkejut ternyata tiba-tiba mendadak astaga",
    "senang": "senang bahagia gembira tertawa berhasil sukses menang laku alhamdulillah hore",
    "senyum": "senyum syukur bersyukur syukuri terima kasih baik halo hai semangat sayang cinta",
    "tenang": "tenang istirahat istirahatlah doa berdoa sabar ikhlas damai lega bernapas napas pasrah allah pelan pelan-pelan",
}
BENDA = {
    "hp": "hp hape ponsel scroll medsos sosmed tiktok instagram layar telepon notifikasi",
    "chat": "chat pesan balas membalas balasan kirim mengirim whatsapp wa komentar",
    "hati": "hati hatimu cinta sayang rindu kangen peduli",
    "patah": "patah sakit luka terluka kecewa hancur sesak",
    "jam": "jam waktu menunggu tunggu menit detik lama terlambat sebentar",
    "kalender": "minggu bulan tahun tanggal jadwal",
    "rumah": "rumah pulang rumahmu rumahku singgah",
    "uang": "uang duit gaji hutang utang modal rezeki bayar biaya untung harga tabungan",
    "kopi": "kopi ngopi teh warung",
    "koper": "koper pergi merantau perjalanan pindah",
    "laptop": "laptop komputer online kerja pekerjaan bekerja",
    "kotak": "paket stok barang jualan dagang pesanan produk kiriman",
    "ide": "ide solusi jawaban inspirasi paham sadar belajar",
    "tanya": "kenapa mengapa siapa bagaimana gimana bertanya tanya bingung",
    "masjid": "masjid allah shalat salat doa berdoa ibadah iman",
    "bunga": "bunga mekar tumbuh musim bertumbuh",
    "bintang": "mimpi impian harapan bintang cita-cita",
    "gunung": "gunung puncak tujuan mendaki target perjuangan berjuang",
    "awan": "lelah capek beban berat pikiran cemas khawatir takut galau hujan badai",
    "centang": "berhasil selesai benar aman bisa siap sukses",
    "silang": "gagal salah jangan berhenti stop",
    "orang": "teman sahabat keluarga tetangga",
    "buku": "buku ilmu membaca sekolah kuliah catatan",
    "api": "semangat bangkit pantang menyala",
    "matahari": "matahari pagi cerah terang cahaya",
    "follow": "follow ikuti",
    "bagikan": "bagikan",
}
POSE = {
    "menyapa": "halo hai salam assalamualaikum perkenalkan",
    "ide": "ide ternyata caranya kuncinya rahasianya ingat sadar",
    "berhasil": "berhasil sukses laku alhamdulillah mantap hebat selamat",
    "berpikir": "pikir berpikir memikirkan bingung ragu hitung menghitung kenapa mengapa pernah pernahkah mungkin",
    "laptop": "laptop komputer online kerja bekerja pekerjaan",
    "kotak": "stok barang paket kardus",
    "antar": "antar mengantar pesanan kurir helm",
    "berdoa": "doa berdoa allah syukur bersyukur syukuri ikhlas pasrah",
    "dada": "hati hatimu sesak dada napas bernapas tenang istirahat istirahatlah",
    "bahu": "entah terserah biarkan",
}
TATA = {
    "kasur": "kasur ranjang tidur begadang insomnia",
    "hp": "hp hape ponsel scroll medsos sosmed tiktok instagram layar",
    "teman": "teman sahabat curhat bercerita ngobrol mengobrol mendengarkan didengarkan dengarkan berdua",
    "ramai": "keramaian semua mereka sibuk sendirian kesepian diabaikan",
    "berjalan": "jalan berjalan melangkah langkah pergi pulang merantau perjalanan maju lanjut",
    "duduk": "duduk istirahat istirahatlah berhenti singgah sebentar diam menunggu",
}
CUACA = {"hujan": "hujan gerimis badai basah", "salju": "salju"}
URUTAN = {"pertama": 1, "satu": 1, "kedua": 2, "dua": 2, "ketiga": 3, "tiga": 3, "keempat": 4, "kelima": 5}
TOLAK = {"tidak", "nggak", "ngga", "gak", "ga", "enggak", "bukan", "jangan", "tanpa", "belum", "tak"}

LABEL = {}
for jenis, isi in (("tempat", TEMPAT), ("emosi", EMOSI), ("pose", POSE), ("tata", TATA), ("cuaca", CUACA), ("benda", BENDA)):
    for n in isi:
        LABEL.setdefault(n, []).append(jenis)
LABEL["netral"] = ["emosi"]
for n in ("menjelaskan", "lesu", "dada", "tunjuk"):
    LABEL[n] = ["pose"]
LABEL["dekat"] = ["tata"]
LABEL["berdiri"] = ["tata"]
LABEL["tanpa benda"] = ["kosong"]
# Label di bawah ini hanya berlaku kalau ditulis, tidak pernah dipilih otomatis dari kata di naskah.
for n in ("henri", "pegawai", "bos"):
    LABEL[n] = ["tokoh"]
for n in ("panik", "ketiduran"):
    LABEL[n] = ["pose"]
for n in ("meja", "kursi kosong"):
    LABEL[n] = ["tata"]
LABEL["bicara"], LABEL["datang"] = ["bicara"], ["datang"]


def pukul(kata):
    """["jam", "sembilan,"] -> "jam 9", ["jam", "setengah", "sembilan"] -> "jam 8.30". None kalau bukan penunjuk waktu."""
    k = [re.sub(r"[^\w.:]", "", x.lower()).strip(".:") for x in kata[1:4]]
    setengah = bool(k) and k[0] == "setengah"
    k = k[setengah:]
    if not k:
        return None
    if m := re.fullmatch(r"(\d{1,2})(?:[.:](\d\d))?", k[0]):
        j, mnt = int(m[1]), int(m[2] or 0)
    elif k[0] in SATUAN[1:]:
        j, mnt = SATUAN.index(k[0]), 0
        if k[1:2] == ["belas"] and kata[1 + setengah][-1].isalpha():
            j += 10
    else:
        return None
    if setengah:
        j, mnt = (j or 24) - 1, 30
    return f"jam {j}" + (f".{mnt:02d}" if mnt else "") if j < 25 and mnt < 60 else None


def bersih(k):
    return re.sub(r"[^\w-]", "", k.lower()).strip("-_")


def varian(k):
    k = bersih(k)
    v = {k}
    for a in ("nya", "ku", "mu", "lah", "kah"):
        if k.endswith(a) and len(k) - len(a) >= 3:
            v.add(k[:-len(a)])
    return v


def disangkal(kata, i):
    """True kalau ada 'tidak', 'nggak', 'bukan' dan sejenisnya di tiga kata sebelumnya dalam kalimat yang sama."""
    for j in range(i - 1, max(-1, i - 4), -1):
        if kata[j][-1] in ".,?!:;…":
            return False
        if bersih(kata[j]) in TOLAK:
            return True
    return False


def cari(kata, kamus, tolak=True):
    """Hasil: [(nama, posisi)] menurut urutan kemunculan di kalimat."""
    hasil = []
    for i, k in enumerate(kata):
        v = varian(k)
        if tolak and disangkal(kata, i):
            continue
        for nama, isi in kamus.items():
            if v & set(isi.split()):
                hasil.append((nama, i))
    return hasil


def gabung_tanda(kata):
    """Tanda baca yang berdiri sendiri ditempelkan ke kata sebelumnya."""
    h = []
    for k in kata:
        if h and not re.search(r"\w", k):
            h[-1] += k
        else:
            h.append(k)
    return h


def pecah_kalimat(teks):
    return [k for k in re.split(r"(?<=[.!?…])\s+|(?<=[.!?…][\"”'’])\s+", teks) if k.strip()]


def baca_naskah(isi):
    """Hasil: daftar potongan {teks, kata, label, paragraf}. Label memakai kurung siku di awal baris."""
    potongan, par, label, salah = [], 0, [], []
    kosong = False
    for baris in rapikan_rp(isi).replace("\r", "").lstrip("\ufeff").split("\n"):
        baris = baris.strip()
        if not baris:
            kosong = True
            continue
        if kosong and potongan:
            par += 1
        kosong = False
        while (m := re.match(r"\[([^\]]*)\]\s*", baris)):
            for x in m.group(1).split(","):
                x = re.sub(r"\s+", " ", x.strip().lower())
                if x.startswith("jam ") and (p := pukul(x.split())):
                    x = p
                    LABEL[x] = ["benda"]
                if x in LABEL:
                    label.append(x)
                elif x:
                    salah.append(x)
            baris = baris[m.end():]
        baris = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", baris)).strip()
        if not re.search(r"\w", baris):
            continue
        kal = []
        for k in pecah_kalimat(baris):
            kt = gabung_tanda(k.split())
            if not any(re.search(r"\w", z) for z in kt):
                continue
            # kalimat sangat pendek digabung supaya adegan tidak berkedip
            if kal and (len(kt) <= 3 or len(kal[-1]) <= 3) and len(kt) + len(kal[-1]) <= 12:
                kal[-1] += kt
            else:
                kal.append(kt)
        for kt in kal:
            while len(kt) > 15:
                tengah = len(kt) / 2
                koma = [i + 1 for i, z in enumerate(kt) if z[-1] in ",;:.?!" and 4 <= i + 1 <= len(kt) - 4]
                p = min(koma, key=lambda i: abs(i - tengah)) if koma else round(tengah)
                potongan.append(dict(kata=kt[:p], label=list(label), paragraf=par))
                kt = kt[p:]
            potongan.append(dict(kata=kt, label=list(label), paragraf=par))
        label = []
    if not potongan:
        raise SystemExit("❌ Naskahnya masih kosong.")
    return potongan, sorted(set(salah))


SATUAN = "nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas".split()


def angka_huruf(n):
    if n < 12: return SATUAN[n]
    if n < 20: return SATUAN[n - 10] + " belas"
    for besar, nama, satu in ((10 ** 9, "miliar", ""), (10 ** 6, "juta", ""), (1000, "ribu", "seribu"), (100, "ratus", "seratus"), (10, "puluh", "")):
        if n >= besar:
            depan = satu if satu and n // besar == 1 else angka_huruf(n // besar) + " " + nama
            return depan + (" " + angka_huruf(n % besar) if n % besar else "")


def ucap(k):
    """Bentuk lisan satu kata: HP -> hape, 20 -> dua puluh, Rp50.000 -> lima puluh ribu rupiah."""
    m = re.fullmatch(r"(\W*)(.*?)(\W*)", k)
    a, inti, z = m.groups()
    if z.startswith("%"): inti, z = inti + "%", z[1:]
    if inti in ("HP", "Hp", "hp"): return a + "hape" + z
    if inti in ("WA", "Wa"): return a + "we a" + z
    m = re.fullmatch(r"(Rp)?(\d{1,3}(?:\.\d{3})+|\d{1,12})(%)?", inti)
    if not m: return k
    return a + angka_huruf(int(m[2].replace(".", ""))) + (" rupiah" if m[1] else "") + (" persen" if m[3] else "") + z


def rapikan_rp(teks):
    return re.sub(r"\bRp\.?\s+(?=\d)", "Rp", teks)


def teks_suara(isi):
    """Naskah tanpa label, dengan angka dan singkatan umum ditulis seperti diucapkan."""
    isi = rapikan_rp(isi)
    b = [re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", x)).strip() for x in isi.replace("\r", "").lstrip("\ufeff").split("\n")]
    return "\n".join(" ".join(ucap(k) for k in x.split()) for x in b if re.search(r"\w", x))


DUDUK = {"taman", "teras", "tamu", "pondok", "senja", "jalan", "malam"}
PUTAR_TEMPAT = ["taman", "tamu", "senja", "jalan", "teras", "pondok"]
PUTAR_TATA = ["berdiri", "dekat", "duduk", "berdiri", "benda", "dekat"]
PUTAR_POSE = ["menjelaskan", "dada", "tunjuk", "menjelaskan", "berpikir", "bahu"]
TATA_BERDUA = {"berdiri", "dekat", "teman", "berjalan", "meja", "kursi kosong"}
TRANSISI = ["zoom", "up", "side", "warm"]


def nomor(kt):
    """Angka urutan untuk kalimat seperti "Pertama, ..." atau "Dua, ..."."""
    return URUTAN.get(bersih(kt[0])) if len(kt) > 1 and kt[0][-1] in ",.:" else None


def susun(potongan, waktu, habis):
    """Pilih isi tiap adegan. waktu: [(mulai, selesai)] untuk semua kata berurutan."""
    A, n, tempat, emosi, par = [], 0, None, "netral", -1
    putar = sisa = 0
    for i, p in enumerate(potongan):
        kt, lb = p["kata"], p["label"]
        ganti_par = p["paragraf"] != par
        par = p["paragraf"]

        def pilih(jenis, kamus, tolak=True):
            m = [x for x in lb if jenis in LABEL[x]]
            return (m[0], True) if m else ((h[0][0], False) if (h := cari(kt, kamus, tolak)) else (None, False))

        t_baru, t_paksa = pilih("tempat", TEMPAT)
        if t_baru == "kamar" and tempat == "pagi" and not t_paksa and not ganti_par:
            t_baru = None
        if t_baru and (t_paksa or ganti_par or tempat is None or t_baru in ("pagi", "malam", "kamar", "pondok")):
            tempat = t_baru
        elif tempat is None or (ganti_par and not t_baru):
            putar += 1
            c = [x for x in PUTAR_TEMPAT if x != tempat]
            tempat = c[putar % len(c)]
        e, _ = pilih("emosi", EMOSI)
        angka = nomor(kt)
        # emosi ikut terbawa satu adegan, lalu kembali netral
        sisa = 1 if e else sisa - 1
        emosi = e or (emosi if sisa >= 0 and not ganti_par and not angka else "netral")
        pose, pose_paksa = pilih("pose", POSE, False)
        tata, tata_paksa = pilih("tata", TATA, False)
        cuaca, _ = pilih("cuaca", CUACA)
        # tokoh pertama jadi pemeran utama; emosi dan pose kedua yang ditulis menjadi milik tokoh kedua
        tokoh = list(dict.fromkeys(x for x in lb if LABEL[x] == ["tokoh"])) or ["henri"]
        kedua = lambda jenis, bawaan: ([x for x in lb if jenis in LABEL[x]] + [None, None])[1] or bawaan
        teman = dict(tokoh=tokoh[1], emosi=kedua("emosi", "netral"), pose=kedua("pose", "diam")) if len(tokoh) > 1 else None
        awal, akhir = n, n + len(kt)
        n = akhir

        benda, pakai = [], set()
        if "tanpa benda" not in lb:
            for x in (x for x in lb if "benda" in LABEL[x] and LABEL[x] != ["tata", "benda"]):
                if x not in pakai and not (x in ("hp",) and tata == "hp"):
                    pakai.add(x)
                    pos = next((q for nm, q in cari(kt, {x: BENDA[x.split()[0]]}, False)), 0)
                    benda.append((x, waktu[awal + pos][0]))
            if not benda:
                for x, q in cari(kt, BENDA):
                    if x == "patah" and "hati" in pakai:
                        benda = [(("patah" if b == "hati" else b), w) for b, w in benda]
                        pakai.add("patah")
                    elif x not in pakai and len(benda) < 2 and not (x == "hati" and "patah" in pakai):
                        pakai.add(x)
                        benda.append((x, waktu[awal + q][0]))
        # jam menunjuk waktu yang disebut di kalimat, misalnya "jam sembilan"
        waktu_jam = next((w for q, k in enumerate(kt) if bersih(k) == "jam" and k[-1].isalpha() and (w := pukul(kt[q:]))), None)
        benda = [(waktu_jam if x == "jam" and waktu_jam else x, w) for x, w in benda]
        lama = A[-1]["tata"] if A else None
        if tata == "kasur" and tempat not in ("kamar", "pagi", "malam"):
            tempat = "kamar"
        if tempat in ("kamar", "pagi") and not tata_paksa and tata not in ("hp",) and lama != "kasur" and (ganti_par or t_baru):
            tata = "kasur"
        if tata and not tata_paksa and tata == lama:
            tata = None
        if tata == "ramai" and tempat not in ("jalan", "malam"):
            tempat = "jalan" if tata_paksa else tempat
            tata = tata if tempat == "jalan" else None
        if pose_paksa and not tata_paksa:
            tata = "berdiri"
        if pose == "panik" and not e:
            emosi = "kaget"
        if pose == "ketiduran" and not tata_paksa:
            tata = "meja" if tempat == "kantor" else "duduk"
        if teman and tata == "duduk":
            tata = "teman"
        if teman and tata not in TATA_BERDUA:
            if tata_paksa:
                teman = None
            else:
                tata = "dekat" if lama == "berdiri" else "berdiri"
        if not tata:
            for k in range(len(PUTAR_TATA)):
                c = PUTAR_TATA[(i + k) % len(PUTAR_TATA)]
                if c == lama or (c == "duduk" and tempat not in DUDUK) or (c == "benda" and not benda) or \
                        (c in ("berdiri", "dekat") and pose in ("laptop", "kotak", "antar") and c != "berdiri"):
                    continue
                tata = c
                break
            else:
                tata = "berdiri" if lama != "berdiri" else "dekat"
        if not pose:
            pose = {"sedih": "lesu", "lelah": "lesu", "tenang": "dada", "senang": "berhasil"}.get(emosi) or PUTAR_POSE[i % len(PUTAR_POSE)]
        if kt[-1].rstrip("\"”'").endswith("?") and not pose_paksa and pose in ("menjelaskan", "tunjuk"):
            pose = "berpikir"
        # benda yang sudah menjadi pusat adegan tidak digambar dua kali
        dobel = {"hp": {"hp"}, "teman": {"orang"}, "kasur": {"hp"}, "ramai": {"orang"}, "meja": {"laptop"}}.get(tata, set()) | \
                {"laptop": {"laptop"}, "kotak": {"kotak"}, "antar": {"kotak"}, "ide": {"ide"}}.get(pose if tata == "berdiri" else "", set())
        benda = [b for b in benda if b[0] not in dobel]
        if tata == "benda" and not benda:
            tata = "berdiri"
        A.append(dict(no=i + 1, w0=awal, w1=akhir, mulai=0 if i == 0 else round(max(waktu[awal][0] - 0.12, waktu[awal - 1][1] - 0.02), 3),
                      teks=" ".join(kt), tempat=tempat, emosi=emosi, pose=pose, tata=tata, cuaca=cuaca, benda=benda, angka=angka,
                      tokoh=tokoh[0], teman=teman, bicara="bicara" in lb, datang="datang" in lb,
                      transisi="" if i == 0 else "fade" if ganti_par else TRANSISI[i % len(TRANSISI)]))
    for a, b in zip(A, A[1:] + [None]):
        a["selesai"] = b["mulai"] if b else habis
    return A
