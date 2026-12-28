"""Naskah + suara -> rencana.json (waktu tiap kata, daftar adegan, gerak mulut)."""
import json, sys
import numpy as np
import selaras, sutradara, suara

PENTING = set(" ".join(" ".join(d.values()) for d in (sutradara.EMOSI, sutradara.BENDA)).split()) - {"apa", "air", "mata", "hari", "orang"}


def buat(naskah, vo, judul="", akun="", penutup=""):
    pot, salah = sutradara.baca_naskah(open(naskah, encoding="utf-8").read())
    kata = [k for p in pot for k in p["kata"]]
    x = selaras.baca_suara(vo)
    waktu = selaras.selaraskan([sutradara.ucap(k) for k in kata], x)
    akhir = max(waktu[-1][1], selaras.bagian_bicara(x)[-1][1])
    dur = round((akhir + (2.6 if penutup.strip() else .8)) * 30) / 30
    A = sutradara.susun(pot, waktu, dur)
    y = selaras.baca_suara(vo, 48000); m = len(y) // 1600
    e = np.sqrt((y[:m * 1600].reshape(m, 1600) ** 2).mean(1)); e = np.convolve(e, [.25, .5, .25], "same"); e = np.clip(e / max(1e-6, np.percentile(e, 96)), 0, 1); e[e < .08] = 0
    r = dict(judul=judul.strip(), akun=akun.strip(), penutup=penutup.strip(), durasi=dur, akhir_vo=round(akhir, 3), adegan=A, env=[round(float(z), 3) for z in e],
             kata=[[k, a, b, bool(sutradara.varian(k) & PENTING)] for k, (a, b) in zip(kata, waktu)])
    return r, salah, selaras.tidak_cocok([sutradara.ucap(k) for k in kata], waktu)


if __name__ == "__main__":
    a = json.load(open(sys.argv[1], encoding="utf-8"))
    r, salah, beda = buat(a["naskah"], a["vo"], a["judul"], a["akun"], a["penutup"])
    json.dump(r, open(a["rencana"], "w", encoding="utf-8"), ensure_ascii=False)
    suara.campur(a["vo"], r, a["mix"], a["efek"])
    if salah: print("⚠️ Label tidak dikenal, jadi dilewati: " + ", ".join(salah))
    if beda: print("⚠️ Naskah mungkin tidak sama dengan isi suara, atau audionya berisi musik. Dengarkan lagi audionya dan samakan naskahnya, supaya subtitle pas.")
    for s in r["adegan"]: print(f"{s['no']:>2}. {s['mulai']:5.1f} dtk  [{', '.join(dict.fromkeys(z for z in (s['tempat'], s['tokoh'], s['teman'] and s['teman']['tokoh'], s['tata'], s['pose'], s['emosi'], s['cuaca'], *[b[0] for b in s['benda']]) if z))}]  {s['teks']}")
    print(f"Durasi video: {r['durasi']:.0f} detik")
