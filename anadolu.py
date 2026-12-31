"""TCG Anadolu (L-400) - 1:1000 su hatti maketi (1 mm = 1 m).
u: ski-jump ucundan kica mesafe, y: iskele +, z: su hatti 0. Model X = BOL - u (pruva +X).
Oranlar fotograflardan cikarildi, olculer README'de.

Kullanim: python anadolu.py <klasor>
"""
import json, os, shutil, sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType, OpType
from ortak import BOSLUK, PAH, cs, hull_pts, union, yazi, ots, ayikla, stl_yaz

D = 19.7            # ucus guvertesi
KIC_D = 14.0        # kic baglama guvertesi
BOL = 107.5         # govde ek yeri (3 numarali inis cizgisine denk)
ADA_Z = 30.5        # ada cati hizasi
KIC = 231.5         # ayna yuzu; kapak ust sahanligi 232'ye tasar
OY = 0.25           # guverte cizgisi derinligi


def X(u):
    return BOL - u


def H(pts):
    """(u, y, z) noktalarinin dis bukey zarfi"""
    return hull_pts([(X(u), y, z) for u, y, z in pts])


def box(u0, u1, y0, y1, z0, z1):
    return H([(u, y, z) for u in (u0, u1) for y in (y0, y1) for z in (z0, z1)])


def kesik(u0, u1, y0, y1, z0, v0, v1, w0, w1, z1):
    """altta [u0,u1]x[y0,y1], ustte [v0,v1]x[w0,w1]"""
    return H([(u, y, z0) for u in (u0, u1) for y in (y0, y1)] +
             [(u, y, z1) for u in (v0, v1) for y in (w0, w1)])


def plan(pts, z0, z1):
    """ustten gorunus (u,y) poligonu"""
    return cs([(X(u), y) for u, y in pts]).extrude(z1 - z0).translate([0, 0, z0])


def cyl(u, y, z0, z1, r0, r1=None, seg=32):
    return Manifold.cylinder(z1 - z0, r0, r0 if r1 is None else r1, seg).translate([X(u), y, z0])


def cubuk(p, q, r, seg=16):
    a = np.array([X(p[0]), p[1], p[2]], float); b = np.array([X(q[0]), q[1], q[2]], float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); n /= np.linalg.norm(n)
    m = np.cross(d, n)
    t = np.linspace(0, 2*np.pi, seg, endpoint=False)
    return hull_pts([c + r*(np.cos(i)*n + np.sin(i)*m) for c in (a, b) for i in t])


def raf(u0, u1, y_ic, y_dis, z, t=0.6):
    """bordadan cikan sahanlik; alti 45 derece"""
    w = abs(y_dis - y_ic)
    return H([(u, y, zz) for u in (u0, u1) for y, zz in
              ((y_ic, z - w), (y_ic, z + t), (y_dis, z + t), (y_dis, z))])


# ------------------------------------------------------------ govde
def D_ust(u):
    return D + 4.3*((48 - u)/48)**2 if u < 48 else D


def interp(u, tablo):
    a = np.array(tablo, float)
    return float(np.interp(u, a[:, 0], a[:, 1]))


# u, yari en
ISKELE = [(0, 8.5), (3, 10.5), (8, 12.6), (20, 14.4), (34, 15.4), (232, 15.4)]
SANCAK = [(0, 1.5), (4, 3.5), (10, 7.5), (20, 12.2), (35, 15.4), (232, 15.4)]
SU = [(18, 0.25), (26, 3.0), (36, 6.6), (50, 10.6), (68, 13.4), (90, 14.7), (110, 15.0), (210, 15.0), (232, 14.4)]
KASARA = [(18, 0), (12, 6), (7, 11), (2.5, 17.5), (0, 22.2)]     # pruva bodoslamasi (u, z)


def z_alt(u):
    return 0.0 if u >= 18 else interp(u, KASARA[::-1])


def yari(u, z, kenar):
    """z yuksekliginde yari en; bordanin yatikligi 45 dereceyi gecmez"""
    za = z_alt(u); top = D_ust(u)
    wl = interp(max(u, 18), SU) if u >= 18 else 0.25
    w = interp(u, kenar)
    k = min(1.0, max(0.0, w - wl)/(top - za))
    return wl + k*(z - za)


def govde_kati():
    us = sorted(set([0, 1.2, 2.5, 4.5, 7, 9.5, 12, 15, 18, 22, 26, 30, 35, 40, 44, 48, 110, 160, 210, 222, 232] +
                    [float(u) for u in np.r_[np.arange(2, 40, 1.0), np.arange(40, 92, 2.0)]]))
    kes = []
    for u in us:
        top = D_ust(u) if u <= 222 else KIC_D
        za = z_alt(u)
        kes.append([(u, s*yari(u, z, k), z) for z in (za, top) for s, k in ((1, ISKELE), (-1, SANCAK))])
    m = union(H(a + b) for a, b in zip(kes, kes[1:]) if not (a[0][0] >= 222))
    # 222'de basamak: kic guvertesi
    a = [(222, s*yari(222, z, ISKELE), z) for z in (0, KIC_D) for s in (1, -1)]
    b = [(KIC, s*yari(KIC, z, ISKELE), z) for z in (0, KIC_D) for s in (1, -1)]
    return m + H(a + b)


def guverte_cizgisi_disi():
    """sancak pruvada ucus guvertesinin altinda kalan on guverte"""
    return plan([(35, -20), (35, -15.6), (32, -6.5), (2, -2.0), (-3, -2.0), (-3, -20)], 15.0, 40)


def nis(u0, u1, z0, z1, yon, der, pay=0.0):
    """borda oyugu: arka duvar borda yuzunden der iceride, tavan kisa kopru"""
    kenar = ISKELE if yon > 0 else SANCAK
    return H([(u, yon*y, z) for u in (u0 - pay, u1 + pay) for y in (yari(u, z0, kenar) - der - pay, 20)
              for z in (z0 - pay, z1 + pay)])


def bot(u0, u1, yon, z0):
    ym = yon*(15.4 - 1.5)
    return H([(u, ym + s*.9, z) for u in (u0 + 1.0, u1 - 2.2) for s in (1, -1) for z in (z0 - .1, z0 + 1.7)] +
             [(u1 - .9, ym, z) for z in (z0 + .5, z0 + 1.7)] +
             [(u, ym + s*.5, z0 + 2.4) for u in (u0 + 3.0, u0 + 5.0) for s in (1, -1)])


def cember(u0, u1, z0, z1, w=0.45, yuvarlak=0.0):
    """yandan gorunuste (X,z) cerceve"""
    q = CrossSection.square([u1 - u0 - 2*yuvarlak, z1 - z0 - 2*yuvarlak]).translate([X(u1) + yuvarlak, z0 + yuvarlak])
    if yuvarlak:
        q = q.offset(yuvarlak, JoinType.Round, 2.0, 24)
    return q - q.offset(-w, JoinType.Round, 2.0, 24)


def yan(kesit, yon):
    """(X,z) kesitini borda boyunca uzat"""
    p = kesit.extrude(19).rotate([90, 0, 0])            # y: -19..0
    p = p.translate([0, -1, 0])                          # -20..-1
    return p if yon < 0 else p.mirror([0, 1, 0])


def yuzey(govde, yon, kesit, h):
    """borda yuzunden h kadar kabartma (h>0) ya da oyma (h<0)"""
    pr = yan(kesit, yon)
    if h > 0:
        return (govde.translate([0, yon*h, 0]) - govde) ^ pr
    return (govde - govde.translate([0, yon*h, 0])) ^ pr


def L400(u_orta, z, boy, yon):
    c, w = yazi("L400", boy, boy*0.13)
    c = c.translate([-w/2, 0])
    if boy > 3:
        c = c.offset(0.03, JoinType.Round, 2.0, 8)
    if yon > 0:                      # iskeleden bakinca ekranin sagi -X
        c = c.mirror([1, 0])
    return c.translate([X(u_orta), z])


# ------------------------------------------------------------ guverte isaretleri
def serit(p, q, w=0.55):
    a, b = np.array([X(p[0]), p[1]], float), np.array([X(q[0]), q[1]], float)
    d = (b - a)/np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])*w/2
    return cs([a + n, b + n, b - n, a - n])


def kesikli(p, q, dolu=1.6, bos=0.8, w=0.5):
    p, q = np.array(p, float), np.array(q, float)
    L = np.linalg.norm(q - p); d = (q - p)/L
    out, t = [], 0.0
    while t < L - .5:
        out.append(serit(p + d*t, p + d*min(t + dolu, L), w)); t += dolu + bos
    return out


def cerceve_u(u0, u1, y0, y1):
    k = [(u0, y0), (u1, y0), (u1, y1), (u0, y1), (u0, y0)]
    return [s for a, b in zip(k, k[1:]) for s in kesikli(a, b, 1.3, 0.6)]


def rakam(ch, u, y, boy=3.0):
    c, w = yazi(ch, boy)
    c = c.translate([-w/2, -boy/2]).offset(0.04, JoinType.Round, 2.0, 8).rotate(-90)   # pruvadan okunur
    return c.translate([X(u), y])


def isaretler():
    beyaz, sari, turuncu = [], [], []
    # ski-jump pist cizgileri (iskele)
    for a, b, c in (((105, 7.0), (60, 8.6), (2.5, 9.2)), ((105, 5.2), (60, 6.6), (2.5, 6.6))):
        beyaz += [serit(a, b), serit(b, c)]
    sari += kesikli((100, 6.1), (60, 7.6), 1.4, 3.0, 0.45) + kesikli((60, 7.6), (5, 7.9), 1.4, 3.0, 0.45)
    # nokta cizgileri (fotograftan izdusum)
    for a, b in (((55, -5), (48, -14.5)), ((74, 4.2), (69, -1.0)), ((80, -1.0), (79, 4.3)), ((49, -3.5), (48, 4.3)),
                 ((44, 3.4), (39, -1.5)), ((46, 9.2), (38.5, 10.4)), ((34, 10.6), (28, 11.2)), ((94, 10.6), (90, 10.4)),
                 ((77, 10.0), (69, 10.2))):
        beyaz.append(serit(a, b, 0.8))
    # inis noktasi enine cizgileri
    for u in (42, 73, BOL, 135, 165):
        beyaz.append(serit((u, 9.4), (u, 14.0), 0.8))
    beyaz += [serit((197, -11.5), (193.5, 8), 0.8), serit((204, 8.1), (194, 9), 0.6), serit((203, 5.6), (185, 6.6), 0.6),
              serit((185, 6.6), (110, 6.8), 0.6)]
    for ch, u, y in (("1", 38, 3.0 + 9.0), ("2", 69, 11.9), ("3", 102.5, 11.8), ("4", 131, 11.8), ("5", 161, 11.8),
                     ("6", 190, 11.8)):
        beyaz.append(rakam(ch, u, y))
    # pruva ucunda sari cizgi
    sari.append(serit((2.6, -0.6), (2.6, 9.6), 1.2))
    # sancak on asansor ve kare (turuncu tarali)
    turuncu += cerceve_u(72, 92.3, -11.2, -1.6) + cerceve_u(60.5, 68, -8.2, -4.0)
    # kic: koyu dikdortgen (asansor) cercevesi
    turuncu += cerceve_u(207, 219.5, -4.0, 8.0)
    koyu = [cs([(X(u), y) for u, y in ((207.5, -3.5), (219, -3.5), (219, 7.5), (207.5, 7.5))])]
    T = lambda l: CrossSection.batch_boolean(l, OpType.Add)
    return T(beyaz), T(sari), T(turuncu), koyu[0]


def ust_dilim(kesit, g):
    """guverte yuzeyinden OY derinlige kadar (ski-jump egrisini izler)"""
    pr = kesit.extrude(20).translate([0, 0, D - 2])
    return (g - g.translate([0, 0, -OY])) ^ pr


# ------------------------------------------------------------ gecmeler
def yamuk(w, h, p):
    """(a,b) kesiti: +b yonundeki iki kose pahli"""
    return [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2 - p), (w/2 - p, h/2), (-w/2 + p, h/2), (-w/2, h/2 - p)]


def pim_z(poly, u, y, z, boy):
    """yukari bakan pim; (a,b) = (X,y) ofseti. kokte 0.6 gomulu"""
    c = cs([(X(u) + a, y + b) for a, b in poly])
    d = lambda k, zz: k.extrude(0.01).translate([0, 0, zz])
    return (Manifold.batch_hull([d(c, z - .6), d(c, z + boy - .4)]) +
            Manifold.batch_hull([d(c, z + boy - .4), d(c.offset(-.3, JoinType.Miter, 4), z + boy - .01)]))


def yuva_z(poly, u, y, z, derin):
    """z yuzunden yukari giren soket, agzi pahli"""
    c = cs([(X(u) + a, y + b) for a, b in poly]).offset(BOSLUK, JoinType.Miter, 4)
    d = lambda k, zz: k.extrude(0.01).translate([0, 0, zz])
    return (c.extrude(derin + .1).translate([0, 0, z - .1]) +
            Manifold.batch_hull([d(c.offset(PAH, JoinType.Miter, 4), z - .01), d(c, z + PAH)]))


# D, dikdortgen, pahli: hicbiri ters ya da yanlis yere girmez
P_ADA1 = [(-3, -1.8), (3, -1.8), (3, 0.6), (1.8, 1.8), (-3, 1.8)]
P_ADA2 = [(min(2.2*np.cos(t), 1.4), 2.2*np.sin(t)) for t in np.linspace(0, 2*np.pi, 32, endpoint=False)]
P_RADAR = [(-1.6, -1.6), (1.6, -1.6), (1.6, 0), (0, 1.6), (-1.6, 1.6)]
P_DIREK = [(-2.4, -1.4), (2.4, -1.4), (2.4, -.2), (.8, 1.4), (-2.4, 1.4)]
P_STAND1 = [(-4, -2.5), (4, -2.5), (4, 1.0), (2.5, 2.5), (-4, 2.5)]
P_STAND2 = [(-3, -2.5), (3, -2.5), (3, 2.5), (-1.5, 2.5), (-3, 1.0)]

ADA_PIM = ((P_ADA1, 99.0, -10.8), (P_ADA2, 150.0, -10.8))
RADAR_PIM = (P_RADAR, 103.5, -10.6, 33.4)
DIREK_PIM = (P_DIREK, 164.0, -10.8, ADA_Z)
STAND_PIM = ((P_STAND1, 62.0, 0.0), (P_STAND2, 165.0, 0.0))
# ek yeri kamalari: (ad, y, genislik, yukseklik)
KAMA = ((6.5, 9.0, 5.0), (-7.0, 6.0, 5.0))
KAMA_Z, KAMA_BOY = 3.0, 14.0


def kama_kesit(y, w, h, o=0.0):
    """(y,z) kesiti, ust koseler 45 derece"""
    c = cs([(y + a, KAMA_Z + h/2 + b) for a, b in yamuk(w, h, 1.4)])
    return c.offset(o, JoinType.Miter, 4) if o else c


def x_prizma(kesit, u0, u1):
    """(y,z) kesitini u0..u1 boyunca uzat"""
    return kesit.extrude(u1 - u0).transform([[0, 0, 1, X(u1)], [1, 0, 0, 0], [0, 1, 0, 0]])


# ------------------------------------------------------------ parcalar
def govde_yap():
    g = govde_kati() - guverte_cizgisi_disi()
    ham = g

    # borda kenari sahanliklari (ag yuvalari)
    ekle = []
    for a, b in ((36, 60), (60, 105), (110, 150), (150, 200), (200, 221)):
        ekle.append(raf(a, b - .8, 14.6, 16.0, D - .6))
    for a, b in ((36, 60), (60, 91), (178, 200), (200, 221)):
        ekle.append(raf(a, b - .8, -14.6, -16.0, D - .6))
    # borda oyuklari: (u0, u1, taban, tavan, yon, derinlik)
    OYUK = ((23.5, 32.5, 15.0, 18.3, 1, 2.0), (85, 89.5, 14.4, 17.4, 1, 2.2), (95, 106.4, 12.6, 17.0, 1, 2.8),
            (154.5, 158, 15.0, 17.6, 1, 2.0), (166, 177, 13.2, 17.4, 1, 2.8), (178, 189, 13.4, 17.6, -1, 2.8),
            (120.5, 123.5, 14.6, 17.4, -1, 2.0), (172, 175, 14.6, 17.4, -1, 2.0))
    oyuk = [nis(*o) for o in OYUK]
    g = g - union(oyuk)
    # sancakta egik destek kaburgalari; bordanin iceride kaldigi yerde 45 derece ayakla baglanir, oyukta tavandan baslar
    for u in np.r_[np.arange(40, 90, 3.2), np.arange(180, 220, 3.2)]:
        uclar, iy = [(-15.2, 16.6), (-15.2, D), (-15.9, D)], 15.2
        for _ in range(6):
            iy = min(15.2, yari(u, 16.6 - (15.2 - iy), SANCAK) - .2)
        if iy < 15.2:
            uclar += [(-iy, 16.6 - (15.2 - iy)), (-iy, D)]
        ekle.append(H([(uu, y, z) for uu in (u, u + .6) for y, z in uclar]) - union(oyuk))
    botlar, dikme = [], []
    for u0, u1, z0, z1, yon, der in OYUK:
        if u1 - u0 > 10:                       # botlu oyuklar: bot ve iki matafora dikmesi
            botlar.append(bot(u0, u1, yon, z0))
            dikme += [box(u, u + .8, yon*14.6, yon*15.3, z0 - .1, z1 + .1) for u in (u0 + 2.4, u1 - 3.6)]
        elif u0 > 40:                          # kucuk oyuklar: sahanlik ve donanim
            w = yari((u0 + u1)/2, z0, ISKELE if yon > 0 else SANCAK)
            ekle.append(raf(u0 - .5, u1 + .5, yon*(w - der), yon*min(w + .9, 16.0), z0))
            m = (u0 + u1)/2
            ekle.append(box(m - .7, m + .7, yon*(w - der - .1), yon*(w - .8), z0, z0 + 1.6))
    # pruva iskele: oyugun tabani disa tasan sahanlik
    ekle.append(raf(23.0, 33.0, 6.5, yari(28, 17, ISKELE), 14.4))
    ekle += [box(26.5, 28.5, 10.0, 12.2, 14.9, 16.6), cubuk((27.5, 11.2, 16.4), (24.8, 12.0, 16.6), .5)]
    ekle += botlar + dikme
    ic_koyu = union([nis(u0, u1, z0, z1, yon, der, .4) ^ ham.translate([0, -yon*.15, 0])
                     for u0, u1, z0, z1, yon, der in OYUK])

    # capa yuvalari
    for yon, k in ((1, ISKELE), (-1, SANCAK)):
        q = CrossSection.square([4.2, 4.0]).translate([X(32.2), 4.0])
        g = g - yuzey(ham, yon, q, -0.6)
        cap = (CrossSection.square([0.9, 3.0]).translate([X(30.5), 4.5]) +
               CrossSection.square([3.0, 0.9]).translate([X(31.6), 4.5]))
        ekle.append(yuzey(ham, yon, cap, -0.65) - yuzey(ham, yon, cap, -0.25))

    # borda numarasi
    for yon in (1, -1):
        ekle.append(yuzey(ham, yon, L400(49, 8.0, 4.6, yon), 0.3))
        ekle.append(yuzey(ham, yon, L400(215.5, 7.4, 3.1, yon), 0.3))

    # buyuk borda kapaklari ve dis borular (oyma)
    derz = []
    for yon, kapilar in ((1, ((66.5, 87, 1.4, 8.6), (139, 159, 1.8, 9.0))),
                         (-1, ((103, 118, 1.4, 9.0), (128, 143, 1.4, 9.0)))):
        for u0, u1, z0, z1 in kapilar:
            q = cember(u0, u1, z0, z1, .45, 1.0)
            g = g - yuzey(ham, yon, q, -0.3)
            derz.append(yuzey(ham, yon, q, -0.65))
    for u in (102, 120.5, 126.5, 145.5):
        q = CrossSection.square([.55, 6.5]).translate([X(u), 2.0])
        g = g - yuzey(ham, -1, q, -0.4)
        derz.append(yuzey(ham, -1, q, -0.75))
    # kahverengi panjurlar ve lumbarlar
    panjur, lumbar = {1: [], -1: []}, {1: [], -1: []}
    for u in (62, 90, 93, 114, 117, 131, 181, 210):
        panjur[1].append((u, 1.0, 14.6, 2.0))
    for u in (60, 76.5, 112, 129, 196):
        panjur[1].append((u, 3.4, 10.8, 2.2) if u in (76.5, 129) else (u, 1.0, 11.0, 2.0))
    for u in (97, 100, 113, 116, 140, 143, 160, 163, 195):
        panjur[-1].append((u, 1.1, 14.0, 2.6))
    for u in (44, 46, 48, 108, 110, 112, 150, 152, 204, 206):
        lumbar[1].append((u, .8, 5.0 if u > 60 else 13.0, .9))
    for u in (66, 68, 94, 134, 137, 166, 182, 185, 198, 200):
        lumbar[-1].append((u, .9, 11.0, .9))
    boya_kah, boya_koyu = [], []
    for tablo, liste, der in ((panjur, boya_kah, .35), (lumbar, boya_koyu, .45)):
        for yon, l in tablo.items():
            for u, w, z, h in l:
                q = CrossSection.square([w, h]).translate([X(u) - w/2, z])
                dil = yuzey(ham, yon, q, -der)
                g = g - dil
                liste.append(yuzey(ham, yon, q.offset(.02, JoinType.Miter), -(der + .35)))

    # kic: havuz kapagi (gomme kanat, dikey ve yatay kaburgalar)
    g = g - H([(u, y, z) for y in (-9.0, 9.0) for u, z in
               ((KIC - 1.0, 0.0), (240, 0.0), (KIC - 1.0, 6.6), (KIC, 7.6), (240, 7.6))])
    derz.append(box(KIC - 1.5, KIC - .95, -9.0, 9.0, 0.0, 7.4))
    for y in np.r_[np.arange(-8.8, 8.9, 1.76)]:
        ekle.append(box(KIC - 1.05, KIC - .65, y - .22, y + .22, 0.0, 6.7))
    for z, kal, yari_en in ((1.9, .45, 8.6), (3.6, .45, 8.6), (5.3, .75, 9.0)):
        ekle.append(H([(u, s*yari_en, zz) for s in (1, -1) for u, zz in
                       ((KIC - 1.05, z - .65), (KIC - .35, z), (KIC - .35, z + kal), (KIC - 1.05, z + kal))]))
    # kapak ustu sahanlik (alti 45 derece) ve ortasindaki acik cita
    sahanlik = H([(u, y, z) for y in (-9.2, 9.2) for u, z in
                  ((KIC - .1, 7.7), (232, 8.3), (232, 10.4), (KIC - .1, 10.4))])
    sahanlik -= H([(u, y, z) for y in (-6.8, 6.8) for u, z in
                   ((232.1, 8.6), (231.65, 9.0), (231.65, 9.3), (232.1, 9.7))])
    ekle.append(sahanlik)
    # sancaktaki halat gozu kutusu
    kutu = H([(u, y, z) for y in (-12.4, -9.5) for u, z in
              ((KIC - .1, 5.4), (232, 6.0), (232, 9.6), (KIC - .1, 9.6))])
    kutu -= cubuk((231.0, -10.9, 7.9), (233, -10.9, 7.9), .8)
    ekle.append(kutu)

    # kic baglama guvertesi ustu: kose evleri ve aradaki derin girinti
    for s in (1, -1):
        e = box(221.5, 227.5, s*6.0, s*14.8, KIC_D - .1, D)
        e = e - box(226.7, 230, s*9.8, s*11.8, KIC_D + 1.7, KIC_D + 3.6)
        if s < 0:
            e -= box(226.7, 230, -8.4, -7.6, KIC_D, KIC_D + 3.2)
        ekle += [e, raf(222.0, 227.5, s*14.6, s*15.8, D - 1.6)]
        ekle.append(raf(227.0, KIC, s*14.4, s*15.9, KIC_D - .7))
        for y in (3.0, 6.0, 9.0, 12.5):
            ekle.append(cyl(KIC - 1.4, s*y, KIC_D - .1, KIC_D + 1.3, .6, seg=16))
    # girintinin tavani iki kosede 45 derece: kopru 10 mm altinda
    pah = union([H([(u, s*y, z) for u in (217.0, 222.6) for y, z in ((6.0, D - 2.5), (6.0, D - 1.2), (4.7, D - 1.2))])
                 for s in (1, -1)])
    g = g - (box(217.0, 222.6, -6.0, 6.0, KIC_D, D - 1.2) - pah)
    derz.append(box(216.4, 217.05, -6.0, 6.0, KIC_D, D - 1.2))
    for z in np.arange(KIC_D + .5, D - 1.8, .9):
        ekle.append(H([(u, y, zz) for y in (-6.1, 6.1) for u, zz in ((216.9, z - .1), (217.4, z + .4), (216.9, z + .5))]))

    # pruva on guvertesi: CIWS kulesi ve merdiven
    kule = kesik(22.5, 33.5, -14.6, -8.0, 14.9, 24.5, 31.5, -13.6, -9.0, 25.0)
    kule += box(24.0, 32.0, -13.9, -8.8, 24.7, 25.6)
    kule -= H([(u, y, z) for u in (25.5, 30.5) for y, z in ((-12.9, 16.2), (-16, 16.2), (-16, 19.7), (-12.9, 18.0))])
    # kulenin altindaki 45 derece cikma
    kule += H([(u, y, 15.0) for u in (22.5, 33.5) for y in (-14.6, -5.0)] +
              [(22.5, -3.6, 5.8), (33.5, -10.8, 11.8), (33.5, -5.0, 11.8)])
    ekle += [kule, box(27.0, 29.0, -13.8, -12.6, 15.9, 17.4)]
    ekle += [box(26.2, 29.8, -12.9, -9.7, 25.5, 26.8), cyl(28, -11.3, 26.6, 28.6, 1.0),
             cyl(28, -11.3, 28.5, 30.4, .85), Manifold.sphere(.85, 24).translate([X(28), -11.3, 30.3]),
             cubuk((27.6, -11.3, 27.4), (24.6, -11.3, 27.9), .5)]
    ekle += [box(14, 18, -5.0, -2.0, 14.9, 16.4), box(19, 21.5, -8.6, -7.0, 14.9, 16.0),
             H([(u, y, z) for y in (-6.6, -5.2) for u, z in ((13, 14.9), (19, 14.9), (13, D - .2))])]

    # bodoslama sahanligi ve uzerindeki irgat
    ekle.append(H([(u, y, z) for y in (-3.8, 3.8) for u, z in ((1.5, 16.6), (1.5, 17.2), (7.5, 17.2))] +
                  [(u, y, 12.0) for u in (6.5, 8.5) for y in (-1.0, 1.0)]))
    ekle.append(box(3.0, 5.0, -1.2, 1.2, 17.1, 18.2))

    # vinc (sancak, ada onu)
    ped = [cyl(68, -13.0, D - .1, 24.2, 2.0), cyl(68, -13.0, 24.1, 26.0, 1.6),
           box(66.6, 69.6, -14.4, -11.6, 25.4, 27.4)]
    bom = H([(u, y, z) for u in (68, 90) for y in (-13.7, -12.3) for z in (26.2, 27.6)])
    ayak = [box(87.6, 89.0, -13.7, -12.3, D - .1, 26.4)]
    for u in np.arange(73, 86, 3.0):
        ayak += [box(u, u + .6, -13.4, -12.6, D - .1, D + 2.0)]
    ayak.append(box(73, 86, -13.4, -12.6, D + 1.4, D + 2.0))
    ayak.append(box(82, 82.6, -13.7, -12.3, D - .1, 26.3))          # bom dayanagi
    kol = H([(u, y, z) for y in (-13.7, -12.3) for u, z in ((69, 21.6), (69, 22.8), (76.5, 26.4), (75.0, 26.4))])
    ekle += ped + [bom, kol, box(86.5, 90.0, -14.0, -12.0, 27.5, 28.3)] + ayak

    # guverte uclarinda kucuk donanim
    for u, y in ((58, -14.4), (219, -14.4), (219, 14.2), (170, 14.6)):
        ekle.append(box(u - .8, u + .8, y - .7, y + .7, D - .1, D + 1.1))
    g = g + union(ekle)

    # guverte kenari ag cerceveleri
    g -= union([box(u, u + .5, s*15.55, s*17, D - .15, D + 1) for u in np.arange(38, 220, 2.6) for s in (1, -1)
                if s > 0 or u < 90 or u > 179])

    # guverte isaretleri
    beyaz, sari, turuncu, koyu = isaretler()
    d_b, d_s, d_t = (ust_dilim(k, ham) for k in (beyaz, sari, turuncu))
    g = g - union([d_b, d_s, d_t])
    d_k = ust_dilim(koyu, ham) - d_t

    def alt(k):
        pr = k.extrude(20).translate([0, 0, D - 2])
        return (ham.translate([0, 0, -OY + .01]) - ham.translate([0, 0, -OY - .35])) ^ pr

    boya = [("gri", None),
            ("kubbe", union(botlar)), ("gri", union(dikme)), ("koyu", ic_koyu),
            ("beyaz", alt(beyaz)), ("sari", alt(sari)), ("turuncu", alt(turuncu)),
            ("asansor", d_k),
            ("guverte", (ham - ham.translate([0, 0, -OY - .02])) ^ box(-3, 222, -15.3, 15.3, D - .5, 30)),
            ("beyaz", union([(g ^ yan(L400(u, z, b, yon), yon)) - ham for yon in (1, -1)
                             for u, z, b in ((49, 8.0, 4.6), (215.5, 7.4, 3.1))])),
            ("kahve", union(boya_kah)), ("koyu", union(boya_koyu)), ("derz", union(derz)),
            ("koyu", box(-5, 240, -20, 20, -1, 0.7))]
    return g, boya


def ada_yap():
    g = kesik(93.0, 176.0, -15.4, -6.0, D, 95.0, 173.0, -15.3, -6.3, ADA_Z)
    ham = g
    ekle, cam, kes = [], [], []
    # cati parapeti
    cati = plan([(95, -15.3), (173, -15.3), (173, -6.3), (95, -6.3)], ADA_Z - .1, ADA_Z + .6)
    ekle.append(cati - plan([(95.6, -14.7), (172.4, -14.7), (172.4, -6.9), (95.6, -6.9)], ADA_Z - 1, 40))
    # kopruustu: cati ustunde, one tasar; on kismi iskeleye de cikar
    kop = H([(u, y, 28.0) for u in (96, 106) for y in (-14.8, -6.0)] +
            [(u, y, z) for u in (94.0, 107) for y in (-15.3, -6.0) for z in (30.0, 32.6)])
    kop += H([(u, y, z) for u in (94.0, 101.8) for y, z in ((-6.6, 27.4), (-6.6, 32.6), (-4.0, 30.0), (-4.0, 32.6))])
    kop += box(94.6, 106.4, -14.9, -6.0, 32.5, 33.4) + box(94.6, 101.4, -6.6, -4.6, 32.5, 33.4)
    ekle.append(kop)
    for u in np.arange(94.6, 101, 1.25):
        cam += [box(u, u + .85, -4.35, -3.6, 30.5, 31.9)]
    for y in np.arange(-14.8, -4.6, 1.25):
        cam += [box(93.6, 94.35, y, y + .85, 30.5, 31.9)]
    # ucus kontrol kabini: iskeleye belirgin tasan iki sira camli kutu
    fk = H([(u, y, z) for u in (102.8, 112.4) for y, z in
            ((-6.6, 24.9), (-6.6, 32.9), (-2.6, 28.9), (-2.6, 32.9))])
    fk += box(102.6, 112.6, -6.6, -2.4, 32.8, 33.5)
    ekle.append(fk)
    for z0, z1 in ((29.2, 30.3), (30.9, 32.3)):
        for u in np.arange(103.3, 111.5, 1.2):
            cam.append(box(u, u + .85, -2.95, -2.0, z0, z1))
        for y in (-5.6, -4.3):
            cam += [box(102.4, 103.15, y, y + .9, z0, z1), box(112.05, 112.8, y, y + .9, z0, z1)]
    # baca evleri ve egzoz borulari: onde iki, kicta iki kalin boru
    bacalar, borular, kapak, delik = [], [], [], []
    for u0, u1 in ((111.0, 118.0), (146.0, 155.0)):
        bacalar.append(kesik(u0, u1, -14.0, -7.8, ADA_Z - .1, u0 + .8, u1 - .3, -13.4, -8.4, 34.2))
    for u, rr, ust in ((113.0, 1.05, 37.0), (115.9, 1.05, 37.0), (148.4, 1.5, 37.8), (152.0, 1.5, 37.8)):
        yat = lambda z: (u + (z - 33.9)*.3, -10.9, z)
        boru = cubuk(yat(33.9), yat(ust), rr, 32)
        oyuk = cubuk(yat(ust - .7), yat(ust + 1), rr - .5, 24)
        borular.append(boru - oyuk)
        kapak.append(boru ^ box(100, 180, -20, 0, ust - 1.6, 45))
        delik.append(cubuk(yat(ust - .95), yat(ust - .5), rr - .5, 24))
    ekle += bacalar + borular
    # kubbeler
    for u in (122.5, 141.5):
        ekle += [cyl(u, -9.0, ADA_Z - .1, 31.6, .8), cyl(u, -9.0, 31.3, 32.3, .8, 1.55),
                 Manifold.sphere(1.6, 32).translate([X(u), -9.0, 32.8])]
    # orta direk
    od = [kesik(128.0, 135.0, -12.6, -8.2, ADA_Z - .1, 130.0, 133.0, -11.4, -9.4, 34.0),
          cyl(131.5, -10.4, 33.8, 38.0, 1.0, .8), cyl(131.5, -10.4, 37.8, 43.5, .55),
          H([(u, y, z) for y in (-11.3, -9.5) for u, z in ((131.0, 35.8), (132, 37.6), (129.6, 37.6), (129.6, 38.4), (132, 38.4))]),
          Manifold.sphere(.9, 24).translate([X(130.3), -10.4, 39.0]),
          cubuk((131.5, -10.4, 37.6), (131.5, -13.4, 40.6), .5), cubuk((131.5, -10.4, 37.6), (131.5, -7.4, 40.6), .5),
          cubuk((131.5, -10.4, 37.4), (134.6, -10.4, 40.6), .5),
          cubuk((134.6, -10.4, 40.4), (134.6, -10.4, 42.4), .5),
          cubuk((136.8, -12.0, ADA_Z - .1), (132.4, -10.6, 39.0), .5)]
    ekle += od
    # ince antenler
    for u, y, h in ((119.5, -7.6, 8.0), (125.5, -14.0, 9.0), (144.0, -14.0, 7.5), (172.0, -7.4, 5.5)):
        ekle += [cyl(u, y, ADA_Z - .1, ADA_Z + 1.0, .8), cyl(u, y, ADA_Z + .8, ADA_Z + h, .5, seg=16)]
    # cati ustu dolaplar
    for u0, u1, y0, y1, h in ((119.5, 121, -13.5, -11.5, 1.4), (137, 140, -14.2, -11.8, 1.6), (143.5, 145.5, -9.0, -7.0, 1.2),
                              (155.3, 157.3, -13.8, -12.0, 1.5), (170, 172.6, -13.5, -10.5, 1.8)):
        ekle.append(box(u0, u1, y0, y1, ADA_Z - .1, ADA_Z + h))
    # on yuz sahanliklari ve cerceve
    for z in (23.6, 27.0):
        ekle.append(H([(u, y, zz) for y in (-13.0, -7.0) for u, zz in ((94.6, z - 2.6), (92.0, z), (92.0, z + .6), (94.8, z + .6))]))
    ekle.append(cyl(95.5, -5.6, 27.2, 28.2, .5, 1.2))
    ekle.append(Manifold.sphere(1.3, 32).translate([X(95.5), -5.6, 29.0]))
    ekle.append(H([(u, y, z) for u in (95.0, 96.4) for y, z in ((-6.4, 25.4), (-5.6, 27.3), (-6.4, 27.3), (-5.0, 27.3))]))
    g = g + union(ekle)

    # iskele yuzu: 3-4-5 seritleri, rakamlar, kapilar, pencereler
    def yuz_y(z):
        return -6.0 - .3*(z - D)/(ADA_Z - D)

    beyaz = []
    for u, ch, boy, zr in ((107, "3", 4.6, 1.6), (135, "4", 8.6, 5.4), (165, "5", 8.6, 5.4)):
        c, w = yazi(ch, 2.4)
        sek = CrossSection.square([.8, boy]).translate([X(u) - .4, D + .6])
        sek += c.offset(.04, JoinType.Round, 2.0, 8).mirror([1, 0]).translate([X(u) - 1.2, D + zr])
        kat = sek.extrude(8).rotate([90, 0, 0])                 # y: -8..0
        rel = (ham.translate([0, .3, 0]) - ham) ^ kat
        g = g + rel
        beyaz.append(rel)
    for u in (100.5, 103, 112, 118, 123, 127, 141, 148, 156, 170):
        kes.append(box(u, u + 1.1, yuz_y(D) - .35, -4, D + .5, D + 3.0))
    for u in (114, 116, 121, 143, 145, 152, 154, 167):
        kes.append(box(u, u + .8, yuz_y(26) - .35, -4, 25.4, 26.4))
    g -= union(kes)
    g -= union(cam)
    # sancak yuzu (bordanin devami): panjurlar ve lumbarlar
    kah, koyu = [], []
    for u, z, w, h in ([(u, z, 1.3, .9) for u in (160, 164) for z in (25.4, 27.4)] +
                       [(u, 22.0, .9, 2.4) for u in (105, 108, 128, 131, 157, 160)]):
        b = box(u, u + w, -18, -15.0, z, z + h)
        kah.append(box(u, u + w, -18, -14.6, z, z + h)); g -= b
    for u in (100, 116, 122, 140, 147, 153, 169):
        b = box(u, u + .9, -18, -15.05, 22.6, 23.6)
        koyu.append(box(u, u + .9, -18, -14.65, 22.6, 23.6)); g -= b
    g -= union([box(u, u + .5, -18, -15.0, 28.4, 29.4) for u in np.arange(97.5, 111, 1.0)])
    c, w = yazi("ROTOR D\u00d6NERKEN D\u0130KKAT", 1.0, .1)
    uyari = c.mirror([1, 0]).translate([X(140.2), 27.0]).extrude(8).rotate([90, 0, 0])
    uyari = (g - g.translate([0, -.15, 0])) ^ uyari
    g = g - union(yuva_z(p, u, y, D, 3.7) for p, u, y in ADA_PIM)
    p, u, y, z = RADAR_PIM
    g = g + pim_z(p, u, y, z, 3.0)
    p, u, y, z = DIREK_PIM
    g = g + pim_z(p, u, y, z, 3.0)
    boya = [("gri", None),
            ("cam", None),
            ("beyaz", union(beyaz) + uyari), ("kahve", union(kah)), ("koyu", union(koyu)),
            ("koyu", union(delik)), ("bronz", union(kapak)),
            ("kubbe", Manifold.sphere(1.35, 32).translate([X(95.5), -5.6, 29.0]))]
    # cam rengi oyugun tabanina
    boya[1] = ("cam", union([box(94.3, 101.6, -4.75, -4.3, 30.45, 31.95), box(94.3, 94.75, -14.9, -4.3, 30.45, 31.95)] +
                            [b for z0, z1 in ((29.15, 30.35), (30.85, 32.35)) for b in
                             (box(103.1, 111.9, -3.4, -2.9, z0, z1), box(103.1, 103.55, -5.7, -3.3, z0, z1),
                              box(111.65, 112.1, -5.7, -3.3, z0, z1))]))
    return g, boya


def radar_yap():
    p, u, y, z = RADAR_PIM
    g = kesik(u - 3.3, u + 3.3, y - 3.2, y + 3.2, z, u - 2.0, u + 2.0, y - 1.9, y + 1.9, 38.6)
    g += cyl(u, y, 38.5, 39.4, 1.9, 2.7) + cyl(u, y, 39.3, 40.6, 2.7)
    g += cyl(u, y, 40.5, 41.9, 1.7)
    # arama radari: silindir ustunde duz tepeli kutu, alti pahli
    g += H([(uu, yy, zz) for uu in (u - 1.7, u + 1.7) for yy, zz in
            ((y - 1.7, 41.6), (y + 1.7, 41.6), (y - 3.0, 42.9), (y + 3.0, 42.9), (y - 3.0, 43.9), (y + 3.0, 43.9),
             (y - 2.5, 44.4), (y + 2.5, 44.4))])
    # sahanlik ve sensor kutulari
    g += H([(uu, yy, zz) for yy in (y - 2.0, y + 2.0) for uu, zz in ((u - 2.6, 35.2), (u - 4.2, 36.8), (u - 4.2, 37.4), (u - 2.0, 37.4))])
    g += box(u - 4.0, u - 2.4, y - .8, y + .8, 37.3, 38.8)
    for s in (1, -1):
        g += cubuk((u, y + s*2.2, 36.0), (u, y + s*3.8, 37.6), .55) + cyl(u, y + s*3.8, 37.4, 38.8, .7)
    g -= yuva_z(p, u, y, z, 3.3)
    return g, [("gri", None), ("kubbe", box(u - 4, u + 4, y - 4, y + 4, 41.9, 46))]


def direk_yap():
    p, u, y, z = DIREK_PIM
    g = kesik(u - 6.0, u + 5.0, y - 3.8, y + 3.8, z, u - 3.0, u + 3.0, y - 2.4, y + 2.4, 36.8)
    g += kesik(u - 2.6, u + 2.6, y - 2.0, y + 2.0, 36.7, u - 1.4, u + 1.4, y - 1.2, y + 1.2, 42.0)
    g += cyl(u, y, 41.8, 46.0, 1.1, .8) + cyl(u, y, 45.8, 50.6, .55)

    def tabla(du, yari_y, zz, k=1.0):
        """kare platform; alti 45 derece"""
        t = H([(u + s*du, y + q*yari_y, zz + h) for s in (1, -1) for q in (1, -1) for h in (0, .6)] +
              [(u + s*.7, y + q*.7, zz - max(du, yari_y) + .7) for s in (1, -1) for q in (1, -1)])
        return t

    g += tabla(2.6, 3.0, 40.0) + tabla(2.0, 2.2, 43.6) + tabla(1.3, 1.3, 47.0)
    # serenler
    for zz, L in ((39.0, 4.3), (44.2, 3.2)):
        for s in (1, -1):
            g += cubuk((u, y, zz - L*.75), (u, y + s*L, zz + L*.25), .55)
            g += cubuk((u, y + s*L, zz + L*.25 - .2), (u, y + s*L, zz + L*.25 + 1.2), .5)
        g += cubuk((u, y, zz - 2.2), (u + 3.4, y, zz + 1.2), .55)
    for du, dy, zz in ((-2.0, 2.2, 40.5), (2.0, -2.2, 40.5), (-1.6, -1.6, 44.1)):
        g += cyl(u + du, y + dy, zz, zz + 1.2, .7)
    g += cyl(u, y, 49.9, 50.65, .55, 1.3) + cyl(u, y, 50.65, 51.15, 1.3) + cyl(u, y, 51.1, 51.95, .5, seg=16)
    g += Manifold.sphere(1.1, 24).translate([X(u - 3.4), y, 37.6]) + cyl(u - 3.4, y, 35.5, 37.2, .5, .9)
    g -= yuva_z(p, u, y, z, 3.3)
    return g, [("gri", None)]


def kama_yap():
    """iki kama, baski konumunda yan yana; montajda ek yerinde"""
    m, yuva = [], []
    for yk, w, h in KAMA:
        k = kama_kesit(yk, w, h)
        kk = x_prizma(k, BOL - KAMA_BOY/2, BOL + KAMA_BOY/2)
        uc = lambda o, a, b: x_prizma(kama_kesit(yk, w, h, o), a, b)
        u0, u1 = BOL - KAMA_BOY/2, BOL + KAMA_BOY/2
        kk = (x_prizma(k, u0 + .4, u1 - .4) + Manifold.batch_hull([uc(-.3, u0, u0 + .01), uc(0, u0 + .4, u0 + .41)])
              + Manifold.batch_hull([uc(-.3, u1 - .01, u1), uc(0, u1 - .41, u1 - .4)]))
        m.append(kk)
        s = x_prizma(kama_kesit(yk, w, h, BOSLUK), u0 - .4, u1 + .4)
        ag = Manifold.batch_hull([uc(BOSLUK + PAH, BOL - .01, BOL + .01), uc(BOSLUK, BOL + PAH, BOL + PAH + .01)])
        ag += Manifold.batch_hull([uc(BOSLUK + PAH, BOL - .01, BOL + .01), uc(BOSLUK, BOL - PAH - .01, BOL - PAH)])
        yuva.append(s + ag)
    return union(m), union(yuva)


def stand_yap(govde):
    """su hatti izi 1.6 mm gomulu; iki pim govdeye girer"""
    L0, L1, W, h = 28.0, 200.0, 46.0, 7.0

    def plaka(d, z):
        return plan([(L0 + d, -W/2 + d), (L1 - d, -W/2 + d), (L1 - d, W/2 - d), (L0 + d, W/2 - d)], z, z + .01)

    s = Manifold.batch_hull([plaka(.4, -h), plaka(0, -h + .4), plaka(0, 1.6 - .4), plaka(.4, 1.6 - .01)])
    iz = govde.slice(0.05)
    for z in (0.4, 0.8, 1.2, 1.55):
        iz += govde.slice(z)
    iz = iz.offset(0.25, JoinType.Round, 2.0, 16)
    s -= iz.extrude(10).translate([0, 0, 0])
    for p, u, y in STAND_PIM:
        s += pim_z(p, u, y, 0.0, 4.0)
    ad, w = yazi("TCG ANADOLU", 4.6, 0.6)
    imza, ow = ots()
    on = lambda c, x0, z0: c.extrude(0.6).transform([[1, 0, 0, x0], [0, 0, -1, -W/2 + 0.2], [0, 1, 0, z0]])
    s += on(ad, X((L0 + L1)/2) - w/2, -h + 1.9)
    s += on(imza, X(L0) - ow - 2.5, -h + 1.0)
    boya = [("stand", None), ("yazi", box(L0, L1, -W, -W/2 - .001, -h, 2))]
    return s, boya


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    stl = os.path.join(out, "renksiz_STL"); lay = os.path.join(out, "_katman")
    for d in (stl, lay):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    govde, govde_boya = govde_yap()
    kama, kama_yuva = kama_yap()
    stand, stand_boya = stand_yap(govde)
    govde -= kama_yuva
    govde -= union(yuva_z(p, u, y, 0.0, 4.3) for p, u, y in STAND_PIM)
    for p, u, y in ADA_PIM:
        govde += pim_z(p, u, y, D, 3.4)
    bas = govde ^ box(-10, BOL, -30, 30, -1, 60)
    kic = govde ^ box(BOL, 250, -30, 30, -1, 60)
    parts = {"1_govde_bas": (bas, govde_boya), "2_govde_kic": (kic, govde_boya), "3_ada": ada_yap(),
             "4_radar_kulesi": radar_yap(), "5_ana_direk": direk_yap(),
             "6_ek_kamalari": (kama, [("koyu", None)])}
    parts["7_stand"] = (stand, stand_boya)
    yerlesim = {"names": [k for k in parts if k != "7_stand"], "stand": "7_stand",
                "explode": {"1_govde_bas": [28, 0, 0], "2_govde_kic": [-28, 0, 0], "3_ada": [0, 0, 26],
                            "4_radar_kulesi": [10, 0, 46], "5_ana_direk": [-10, 0, 46], "6_ek_kamalari": [0, -60, 0]}}
    for ad, (m, boya) in parts.items():
        m = ayikla(m)
        if ad == "6_ek_kamalari":
            # tablada duz taban, yan yana
            q = m.translate([0, 0, -KAMA_Z])
            b = q.bounding_box(); q = q.translate([-(b[0] + b[3])/2, -(b[1] + b[4])/2, 0])
        else:
            b = m.bounding_box()
            q = m.translate([-(b[0] + b[3])/2, -(b[1] + b[4])/2, -b[2]])
        q = ayikla(q.simplify(0.004))
        stl_yaz(q, os.path.join(stl, ad + ".stl"))
        kalan = m
        for i, (renk, maske) in enumerate(boya[1:]):
            dil = kalan ^ maske
            if not dil.is_empty():
                stl_yaz(dil, os.path.join(lay, f"{ad}__{renk}{i}.stl"))
                kalan = kalan - maske
        stl_yaz(kalan, os.path.join(lay, f"{ad}__{boya[0][0]}.stl"))
        # montaj kesitleri: y=-9.5 (ada pimleri, kama) ve y=0 (stand pimleri)
        for on_ek, yk in (("kesit", -9.5), ("kesitstand", 0.0)):
            k = m ^ box(-20, 260, -30, yk, -20, 70)
            if not k.is_empty():
                stl_yaz(k, os.path.join(lay, f"{on_ek}__{ad}.stl"))
        b = q.bounding_box()
        print(f"{ad:18s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:5.1f} x {b[5]-b[2]:5.1f} mm  cisim={len(q.decompose())} V={q.volume()/1000:.2f} cm3")
    json.dump(yerlesim, open(os.path.join(lay, "yerlesim.json"), "w"))
    tum = union(ayikla(parts[k][0]) for k in yerlesim["names"])
    b = tum.bounding_box()
    print("monte: boy %.1f en %.1f yukseklik %.1f" % (b[3] - b[0], b[4] - b[1], b[5] - b[2]))
    # gecme denetimi: monte konumda parca cifti kesisimi
    adlar = list(parts)
    for i, a in enumerate(adlar):
        for c in adlar[i + 1:]:
            v = (parts[a][0] ^ parts[c][0]).volume()
            if v > 1e-6 and not (a.startswith(("1_", "2_")) and c == "7_stand" and v < 1e-3):
                print("KESISIM", a, c, round(v, 4))


if __name__ == "__main__":
    main()
