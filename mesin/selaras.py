"""Mencocokkan naskah dengan suara tanpa model AI: jeda di rekaman dipasangkan dengan tanda baca dan panjang kata."""
import re, subprocess
import numpy as np

SR = 16000
LANGKAH = 160          # 10 ms
JEDA_DALAM_KATA = 0.3  # detik


def baca_suara(path, sr=SR):
    h = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if h.returncode or not h.stdout:
        raise SystemExit("❌ File suara tidak bisa dibaca: " + h.stderr.decode(errors="replace")[-400:])
    return np.frombuffer(h.stdout, np.float32)


def bobot(kata):
    """Perkiraan panjang ucapan: jumlah suku kata ditambah sedikit untuk konsonan."""
    k = re.sub(r"[^a-z0-9]", "", kata.lower())
    if not k:
        return 0.3
    vokal = len(re.findall(r"[aiueo]", re.sub(r"(ai|au|oi)(?![a-z])", "a", k)))
    angka = len(re.findall(r"\d", k)) * 2.2
    return max(1.0, vokal + angka) + 0.12 * len(k) + 0.35


def bagian_bicara(x, jeda_min=0.09):
    n = len(x) // LANGKAH
    e = np.sqrt((x[:n * LANGKAH].reshape(n, LANGKAH) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(e)
    lantai, puncak = np.percentile(db, 5), np.percentile(db, 95)
    batas = max(lantai + 0.25 * (puncak - lantai), puncak - 34)
    aktif = np.convolve((db > batas).astype(float), np.ones(3) / 3, "same") > 0.34
    seg, i = [], 0
    while i < n:
        if aktif[i]:
            j = i
            while j < n and aktif[j]:
                j += 1
            if seg and (i - seg[-1][1]) * 0.01 < jeda_min:
                seg[-1][1] = j
            elif (j - i) * 0.01 >= 0.05:
                seg.append([i, j])
            i = j
        else:
            i += 1
    return [(a * 0.01, b * 0.01) for a, b in seg]


def tidak_cocok(kata, waktu):
    """Tanda bahwa naskah mungkin berbeda dari isi suara. Hanya perkiraan: beda beberapa kata bisa lolos."""
    laju = len(kata) / max(1, waktu[-1][1])
    r = np.log([max(.01, b - a) / bobot(k) for k, (a, b) in zip(kata, waktu)])
    jeda = [waktu[i + 1][0] - waktu[i][1] > .1 for i in range(len(kata) - 1) if kata[i][-1] in ".?!"]
    return not 1.0 <= laju <= 5.0 or float(np.std(r)) > .20 or (len(jeda) >= 4 and sum(jeda) / len(jeda) < .7)


def selaraskan(kata, x):
    """kata: daftar kata naskah berurutan. Hasil: [(mulai, selesai)] per kata, dalam detik."""
    seg = bagian_bicara(x)
    if not seg:
        raise SystemExit("❌ Suaranya kosong atau terlalu pelan.")
    w = np.array([bobot(k) for k in kata])
    kum = np.concatenate([[0], np.cumsum(w)])
    N, M = len(kata), len(seg)
    pjg = np.array([b - a for a, b in seg])
    laju = pjg.sum() / kum[-1]                      # detik per satuan bobot
    jeda = [seg[i + 1][0] - seg[i][1] for i in range(M - 1)]
    kuat = [2 if k[-1] in ".?!…:\"”" else 1 if k[-1] in ",;" or k in "—-" else 0 for k in kata]
    INF = 1e18
    D = np.full((M + 1, N + 1), INF)
    P = np.zeros((M + 1, N + 1), int)
    G = np.ones((M + 1, N + 1), int)                # jumlah potongan suara yang digabung
    D[0, 0] = 0
    for m in range(1, M + 1):
        for n in range(0, N + 1):
            # potongan suara ke-m memuat kata p..n-1 (boleh kosong untuk bunyi napas).
            # Dua potongan yang berdekatan boleh digabung, karena satu kata bisa terputus di tengah.
            harap = (kum[n] - kum[:n + 1]) * laju
            for g2 in (1, 2):
                if g2 == 2 and (m < 2 or jeda[m - 2] > JEDA_DALAM_KATA):
                    continue
                pj = pjg[m - 1] if g2 == 1 else pjg[m - 2] + pjg[m - 1]
                c = D[m - g2, :n + 1] + (harap - pj) ** 2 / (0.05 + 0.25 * pj)
                if g2 == 1:
                    c[-1] += 0.15 + 3 * pj
                else:
                    c[-1] = INF
                    c = c + 5 * jeda[m - 2]
                if m < M and n and n < N:
                    g = min(jeda[m - 1], 0.7)
                    c = c + (-2.5 * g * kuat[n - 1] if kuat[n - 1] else 5 * g)
                q = int(np.argmin(c))
                if c[q] < D[m, n]:
                    D[m, n], P[m, n], G[m, n] = c[q], q, g2
    batas, n, m = [], N, M
    while m > 0:
        p, g2 = P[m, n], G[m, n]
        batas.append((p, n, seg[m - g2][0], seg[m - 1][1]))
        n, m = p, m - g2
    hasil = [None] * N
    for p, n, a, b in batas:
        if n > p:
            s = kum[n] - kum[p]
            for i in range(p, n):
                hasil[i] = (a + (b - a) * (kum[i] - kum[p]) / s, a + (b - a) * (kum[i + 1] - kum[p]) / s)
    return [(round(a, 3), round(b, 3)) for a, b in hasil]
