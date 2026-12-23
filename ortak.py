"""Ortak yardimcilar: temel cisimler, yazi ve STL.
Butun geometri mm cinsindendir. +X burun, +Y sol, +Z yukari."""
import struct
import numpy as np
from manifold3d import Manifold, CrossSection

BOSLUK = 0.13   # gecme boslugu, her yanda
PAH = 0.3       # soket agzi pahi


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    return Manifold.cube((hi - lo).tolist()).translate(lo.tolist())


def hull_pts(p):
    return Manifold.hull_points(np.asarray(p, float))


def mat(R, t=(0, 0, 0)):
    return np.hstack([np.asarray(R, float), np.asarray(t, float).reshape(3, 1)])


def rot(axis, deg):
    a = np.radians(deg)
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s],
                     [y*x*C + z*s, c + y*y*C, y*z*C - x*s],
                     [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])


def xf(m, M):
    return m.transform(np.asarray(M, float).tolist())


def cyl(p0, p1, r0, r1=None, seg=32):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    r1 = r0 if r1 is None else r1
    d = p1 - p0; L = np.linalg.norm(d); d /= L
    m = Manifold.cylinder(L, r0, r1, seg)
    ax = np.cross([0, 0, 1], d)
    if np.linalg.norm(ax) < 1e-9:
        if d[2] < 0:
            m = m.rotate([180, 0, 0])
    else:
        m = xf(m, mat(rot(ax, np.degrees(np.arccos(np.clip(d[2], -1, 1))))))
    return m.translate(p0.tolist())


def cs(pts):
    pts = [list(map(float, p)) for p in pts]
    c = CrossSection([pts])
    return c if c.area() > 0 else CrossSection([pts[::-1]])


def union(ms):
    out = Manifold()
    for m in ms:
        out = out + m
    return out


# ------------------------------------------------------------ yazi: Arial Bold konturlari
FONT = r"C:\Windows\Fonts\arialbd.ttf"


class _TTF:
    def __init__(self, yol):
        d = self.d = open(yol, "rb").read()
        n = struct.unpack_from(">H", d, 4)[0]
        self.t = {d[12+16*i:16+16*i].decode(): struct.unpack_from(">I", d, 20+16*i)[0] for i in range(n)}
        self.uzun = struct.unpack_from(">h", d, self.t["head"] + 50)[0]
        self.nh = struct.unpack_from(">H", d, self.t["hhea"] + 34)[0]
        c = self.t["cmap"]
        for i in range(struct.unpack_from(">H", d, c + 2)[0]):
            off = c + struct.unpack_from(">I", d, c + 8 + 8*i)[0]
            if struct.unpack_from(">H", d, off)[0] == 4:
                self.cmap = off
                break

    def u16(self, o):
        return struct.unpack_from(">H", self.d, o)[0]

    def i16(self, o):
        return struct.unpack_from(">h", self.d, o)[0]

    def glif_no(self, ch):
        o, k = self.cmap, ord(ch)
        n = self.u16(o + 6)//2
        for i in range(n):
            son, bas = self.u16(o + 14 + 2*i), self.u16(o + 16 + 2*n + 2*i)
            if bas <= k <= son:
                delta, ro_at = self.u16(o + 16 + 4*n + 2*i), o + 16 + 6*n + 2*i
                ro = self.u16(ro_at)
                if ro == 0:
                    return (k + delta) & 0xFFFF
                g = self.u16(ro_at + ro + 2*(k - bas))
                return (g + delta) & 0xFFFF if g else 0
        raise KeyError(ch)

    def genislik(self, g):
        return self.u16(self.t["hmtx"] + 4*min(g, self.nh - 1))

    def konturlar(self, g):
        lo = self.t["loca"]
        if self.uzun:
            a, b = struct.unpack_from(">II", self.d, lo + 4*g)
        else:
            a, b = 2*self.u16(lo + 2*g), 2*self.u16(lo + 2*g + 2)
        if a == b:
            return []
        o = self.t["glyf"] + a
        nc = self.i16(o)
        p = o + 10
        if nc < 0:                               # bilesik glif (U + noktalar gibi)
            out = []
            while True:
                f, gi = self.u16(p), self.u16(p + 2)
                p += 4
                if f & 1:
                    dx, dy = self.i16(p), self.i16(p + 2); p += 4
                else:
                    dx, dy = struct.unpack_from(">bb", self.d, p); p += 2
                p += 2 if f & 8 else 4 if f & 64 else 8 if f & 128 else 0
                out += [[(x + dx, y + dy) for x, y in k] for k in self.konturlar(gi)]
                if not f & 32:
                    return out
        uclar = [self.u16(p + 2*i) for i in range(nc)]
        p += 2*nc
        p += 2 + self.u16(p)
        n = uclar[-1] + 1
        bay = []
        while len(bay) < n:
            f = self.d[p]; p += 1
            bay.append(f)
            if f & 8:
                bay += [f]*self.d[p]; p += 1

        def eksen(kisa, ayni, p):
            v, out = 0, []
            for f in bay:
                if f & kisa:
                    v += self.d[p] if f & ayni else -self.d[p]; p += 1
                elif not f & ayni:
                    v += self.i16(p); p += 2
                out.append(v)
            return out, p
        xs, p = eksen(2, 16, p)
        ys, p = eksen(4, 32, p)
        out, bas = [], 0
        for son in uclar:
            pts = [(np.array((xs[i], ys[i]), float), bay[i] & 1) for i in range(bas, son + 1)]
            bas = son + 1
            acik = []
            for i, (q, on) in enumerate(pts):    # ardisik kontrol noktalari arasina ara nokta
                oq, oon = pts[i - 1]
                if not on and not oon:
                    acik.append(((q + oq)/2, 1))
                acik.append((q, on))
            ilk = next(i for i, (_, on) in enumerate(acik) if on)
            acik = acik[ilk:] + acik[:ilk + 1]
            yol, i = [acik[0][0]], 1
            while i < len(acik):
                q, on = acik[i]
                if on:
                    yol.append(q); i += 1
                else:
                    a0, b0 = yol[-1], acik[i + 1][0]
                    for t in np.linspace(0, 1, 9)[1:]:
                        yol.append((1 - t)**2*a0 + 2*t*(1 - t)*q + t*t*b0)
                    i += 2
            out.append([tuple(v) for v in yol[:-1]])
        return out


_font = None


def yazi(metin, boy, aralik=0.0):
    """boy: buyuk harf yuksekligi (mm). Sol alt kose taban cizgisinde; (kesit, genislik) dondurur"""
    global _font
    _font = _font or _TTF(FONT)
    k = boy / max(y for c in _font.konturlar(_font.glif_no("H")) for _, y in c)
    x, hepsi = 0.0, []
    for ch in metin:
        g = _font.glif_no(ch)
        hepsi += [[(x + px*k, py*k) for px, py in c] for c in _font.konturlar(g)]
        x += _font.genislik(g)*k + aralik
    # TrueType'ta dis kontur saat yonunde; ters cevirince Positive kurali dogru calisir
    return CrossSection([c[::-1] for c in hepsi]), x - aralik


def ots():
    """standdaki kucuk imza: cubuk harf, 2.0 yuksek, 5.0 genis, 0.4 cizgi"""
    h, w, t, a = 2.0, 1.4, 0.4, 0.4
    m = (h - t)/2
    harf = [[(0, 0, w, t), (0, h - t, w, h), (0, 0, t, h), (w - t, 0, w, h)],
            [(0, h - t, w, h), ((w - t)/2, 0, (w + t)/2, h)],
            [(0, 0, w, t), (0, m, w, m + t), (0, h - t, w, h), (0, m, t, h), (w - t, 0, w, m + t)]]
    out = []
    for i, ds in enumerate(harf):
        out += [CrossSection.square([c - x0, d - y0]).translate([x0 + i*(w + a), y0]) for x0, y0, c, d in ds]
    c = out[0]
    for q in out[1:]:
        c = c + q
    return c, 3*w + 2*a


# ------------------------------------------------------------ disa aktarma
def tris(m):
    g = m.to_mesh()
    V = np.asarray(g.vert_properties)[:, :3].astype(np.float64)
    return V[np.asarray(g.tri_verts)]


def stl_yaz(m, yol):
    T = tris(m).astype(np.float32)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, T
    with open(yol, 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(T)) + rec.tobytes())


def ayikla(m):
    """boolean artigi hacimsiz kirintilari at"""
    p = m.decompose()
    q = [a for a in p if a.volume() > 0.05]
    return m if len(q) == len(p) else union(q)


