"""Mesin video motion Henri: menggambar tiap adegan, subtitle, transisi, lalu merender ke MP4."""
from gambar import *
import json, multiprocessing as mp, os, subprocess, sys
import numpy as np

FPS = 30
AMBAR, GELAP = "#FFC24B", "#1B1D33"
P = {}            # isi rencana.json


def muat(path):
    global ENV, KATA, ADEGAN, DUR, FRASA
    P.update(json.load(open(path, encoding="utf-8")))
    KATA, ADEGAN, DUR = P["kata"], P["adegan"], P["durasi"]
    ENV = P["env"]
    FRASA = []
    for a in ADEGAN:
        kini = []
        for i in range(a["w0"], a["w1"]):
            k = KATA[i]
            kini.append(k)
            if k[0].rstrip("\"”'’)")[-1:] in tuple(".,?!:;…") and len(kini) > 1 or i == a["w1"] - 1:
                n = -(-len(kini) // 5)
                for j in range(n):
                    FRASA.append(kini[round(j * len(kini) / n):round((j + 1) * len(kini) / n)])
                kini = []


def mulut(t):
    i = int(t * FPS)
    return ENV[i] if 0 <= i < len(ENV) else 0


# ---------- tempat ----------
def _malam(c):
    grad(c, 0, 0, W, H, ((0, "#0E1436"), (.5, "#28336C"), (1, "#141B3C")))
    c.new_sub_path(); c.arc(800, 730, 62, 0, 2 * PI); f(c, "#FFF0C2"); glow(c, 800, 730, 270, "#FFF0C2", .45)
    el(c, 240, 1470, 640, 190); f(c, "#1E2852"); el(c, 920, 1480, 560, 230); f(c, "#192248")
    grad(c, 0, 1440, W, 480, ((0, "#1C2748"), (1, "#0E1430")))


def _warung(c):
    grad(c, 0, 0, W, H, ((0, "#2A2142"), (.6, "#7A4A50"), (1, "#3A2630")))
    c.rectangle(0, 640, W, 880); f(c, "#8A5A48")
    for y in range(700, 1520, 74): c.rectangle(0, y, W, 4); f(c, "#744838")
    for y in (900, 1060):
        rr(c, 90, y, 900, 20, 6); f(c, "#4A2C22")
        r = random.Random(y)
        for x in range(120, 950, 62):
            h = r.randint(52, 96); rr(c, x, y - h, 40, h, 9); f(c, r.choice(("#E9C16A", "#C65F4A", "#6FAF7C", "#8CC7E8", "#F4EADB")))
            rr(c, x + 6, y - h * .62, 28, h * .3, 3); f(c, "#ffffff", .5)
    for i in range(12):
        c.rectangle(i * 90, 600, 90, 84); f(c, "#E2574C" if i % 2 else "#FFF6E6")
        c.new_sub_path(); c.arc(i * 90 + 45, 684, 45, 0, PI); f(c, "#E2574C" if i % 2 else "#FFF6E6")
    grad(c, 0, 1500, W, 420, ((0, "#5E4038"), (1, "#35222A"))); c.rectangle(0, 1494, W, 12); f(c, "#4A2C22")
    for x in (250, 790): glow(c, x, 800, 420, "#FFD28A", .45); c.move_to(x, 684); c.line_to(x, 770); S(c, "#2A1D30", 5); el(c, x, 790, 24, 28); f(c, "#FFE9B0")


def _kantor(c):
    grad(c, 0, 0, W, H, ((0, "#33406E"), (.6, "#56669A"), (1, "#2A3258")))
    rr(c, 130, 640, 780, 430, 16); f(c, "#1C2446"); c.save(); rr(c, 148, 658, 744, 394, 8); c.clip()
    grad(c, 148, 658, 744, 394, ((0, "#6E8ED0"), (1, "#F2C9A0"))); city(c, 21, 1060, "#3A4A86", "#FFE3A0", 120, 300); c.restore()
    for x in (396, 644): c.rectangle(x, 650, 12, 410); f(c, "#1C2446")
    grad(c, 0, 1500, W, 420, ((0, "#3A4470"), (1, "#20284A"))); c.rectangle(0, 1490, W, 14); f(c, "#26305A")
    rr(c, 886, 1310, 96, 190, 14); f(c, "#8A5A3C")
    for a, b in ((-60, -120), (0, -170), (60, -120), (-30, -60), (34, -70)):
        c.save(); c.translate(934, 1320); c.rotate(math.atan2(a, -b)); el(c, 0, -90, 24, 84); f(c, "#4E9A6A" if a else "#6FB885"); c.restore()


FEET = dict(kamar=1650, pagi=1650, jalan=1548, taman=1560, teras=1620, tamu=1660, warung=1650, kantor=1650, senja=1590, fajar=1600,
            pondok=1700, malam=1590)


def tempat(c, a, t, depan=False):
    n, u = a["tempat"], t
    if n == "kamar": bg(c, "bed", bedroom)
    elif n == "pagi": bg(c, "pagi", pagi)
    elif n == "jalan": bg(c, "ns", night_street); stars(c, u, 40, 560); lamp(c, 880, 1470)
    elif n == "taman": bg(c, "park", park); stars(c, u, 50, 700, 9); lamp(c, 170, 1500, .85); flies(c, u, 16, a=.7)
    elif n == "teras": bg(c, "porch", porch)
    elif n == "tamu": bg(c, "tamu", tamu); jendela(c, 110, 700, 250, 310, u); lampu(c, 975, 1570)
    elif n == "warung": bg(c, "warung", _warung)
    elif n == "kantor": bg(c, "kantor", _kantor)
    elif n == "senja": bg(c, "sore", sore); lamp(c, 930, 1500, .5)
    elif n == "pondok": bg(c, "hut", hut); stars(c, u, 30, 560, 6, .8); flies(c, u, 20, 3, .8)
    elif n == "malam": bg(c, "malam", _malam); stars(c, u, 80, 900, 4); flies(c, u, 10, 5, .5)
    else:
        bg(c, "dawn", dawn); flies(c, u, 14, 5, .5)
        for i in range(4):
            x, y = (200 + i * 260 + u * 14) % 1300 - 100, 690 + i % 2 * 90
            for dx, dy, rx, ry in ((0, 0, 80, 30), (-40, 8, 46, 24), (44, 8, 50, 24), (6, -18, 40, 30)): el(c, x + dx, y + dy, rx, ry); f(c, "#FFF1E2", .65)


def cuaca(c, a, t):
    if a["cuaca"] == "hujan" and a["tempat"] not in ("kamar", "pagi", "tamu", "kantor", "warung"): rain(c, t)
    if a["cuaca"] == "salju":
        r = random.Random(6)
        for i in range(90):
            v = r.uniform(90, 200); x = r.uniform(0, W) + 40 * math.sin(t * r.uniform(.5, 1.2) + i); el(c, x, (r.uniform(0, H) + t * v) % H, *[r.uniform(3, 8)] * 2); f(c, "#ffffff", .8)


# ---------- benda: digambar di sekitar (0,0), jari-jari kira-kira 110 ----------
def _ponsel(c, t):
    rr(c, -62, -108, 124, 216, 24); f(c, "#11131F", 1, "#59608A", 5); rr(c, -50, -94, 100, 188, 14); f(c, "#DCEBFF")
    for i in range(3):
        y = -84 + (i * 66 - t * 60) % 198
        if y < 40: rr(c, -40, y, 80, 54, 9); f(c, ("#9FD0E8", "#F3B6BE", "#F6D48E")[i])
    heart(c, 56, -96, 26 + 3 * math.sin(t * 6), "#EE3D5E")


def _chat(c, t):
    bubble(c, -10, -34, 200, 104, "#ffffff", (-90, 46), r=32)
    for i in range(3): el(c, -56 + i * 46, -34 - 9 * max(0, math.sin(t * 7 - i * .8)), 13, 13); f(c, "#8D96B8")
    c.restore()                                         # bubble() membuka save() sendiri
    bubble(c, 34, 66, 150, 70, "#BFE3A6", (106, 120), r=26); rr(c, -20, 56, 104, 14, 7); f(c, "#6F9A5A"); c.restore()


def _jam(c, t, pukul=None):
    """Tanpa pukul: jam biasa. Dengan pukul (menit sejak 00.00): jarum berputar lalu berhenti di waktu itu."""
    if pukul is None: jam(c, 0, 0, 100, t); return
    el(c, 0, 0, 126, 126); f(c, "#ffffff"); el(c, 0, 0, 114, 114); f(c, "#E2574C"); el(c, 0, 0, 98, 98); f(c, "#FFF8E8")
    for i in range(12):
        q = i * PI / 6
        if i % 3: c.move_to(math.sin(q) * 82, -math.cos(q) * 82); c.line_to(math.sin(q) * 90, -math.cos(q) * 90); S(c, "#C9A98A", 5)
        else: T(c, str(i or 12), math.sin(q) * 74, -math.cos(q) * 74 + 11, 32, "#5A3A2B")
    m = pukul - 75 * (1 - out(pr(t, .1, .9)))
    for q, l, w, k in ((m / 720, 44, 13, GELAP), (m / 60, 64, 9, GELAP)): q *= 2 * PI; c.move_to(0, 0); c.line_to(math.sin(q) * l, -math.cos(q) * l); S(c, k, w)
    el(c, 0, 0, 10, 10); f(c, "#E2574C")
    rr(c, -76, 104, 152, 58, 29); f(c, GELAP, 1, "#ffffff", 6); T(c, f"{pukul // 60}.{pukul % 60:02d}", 0, 146, 38, AMBAR)


def _follow(c, t):
    """Kartu akun dengan tombol Follow yang ditekan."""
    p = pr(t, .9, .12) - pr(t, 1.05, .15); ikut = t > 1.05
    rr(c, -156, -146, 312, 292, 44); f(c, "#ffffff"); wajah(c, 0, -52, 66, HENRI, t, "senang" if ikut else "senyum")
    c.save(); c.translate(0, 82); c.scale(1 - .1 * p, 1 - .1 * p); rr(c, -130, -40, 260, 80, 40); f(c, "#4FB06A" if ikut else "#EE3D5E")
    if ikut: c.move_to(-108, 2); c.line_to(-96, 14); c.line_to(-76, -10); S(c, "#ffffff", 9); T(c, "Mengikuti", 24, 13, 36, "#ffffff")
    else: T(c, "+ Follow", 0, 15, 44, "#ffffff")
    c.restore()
    if ikut:
        for i in range(3):
            q = ((t - 1.05) * .7 + i / 3) % 1; heart(c, 112 + 26 * math.sin(q * 5 + i * 2), -80 - 130 * q, 17, "#EE3D5E", min(1, (1 - q) * 1.6))


def _bagikan(c, t):
    """Tombol bagikan dengan panah yang bergerak."""
    g = 9 * abs(math.sin(t * 4)); el(c, 0, -34, 116, 116); f(c, "#ffffff"); el(c, 0, -34, 102, 102); f(c, "#2F8FE8")
    c.save(); c.translate(g - 5, -34)
    c.new_path(); c.move_to(-62, 48); c.curve_to(-58, -8, -30, -32, 8, -34); c.line_to(8, -64); c.line_to(66, -8); c.line_to(8, 46); c.line_to(8, 14); c.curve_to(-22, 12, -44, 22, -62, 48); c.close_path(); f(c, "#ffffff"); c.restore()
    rr(c, -138, 62, 276, 78, 39); f(c, "#2F8FE8", 1, "#ffffff", 9); T(c, "Bagikan", 0, 115, 44, "#ffffff")


def _kalender(c, t):
    rr(c, -98, -88, 196, 190, 24); f(c, "#ffffff", 1, "#C5CDEB", 4); c.save(); rr(c, -98, -88, 196, 190, 24); c.clip(); c.rectangle(-98, -88, 196, 56); f(c, "#E2574C"); c.restore()
    for x in (-50, 50): rr(c, x - 7, -108, 14, 40, 7); f(c, "#59608A")
    k = int(t * 2.5) % 12
    for i in range(12):
        x, y = -66 + i % 4 * 44, -6 + i // 4 * 36; rr(c, x - 14, y - 12, 28, 24, 6); f(c, AMBAR if i == k else "#DDE2F2")


def _uang(c, t):
    for i in range(3):
        c.save(); c.translate(-14 + i * 14, 34 - i * 30); c.rotate(-.12 + i * .05); rr(c, -100, -44, 200, 88, 12); f(c, ("#5E9E72", "#6FB083", "#86C498")[i], 1, "#3B6E4E", 4); el(c, 0, 0, 27, 27); f(c, "#D8F0DC"); c.restore()
    T(c, "Rp", 14, -14, 32, "#3B6E4E")
    y = -96 - 8 * abs(math.sin(t * 3)); el(c, 78, y + 30, 34, 34); f(c, "#F6C14E", 1, "#B9822A", 5); el(c, 78, y + 30, 20, 20); f(c, "#FFDf8f")


def _kopi(c, t): c.save(); c.translate(0, 84); c.scale(2.0, 2.0); el(c, 0, 4, 62, 13); f(c, "#7A4B38"); cangkir(c, 0, 0, t); c.restore()
def _koper(c, t): koper(c, 0, 110, .86, t)
def _rumah(c, t): housefront(c, 0, 104, .35)
def _hati(c, t): k = 1 + .07 * math.sin(t * 5); glow(c, 0, 0, 170, "#FF8FA3", .5); heart(c, 0, 8, 78 * k, "#EE3D5E"); c.save(); c.translate(-46, -34); c.rotate(-.6); el(c, 0, 0, 24, 12); f(c, "#ffffff", .5); c.restore()


def _patah(c, t):
    g = 9 + 5 * math.sin(t * 2.4)
    for s in (-1, 1):
        c.save(); c.translate(s * g, 0); c.rotate(s * .06); pl(c, [(0, -80), (18, -40), (-14, -6), (16, 30), (0, 110), (s * 190, 110), (s * 190, -130), (0, -130)]); c.clip(); heart(c, 0, 8, 78, "#C9506A"); c.restore()


def _ide(c, t):
    glow(c, 0, -20, 190, "#FFE08A", .6 + .2 * math.sin(t * 5))
    for i in range(7): a = PI + i * PI / 6; c.move_to(math.cos(a) * 92, -26 + math.sin(a) * 92); c.line_to(math.cos(a) * 116, -26 + math.sin(a) * 116)
    S(c, AMBAR, 9)
    c.new_path(); c.arc(0, -26, 66, PI * .75, PI * .25); c.line_to(28, 56); c.line_to(-28, 56); c.close_path(); f(c, "#FFD95E", 1, "#C98A2E", 5)
    c.move_to(-18, 50); c.line_to(-14, -8); c.line_to(0, 10); c.line_to(14, -8); c.line_to(18, 50); S(c, "#C98A2E", 5); rr(c, -28, 58, 56, 38, 9); f(c, "#8D96B8"); c.rectangle(-28, 72, 56, 6); f(c, "#59608A")


def _tanya(c, t): c.save(); c.rotate(.1 * math.sin(t * 2.6)); el(c, 0, 0, 96, 96); f(c, "#6E7BE0", 1, "#ffffff", 8); T(c, "?", 0, 54, 150, "#ffffff"); c.restore()


def _masjid(c, t):
    glow(c, 0, -10, 180, "#FFE6A0", .5)
    for s in (-1, 1): rr(c, s * 92 - 13, -70, 26, 172, 4); f(c, "#F4EADB", 1, "#A88A6A", 3); pl(c, [(s * 92 - 18, -70), (s * 92 + 18, -70), (s * 92, -108)]); f(c, "#3E9C7A")
    c.rectangle(-72, 10, 144, 92); f(c, "#FFF7EA", 1, "#A88A6A", 3)
    c.new_path(); c.move_to(-66, 12); c.curve_to(-86, -40, -20, -56, 0, -92); c.curve_to(20, -56, 86, -40, 66, 12); c.close_path(); f(c, "#46AD88", 1, "#2C7A5E", 4)
    c.new_path(); c.arc(0, 62, 22, PI, 0); c.line_to(22, 102); c.line_to(-22, 102); c.close_path(); f(c, "#8A5A3C")
    c.new_sub_path(); c.arc(0, -110, 14, PI * .2, PI * 1.5); S(c, "#F0C95A", 6)


def _bunga(c, t):
    k = .75 + .25 * out(min(1, t / 1.2)); c.move_to(0, 106); c.curve_to(10, 60, -8, 30, 0, -10); S(c, "#4E9A6A", 11)
    for s in (-1, 1): c.save(); c.translate(0, 62); c.rotate(s * .95); el(c, 0, -34, 15, 36); f(c, "#6FB885"); c.restore()
    for i in range(8): c.save(); c.translate(0, -26); c.scale(k, k); c.rotate(i * PI / 4 + .06 * math.sin(t * 2)); el(c, 0, -50, 24, 38); f(c, "#F6A8B8" if i % 2 else "#EE8AA0"); c.restore()
    el(c, 0, -26, 26, 26); f(c, "#FFD95E", 1, "#C98A2E", 4)


def _bintang(c, t):
    glow(c, 0, 0, 200, "#FFE08A", .55); c.save(); c.rotate(.12 * math.sin(t * 2)); pl(c, [((100 if i % 2 == 0 else 46) * math.sin(i * PI / 5), -(100 if i % 2 == 0 else 46) * math.cos(i * PI / 5)) for i in range(10)]); f(c, "#FFD04E", 1, "#fff3c9", 8); c.restore()


def _gunung(c, t):
    pl(c, [(-118, 96), (-40, -28), (20, 96)]); f(c, "#7C8FB8"); pl(c, [(-70, 96), (28, -72), (118, 96)]); f(c, "#5E6E9C"); pl(c, [(-3, -20), (28, -72), (58, -18), (40, -28), (26, -10), (12, -28)]); f(c, "#ffffff")
    c.move_to(28, -72); c.line_to(28, -128); S(c, "#4A2C22", 6); w = 5 * math.sin(t * 6); pl(c, [(30, -128), (78, -116 + w), (30, -98)]); f(c, "#E2574C")


def _awan(c, t):
    for i in range(5):
        u = (t * 1.2 + i * .37) % 1; x = -64 + i * 32; c.move_to(x - u * 8, 34 + u * 74); c.line_to(x - u * 8 - 4, 54 + u * 74); S(c, "#A9DBFF", 6, 1 - u)
    for dx, dy, rx, ry in ((0, 0, 104, 42), (-46, -22, 48, 42), (10, -40, 58, 52), (60, -14, 44, 36)): el(c, dx, dy, rx, ry); f(c, "#7C86B8")
    el(c, 6, -46, 40, 30); f(c, "#939CCB")


def _centang(c, t): el(c, 0, 0, 94, 94); f(c, "#4FB06A", 1, "#ffffff", 9); c.move_to(-42, 4); c.line_to(-10, 38); c.line_to(48, -32); S(c, "#ffffff", 20)
def _silang(c, t):
    el(c, 0, 0, 94, 94); f(c, "#E2574C", 1, "#ffffff", 9)
    for s in (-1, 1): c.move_to(-34 * s, -34); c.line_to(34 * s, 34)
    S(c, "#ffffff", 20)


def _orang(c, t):
    for x, P_, s in ((66, dict(TEMAN, skin="#D99B6C", shirt="#4C8288", beard=True), .42), (-66, TEMAN, .42)):
        wajah(c, x, 6 * math.sin(t * 2.4 + x), 58, P_, t + x, "senyum", "#ffffff")


def _buku(c, t):
    for s in (-1, 1):
        c.new_path(); c.move_to(0, -50); c.curve_to(s * 30, -78, s * 80, -76, s * 112, -62); c.line_to(s * 112, 62); c.curve_to(s * 80, 48, s * 30, 46, 0, 74); c.close_path(); f(c, "#FFF7EA", 1, "#8A5A3C", 6)
        for k in range(4): c.move_to(s * 22, -34 + k * 24); c.line_to(s * 92, -42 + k * 24)
        S(c, "#C9B79A", 6)
    c.move_to(0, -50); c.line_to(0, 74); S(c, "#8A5A3C", 6)


def _api(c, t):
    for k, col in ((1, "#F2784B"), (.68, "#FFB03E"), (.38, "#FFE79A")):
        w = 8 * math.sin(t * 9 + k * 4); c.save(); c.translate(0, 98); c.scale(k, k); c.new_path(); c.move_to(0, 0); c.curve_to(-96, 0, -92, -84, -50, -122); c.curve_to(-46, -92, -30, -92, -22, -104); c.curve_to(-34, -160, 0, -186, 18 + w, -208); c.curve_to(16, -160, 90, -120, 80, -58); c.curve_to(74, -16, 44, 0, 0, 0); f(c, col); c.restore()


def _matahari(c, t):
    glow(c, 0, 0, 200, "#FFE08A", .6)
    for i in range(12): a = i * PI / 6 + t * .3; c.move_to(math.cos(a) * 80, math.sin(a) * 80); c.line_to(math.cos(a) * 108, math.sin(a) * 108)
    S(c, "#FFC24B", 11); el(c, 0, 0, 64, 64); f(c, "#FFD95E", 1, "#fff3c9", 7)


def _dus(c, w, h, x, y): rr(c, x - w / 2, y - h, w, h, 8); f(c, "#D09A5E", 1, "#8A5A32", 5); c.rectangle(x - 16, y - h, 32, h * .34); f(c, "#EBCB9C")
def _kotak(c, t): _dus(c, 190, 104, 0, 100); _dus(c, 140, 84, 8, -6)
def _laptop(c, t): laptop(c, 0, 60, 1.05, t)


def laptop(c, x, y, s, t, belakang=False):
    c.save(); c.translate(x, y); c.scale(s, s); pl(c, [(-104, -142), (104, -142), (104, 0), (-104, 0)]); f(c, "#A9AEBC" if belakang else "#23273B", 1, "#6A708F", 6)
    if belakang: heart(c, 0, -72, 15, "#D9DDE8")
    else:
        rr(c, -92, -130, 184, 118, 5); f(c, "#DCEBFF"); hs = (34, 58, 46, 80)
        for i, h in enumerate(hs): h2 = h * out(min(1, max(0, t * .7 - i * .15))); c.rectangle(-70 + i * 38, -22 - h2, 24, h2); f(c, ("#8CC7E8", "#6FAF7C", "#F6C14E", "#E2574C")[i])
    rr(c, -124, -2, 248, 18, 8); f(c, "#C3C8D6", 1, "#6A708F", 4); c.restore()


GAMBAR = dict(hp=_ponsel, chat=_chat, hati=_hati, patah=_patah, jam=_jam, kalender=_kalender, rumah=_rumah, uang=_uang, kopi=_kopi, koper=_koper,
              laptop=_laptop, kotak=_kotak, ide=_ide, tanya=_tanya, masjid=_masjid, bunga=_bunga, bintang=_bintang, gunung=_gunung, awan=_awan,
              centang=_centang, silang=_silang, orang=_orang, buku=_buku, api=_api, matahari=_matahari,
              follow=_follow, bagikan=_bagikan)


def benda(c, a, t, titik, s=1.0):
    for (nama, tb), (x, y) in zip(a["benda"], titik):
        p = back(pr(t, tb - .1, .38))
        if p <= 0: continue
        c.save(); c.translate(x, y + 9 * math.sin((t - tb) * 2.2)); c.scale(p * s, p * s)
        glow(c, 0, 0, 210, "#FFF1D0", .26); jenis, _, pukul = nama.partition(" ")          # "jam 9.30" -> jam, 9.30
        if pukul: j, _, m = pukul.partition("."); _jam(c, max(0, t - tb), int(j) * 60 + int(m or 0))
        else: GAMBAR[jenis](c, max(0, t - tb))
        c.restore()


# ---------- tokoh ----------
PEMAIN = dict(henri=HENRI, pegawai=PEGAWAI, bos=BOS)


def pemain(a): return PEMAIN[a.get("tokoh", "henri")]


def bicara(a, t, teman=False):
    """Gerak mulut. Suaranya milik Henri, jadi tokoh lain diam kecuali adegannya berlabel "bicara"."""
    if a.get("bicara"): return 0 if teman else mulut(t)
    return mulut(t) if (a["teman"]["tokoh"] if teman else a.get("tokoh", "henri")) == "henri" else 0


def sebagai_teman(a): return dict(a, tokoh=a["teman"]["tokoh"], emosi=a["teman"]["emosi"], pose=a["teman"]["pose"], teman=None)


# ---------- pose (mengikuti character sheet Henri) ----------
def _jempol(c, hands, P):
    for lebar, warna in ((32, "#A85F38"), (26, P["skin"])):
        for s in (-1, 1): x, y = hands[s]; c.move_to(x - s * 8, y - 12); c.line_to(x - s * 12, y - 38)
        S(c, warna, lebar)


def _jari(c, hands, P): x, y = hands[1]; c.move_to(x, y - 12); c.line_to(x + 3, y - 60); S(c, "#8A4A2A", 24); c.move_to(x, y - 12); c.line_to(x + 3, y - 60); S(c, P["skin"], 18)


def _telapak(c, hands, P):
    x, y = hands[1]
    for lebar, warna in ((19, "#A85F38"), (14, P["skin"])):
        for q, r in ((-1.05, 44), (-.42, 60), (-.08, 66), (.26, 64), (.6, 54)): c.move_to(x + 16 * math.sin(q), y - 16 * math.cos(q)); c.line_to(x + r * math.sin(q), y - r * math.cos(q))
        S(c, warna, lebar)


def _pegang(c, hands, x, y, P):
    for s in (-1, 1): el(c, x[s], y, 27, 24); f(c, P["skin"], 1, "#A85F38", 3.5)


def berpose(c, x, y, s, a, t, look=(0, 0), talk=None, **k):
    """Tokoh utama adegan berdiri dengan posenya. u = waktu sejak adegan mulai."""
    P = pemain(a)
    u, e, pose = t - a["mulai"], a["emosi"], a["pose"]
    m = bicara(a, t) if talk is None else talk
    g = out(min(1, u / .45)); w = math.sin(t * 3)
    L = R = (10, 4); tilt, hd, prop = 1.5 * math.sin(t * 1.3), 0, None
    if pose == "menyapa": R = (108 * g, 166 * g + 14 * math.sin(t * 9)); prop = _telapak; tilt = 3
    elif pose == "menjelaskan": L, R = (26, 60 + 10 * w), (30, 72 - 10 * math.sin(t * 2.3))
    elif pose == "tunjuk": R = (62 * g, 128 * g + 4 * w); prop = _jari; look = (.6, -.4)
    elif pose == "ide": R = (72 * g, 172 * g + 3 * w); L = (48, -62); prop = _jari; look = (.5, -.7)
    elif pose == "berhasil": L = R = (34 * g, 158 * g + 5 * math.sin(t * 6)); prop = _jempol
    elif pose == "berpikir": R = (-16 * g, -152 * g + 3 * w); L = (20, -70 * g); tilt = 6; look = (.5, -.8)
    elif pose == "dada": R = (22, -118 * g); tilt = 4
    elif pose == "berdoa": L = R = (20, -128 * g); hd = 6; prop = lambda c, h, P: (rr(c, -25, -192, 50, 78, 22), f(c, P["skin"], 1, "#A85F38", 3.5), c.move_to(0, -188), c.line_to(0, -120), S(c, "#A85F38", 3))
    elif pose == "panik":
        L, R = ((100, 212 + 5 * math.sin(t * 13 + q)) for q in (0, 1.5)); tilt = 2.5 * math.sin(t * 11); look = (.8 * math.sin(t * 5), -.2); e = "kaget" if e == "netral" else e
        prop = lambda c, h, P: air(c, 0, -420, 1.5, t)
    elif pose == "ketiduran": e = "tenang"; tilt = 13 + 1.5 * w; hd = 12; prop = lambda c, h, P: zzz(c, 120, -470, t)
    elif pose == "bahu": L = R = (30, 100 * g + 6 * w); tilt = 6 * math.sin(t * 1.5)
    elif pose == "lesu": L = R = (7, 2); hd = 8; tilt = 5; look = (0, .8) if look == (0, 0) else look
    elif pose == "ketik": L = R = (20, -46 + 3 * math.sin(t * 16)); hd = 8 if e in ("lelah", "sedih") else 2
    elif pose == "laptop": L = R = (24, -52); look = (0, .8); prop = lambda c, h, P: (laptop(c, 0, -62, .95, t, True), _pegang(c, h, {-1: -84, 1: 84}, -56, P))
    elif pose == "kotak": L = R = (26, -34); prop = lambda c, h, P: (_dus(c, 196, 104, 0, -30), _dus(c, 150, 74, 6, -134), _pegang(c, h, {-1: -92, 1: 92}, -52, P))
    elif pose == "antar":
        R = (30, 22); L = (30, 40)
        def prop(c, h, P):
            x, y = h[-1]; c.new_sub_path(); c.arc(x, y + 14, 24, PI, 0); S(c, "#8A5A32", 7); rr(c, x - 58, y + 14, 116, 132, 8); f(c, "#D09A5E", 1, "#8A5A32", 5); _pegang(c, h, {-1: x, 1: x}, y, P)
            x, y = h[1]; el(c, x + 6, y + 2, 66, 62); f(c, "#23273B", 1, "#0F1226", 5); c.save(); el(c, x + 6, y + 2, 66, 62); c.clip(); rr(c, x - 30, y - 22, 120, 44, 18); f(c, "#8FA8D0", .85); c.restore(); el(c, x - 34, y + 38, 24, 20); f(c, P["skin"], 1, "#A85F38", 3.5)
    k.setdefault("tilt", tilt); k.setdefault("hd", hd)
    person(c, x, y, s, P, t, e, aL=L, aR=R, talk=m, look=look, prop=prop and (lambda c, h: prop(c, h, P)), **k)


# ---------- tata adegan ----------
def zzz(c, x, y, t):
    for i in range(3): q = (t * .45 + i / 3) % 1; T(c, "z", x + 70 * q, y - 150 * q, 44 + 40 * q, "#DDE4FF", a=(1 - q) * .9)


def masuk(c, x, y, s, a, t, u, **k):
    """Tokoh berjalan masuk dari kanan kalau adegannya berlabel "datang"."""
    if a.get("datang") and u < 1.1: x += 620 * (1 - out(u / 1.1)); k["legs"] = "walk"
    berpose(c, x, y, s, a, t, **k)


def berdua(c, a, t, u, x1, x2, y, s, **k):
    masuk(c, x2, y, s, dict(sebagai_teman(a), datang=a.get("datang")), t, u, look=(-.8, 0), talk=bicara(a, t, True), **k)
    berpose(c, x1, y, s, a, t, look=(.8, 0), **k)


def t_berdiri(c, a, t, u, D):
    if a.get("teman"):
        cam(c, 1.0 + .06 * u / D, 540, 1100); tempat(c, a, t); berdua(c, a, t, u, 290, 790, FEET[a["tempat"]], .98); cuaca(c, a, t); benda(c, a, t, [(540, 770), (900, 760)], .85); return
    fy = FEET[a["tempat"]]; n = len(a["benda"]); z = 1.0 + .07 * u / D
    x = 520 if n != 1 else 440
    cam(c, z, 540, 1100); tempat(c, a, t); masuk(c, x, fy, 1.06, a, t, u, look=(.7, -.5) if n and t > a["benda"][0][1] else (0, 0)); cuaca(c, a, t)
    benda(c, a, t, [(790, 830)] if n == 1 else [(210, 830), (850, 830)], 1.05)


def t_dekat(c, a, t, u, D):
    fy = FEET[a["tempat"]]; n = len(a["benda"]); z = 1.0 + .06 * u / D
    if a.get("teman"):
        c.save(); cam(c, 1.28 * z, 540, 1130); tempat(c, a, t); c.restore(); cam(c, z, 540, 1100); berdua(c, a, t, u, 270, 810, 1950, 1.36, shadow=False); cuaca(c, a, t); benda(c, a, t, [(540, 760), (900, 740)], .85); return
    c.save(); cam(c, 1.28 * z, 540, 1130); tempat(c, a, t); c.restore()
    c.save(); cam(c, z, 540, 1100); berpose(c, 520 if not n else 400, 2060, 1.75, a, t, shadow=False, look=(.7, -.3) if n and t > a["benda"][0][1] else (0, 0)); cuaca(c, a, t)
    benda(c, a, t, [(840, 860), (850, 1180)], 1.05); c.restore()


def t_benda(c, a, t, u, D):
    c.save(); cam(c, 1.12 + .05 * u / D, 540, 1000); tempat(c, a, t); c.restore(); cuaca(c, a, t)
    n = len(a["benda"]); benda(c, a, t, [(520, 900)] if n == 1 else [(320, 900), (720, 900)], 2.1 if n == 1 else 1.55)
    b = 1 - out(min(1, u / .5)); berpose(c, 520, 2130 + 260 * b, 1.25, dict(a, pose="bahu" if a["pose"] == "bahu" else "lesu" if a["pose"] == "lesu" else "diam"), t, look=(0, -.9), hd=0, shadow=False)


def t_duduk(c, a, t, u, D):
    fy = FEET[a["tempat"]] - 10; z = 1.03 + .14 * ease(u / D)
    cam(c, z, 540, 1090); tempat(c, a, t)
    if a["tempat"] == "tamu": sofa(c, 520, fy - 30, 760)
    else: bench(c, 520, fy - 18, 560)
    if a["pose"] in ("panik", "ketiduran"): berpose(c, 520, fy, 1.05, a, t, legs="sit")
    else:
        aR = (22, -118) if a["pose"] in ("dada", "berdoa") else (22, -22)
        person(c, 520, fy, 1.05, pemain(a), t, a["emosi"], legs="sit", aL=(22, -22), aR=aR, tilt=2.5 * math.sin(t * 1.4), hd=4 * math.sin(t * 1.7), talk=bicara(a, t))
    cuaca(c, a, t); benda(c, a, t, [(830, 800), (210, 820)], 1.0)


def t_berjalan(c, a, t, u, D):
    fy = FEET[a["tempat"]]; q = u / D; cam(c, 1.06, 480 + 120 * q, 1090); tempat(c, a, t); s = math.sin(t * 7.2)
    jalan = dict(legs="walk", aL=(14 + 16 * s, 8), aR=(14 - 16 * s, 8), look=(.6, 0)); x = 260 + 470 * q
    if a.get("teman"): x = 200 + 300 * q; person(c, x + 370, fy, 1.0, PEMAIN[a["teman"]["tokoh"]], t + .35, a["teman"]["emosi"], talk=bicara(a, t, True), **jalan)
    person(c, x, fy, 1.03, pemain(a), t, a["emosi"], talk=bicara(a, t), **jalan); cuaca(c, a, t)
    benda(c, a, t, [(800, 800), (250, 800)], 1.0)


def t_hp(c, a, t, u, D):
    """Henri menatap HP, layar besar di sampingnya bergulir."""
    c.save(); cam(c, 1.03 + .05 * u / D, 540, 1080); tempat(c, a, t)
    b = 1 - out(min(1, u / .45)); w, h = 430, 700
    person(c, 285, FEET[a["tempat"]] + 10, 1.0, pemain(a), t, a["emosi"], aL=(16, -108), aR=(16, -108), ph="both", look=(.5, .8), screen=.8, tilt=4, hd=6)
    big_phone(c, 760 + 500 * b, 1060, w, h, .04 + .01 * math.sin(t * 1.3)); y = sum(ease(pr(u, .7 + i * 1.3, .4)) for i in range(int(D) + 1)) * 460
    c.save(); c.scale(.67, .67)
    for i in range(int(D) + 3):
        yy = 40 + i * 687 - y / .67 * 1.0
        if -950 < yy < h / .67: c.rectangle(0, yy, w / .67, 940); f(c, "#F4F6FB"); post(c, yy, w / .67, i % 3, a["mulai"] + .2 + max(0, i - .5) * 1.3, t)
    c.restore(); end_phone(c, w, h); cuaca(c, a, t); benda(c, a, t, [(240, 800)], .9); c.restore()


def t_teman(c, a, t, u, D):
    fy = FEET[a["tempat"]]; cam(c, 1.0 + .09 * u / D, 540, 1090); tempat(c, a, t)
    if a["tempat"] == "tamu": sofa(c, 540, fy - 40, 940)
    else: bench(c, 540, fy - 20, 880, "#9C6A45")
    kawan = a.get("teman"); e = a["emosi"]; dengar = e in ("tenang", "senyum", "netral"); b = .2 + .55 * abs(math.sin(t * 8)) * (mulut(t) > .1)
    m1, m2 = (bicara(a, t), bicara(a, t, True)) if kawan else (0 if dengar else bicara(a, t), b if dengar else 0)
    if kawan: dengar = m2 > 0 or (m1 == 0 and not a.get("bicara") and a.get("tokoh") != "henri")
    person(c, 310, fy, .99, pemain(a), t, "senyum" if e == "netral" else e, legs="sit", aL=(20, -20), aR=(24, -24) if dengar else (30, 62 + 10 * math.sin(t * 5)), look=(.9, 0), tilt=5 + (2.2 * math.sin(t * 4.5) if dengar else 0), talk=m1)
    person(c, 760, fy, .99, PEMAIN[kawan["tokoh"]] if kawan else TEMAN, t + 1.3, kawan["emosi"] if kawan and kawan["emosi"] != "netral" else "senyum", legs="sit", aR=(20, -20), aL=(30, 58 + 12 * math.sin(t * 5)) if dengar else (24, -24), look=(-.9, 0), tilt=-5, talk=m2)
    p = back(pr(u, .35, .3)); x = 740 if dengar else 330
    if p > 0 and not a["benda"]: bubble(c, x, 850, 380, 190, "#FFF3DC" if dengar else "#ffffff", (x + (20 if dengar else -20), 1000), p=p); wave_txt(c, x - 150, 790, 300, 4, "#C79A6A", pr(u, .5, min(2.2, D * .6))); c.restore()
    cuaca(c, a, t); benda(c, a, t, [(x, 830), (540 + (540 - x) * 1.05, 830)], 1.0)


def t_ramai(c, a, t, u, D):
    k = ease(u / D); cam(c, 1.06 + .2 * k, 540, 1080 + 60 * k); tempat(c, a, t); fy = FEET[a["tempat"]]
    for i in range(7): v = (1 if i % 2 else -1) * (270 + 36 * i); sil(c, (i * 190 + v * u + 4000) % 1500 - 200, fy - 100, .88, i, t, v)
    person(c, 540, fy - 20, 1.0, pemain(a), t, "sedih" if a["emosi"] == "netral" else a["emosi"], look=(.9 * math.sin(t * 2.2), 0), tilt=3 * math.sin(t * 1.1))
    for i in range(3): v = (1 if i % 2 else -1) * (560 + 60 * i); sil(c, (i * 1100 + v * u + 6600) % 3300 - 900, fy + 260, 1.38, i + 5, t, v, col="#080B20")
    cuaca(c, a, t); benda(c, a, t, [(800, 800), (250, 800)], .95)


def t_kasur(c, a, t, u, D):
    z = 1.32 - .26 * ease(min(1, u / 1.6)); cam(c, z, 600, 1130); pg = a["tempat"] == "pagi"
    bg(c, "pagi" if pg else "bed", pagi if pg else bedroom)
    e = a["emosi"]; bed(c, t, 0, "tutup" if e == "tenang" else "lelah" if e == "netral" else e, 0, P=dict(pemain(a), kacamata=False))
    if not pg and e == "tenang":
        for i in range(3): q = (t * .45 + i / 3) % 1; T(c, "z", 700 - 90 * q, 960 - 200 * q, 50 + 44 * q, "#DDE4FF", a=(1 - q) * .9)
    benda(c, a, t, [(560, 800), (800, 800)], .95)


def kursi(c, x, y):
    """Kursi kantor dari depan. y = lantai."""
    c.move_to(x, y - 150); c.line_to(x, y - 40); S(c, "#1A1D30", 22)
    for dx in (-110, -56, 56, 110): c.move_to(x, y - 44); c.line_to(x + dx, y - 14); S(c, "#1A1D30", 14); el(c, x + dx, y - 8, 13, 12); f(c, "#0F1226")
    rr(c, x - 128, y - 610, 256, 390, 58); f(c, "#2E8C84", 1, "#12403F", 6); rr(c, x - 98, y - 582, 196, 330, 42); f(c, "#3FA79D")
    for yy in (-500, -400): c.move_to(x - 78, y + yy); c.line_to(x + 78, y + yy); S(c, "#2E8C84", 6)
    rr(c, x - 146, y - 234, 292, 84, 34); f(c, "#3FA79D", 1, "#12403F", 6)
    for s in (-1, 1): rr(c, x + s * 158 - 22, y - 330, 44, 120, 18); f(c, "#1F2A44", 1, "#0F1226", 4)


def meja_kerja(c, x, y, w, tumpukan=0, layar=True, t=0):
    """Meja kantor dari depan. Tumpukan = tinggi kertas (0 sampai 1)."""
    rr(c, x - w / 2 + 24, y - 214, w - 48, 214, 8); f(c, "#8A5638", 1, "#4A2C22", 5); rr(c, x - w / 2 + 54, y - 180, w - 108, 140, 6); S(c, "#744530", 5)
    rr(c, x - w / 2, y - 240, w, 36, 12); f(c, "#B87A50", 1, "#4A2C22", 5)
    for s, n in ((-1, 3 + round(9 * tumpukan)), (1, round(7 * tumpukan))):
        for i in range(n): rr(c, x + s * (w / 2 - 84) - 62 + (i * 37 % 13 - 6), y - 256 - i * 15, 124, 14, 3); f(c, ("#FFFDF5", "#EDE6D6", "#DCE6F6")[i % 3], 1, "#9A9284", 2)
    if not tumpukan: cangkir(c, x + w / 2 - 80, y - 242, t, .8)
    if layar: laptop(c, x, y - 252, .8, t, True)


def t_meja(c, a, t, u, D):
    """Tokoh utama duduk di balik meja kerja. Tokoh kedua berdiri di sampingnya."""
    fy = FEET[a["tempat"]]; dua = a.get("teman"); n = len(a["benda"]); x = 335 if dua else 520; tidur = a["pose"] == "ketiduran"
    cam(c, 1.02 + .1 * ease(u / D), 540, 1130); tempat(c, a, t); kursi(c, x, fy - 40)
    if tidur or a["pose"] in ("panik", "berpikir", "menyapa", "dada", "bahu", "tunjuk", "ide", "berhasil", "berdoa"): b = a
    else: b = dict(a, pose="ketik")
    berpose(c, x, fy - 96, 1.0, b, t, legs="sit", shadow=False, look=(.8, -.1) if dua else (0, .6) if b["pose"] == "ketik" else (0, 0))
    meja_kerja(c, x, fy + 6, 600, 1 if a["emosi"] == "lelah" else 0, not tidur, t)
    if dua: masuk(c, 815, fy + 24, .98, dict(sebagai_teman(a), datang=a.get("datang")), t, u, look=(-.8, .2), talk=bicara(a, t, True))
    cuaca(c, a, t); benda(c, a, t, [(570 if dua else 840, 780), (200, 780)], .95)


def t_kursi_kosong(c, a, t, u, D):
    """Meja kerja dengan kursi yang ditinggalkan. Tokohnya berdiri di samping, menatap kursi itu."""
    fy = FEET[a["tempat"]]; dua = a.get("teman"); x = 540 if dua else 700
    cam(c, 1.0 + .08 * ease(u / D), 540, 1130); tempat(c, a, t); glow(c, x, fy - 460, 420, "#FFF1D0", .5); kursi(c, x, fy - 40); meja_kerja(c, x, fy + 6, 500 if dua else 560, 0, False, t)
    if dua: masuk(c, 920, fy + 40, .92, dict(sebagai_teman(a), datang=a.get("datang")), t, u, look=(-.9, .2), talk=bicara(a, t, True))
    berpose(c, 180 if dua else 235, fy + 40, .92 if dua else 1.0, a, t, look=(.9, .2)); cuaca(c, a, t); benda(c, a, t, [(x, 740), (260, 740)], .9)


TATA = dict(berdiri=t_berdiri, dekat=t_dekat, benda=t_benda, duduk=t_duduk, berjalan=t_berjalan, hp=t_hp, teman=t_teman, ramai=t_ramai, kasur=t_kasur,
            meja=t_meja, **{"kursi kosong": t_kursi_kosong})


def adegan(c, a, t):
    c.save(); TATA[a["tata"]](c, a, t, max(0, t - a["mulai"]), max(1.2, a["selesai"] - a["mulai"])); c.restore()
    vig(c, .28 if a["tempat"] in ("fajar", "pagi") else .5); shade_top(c, .6)
    if a["angka"]:
        p = back(pr(t, a["mulai"] + .12, .3))
        if p > 0: c.save(); c.translate(520, 262); c.scale(p * .9, p * .9); el(c, 0, 0, 64, 64); f(c, AMBAR); T(c, str(a["angka"]), 0, 28, 80, GELAP); c.restore()


# ---------- teks ----------
def subtitle(c, t, y=418):
    q = None
    for i, z in enumerate(FRASA):
        nx = FRASA[i + 1][0][1] if i + 1 < len(FRASA) else DUR
        if z[0][1] - .06 <= t < min(nx - .06, z[-1][2] + .7): q = z
    if not q: return
    size, sp = 70, 20
    lebar = max(TW(c, k[0], size) for k in q)
    if lebar > 860: size = size * 860 / lebar
    baris, w = [[]], 0
    for k in q:
        ww = TW(c, k[0], size)
        if baris[-1] and w + ww + sp > 860: baris.append([]); w = 0
        baris[-1].append((k, ww)); w += ww + sp
    kini = max((k[1] for k in q if k[1] - .04 <= t), default=-1)
    a = out(pr(t, q[0][1] - .06, .16)); yy = y + (46 if len(baris) == 1 else 0) + (1 - a) * 18
    for b in baris:
        x = W / 2 - (sum(z[1] for z in b) + sp * (len(b) - 1)) / 2 - 20
        for (s, m, e, kunci), ww in b:
            on = m == kini and t < e + .05
            if on: rr(c, x - 13, yy - 62, ww + 26, 86, 20); f(c, AMBAR, cl(.6 + back(pr(t, m - .04, .16))))
            T(c, s, x, yy, size, GELAP if on else "#FFD67C" if kunci and t >= m else "#FFFFFF", "l", a * (1 if t >= m - .04 else .74), stroke=None if on else "#0C1026", sw=12)
            x += ww + sp
        yy += 94


def lencana(c, s, x, y, besar=96, miring=-.035):
    c.save(); c.translate(x, y); c.rotate(miring); w = TW(c, s, besar)
    if w > 760: besar *= 760 / w; w = 760
    rr(c, -w / 2 - 46, -besar * .77, w + 92, besar * 1.33, 30); f(c, AMBAR); T(c, s, 0, besar * .27, besar, GELAP); c.restore()


def penutup(c, t):
    m = P["akhir_vo"] + .25
    if not P["penutup"] or t < m: return
    e = ease(pr(t, m, .4)); c.rectangle(0, 0, W, H); f(c, "#070A1E", .82 * e); p = back(pr(t, m + .15, .4))
    if p <= 0: return
    baris, kini = [], ""
    for k in P["penutup"].split():
        if kini and TW(c, kini + " " + k, 84) > 820: baris.append(kini); kini = k
        else: kini = (kini + " " + k).strip()
    baris.append(kini)
    c.save(); c.translate(520, 900); c.scale(p, p)
    for i, b in enumerate(baris): T(c, b, 0, (i - len(baris) + 1) * 104, min(84, 84 * 820 / TW(c, b, 84)), "#ffffff", stroke="#0C1026", sw=12)
    if P["akun"]: lencana(c, P["akun"], 0, 120, 52)
    c.restore()


def frame(t):
    i = max(k for k, a in enumerate(ADEGAN) if a["mulai"] <= t + 1e-6); a = ADEGAN[i]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    k = a["transisi"]; p = (t - a["mulai"]) / min(.55 if k == "fade" else .36, (a["selesai"] - a["mulai"]) * .5)
    if i and p < 1:
        A, B = (cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H) for _ in "ab"); adegan(cairo.Context(A), ADEGAN[i - 1], t); adegan(cairo.Context(B), a, t); e = ease(p)
        if k in ("up", "side"):
            e = out(p); dx, dy = (0, H) if k == "up" else (W, 0); c.set_source_surface(A, -dx * e, -dy * e); c.paint(); c.set_source_surface(B, dx * (1 - e), dy * (1 - e)); c.paint()
        elif k == "zoom":
            for srf, z, al in ((A, 1 + .5 * e, 1), (B, 1.25 - .25 * e, e)): c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); c.set_source_surface(srf, 0, 0); c.paint_with_alpha(al); c.restore()
        else:
            c.set_source_surface(A, 0, 0); c.paint(); c.set_source_surface(B, 0, 0); c.paint_with_alpha(e)
            if k == "warm": glow(c, 540, 960, 1300, "#FFD796", .8 * math.sin(PI * p))
    else: adegan(c, a, t)
    if P["judul"] and i == 0 and not a["angka"]:
        c.save(); z = 1 + .18 * (1 - out(pr(t, 0, .35))); c.translate(520, 262); c.scale(z, z); lencana(c, P["judul"], 0, 0, 84); c.restore()
    subtitle(c, t); penutup(c, t)
    if P["akun"]: T(c, P["akun"], W / 2 - 20, 150, 28, "#ffffff", a=.55, stroke="#0C1026", sw=5)
    return s


# ---------- keluaran ----------
def pratinjau(path, keluar):
    muat(path); kol = 5; w, h = 300, 533; baris = -(-len(ADEGAN) // kol)
    S_ = cairo.ImageSurface(cairo.FORMAT_RGB24, w * kol, h * baris); c = cairo.Context(S_)
    for i, a in enumerate(ADEGAN):
        t = min(a["mulai"] + (a["selesai"] - a["mulai"]) * .72, P["akhir_vo"])
        c.save(); c.translate(i % kol * w, i // kol * h); c.scale(w / W, w / W); c.set_source_surface(frame(t), 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.rectangle(0, 0, W, H); c.fill()
        el(c, 90, 1810, 66, 66); f(c, "#ffffff"); T(c, str(a["no"]), 90, 1838, 76, "#C2683C"); c.restore()
    S_.write_to_png(keluar)


def _bagian(job):
    path, n, i0, i1, d = job
    if not P: muat(path)
    o = f"{d}/{n:04d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", o], stdin=subprocess.PIPE)
    for k in range(i0, i1):
        s = frame(k / FPS); s.flush(); p.stdin.write(s.get_data())
    p.stdin.close()
    if p.wait(): raise RuntimeError("ffmpeg gagal")
    return i1 - i0


def render(path, suara, keluar, d="/tmp/potongan"):
    muat(path); os.makedirs(d, exist_ok=True)
    for x in os.listdir(d): os.remove(f"{d}/{x}")
    N, B = round(DUR * FPS), 60
    jobs = [(path, n, i, min(N, i + B), d) for n, i in enumerate(range(0, N, B))]
    selesai = 0
    with mp.Pool(int(os.environ.get("HENRI_PROSES") or os.cpu_count() or 2)) as pool:
        for n in pool.imap_unordered(_bagian, jobs): selesai += n; print(f"PERSEN {100 * selesai // N}", flush=True)
    with open(f"{d}/daftar.txt", "w") as g: g.writelines(f"file '{d}/{j[1]:04d}.mp4'\n" for j in jobs)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/daftar.txt", "-i", suara, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", keluar], check=True)


if __name__ == "__main__":
    {"pratinjau": pratinjau, "render": render}[sys.argv[1]](*sys.argv[2:])
