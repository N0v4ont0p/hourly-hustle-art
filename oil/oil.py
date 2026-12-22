import ctypes, math, random
import numpy as np, cv2
import os
L = ctypes.CDLL(os.environ.get("OIL", "/home/claude/oil/liboil.so"))
F = ctypes.c_float; PF = ctypes.POINTER(F)
class Cv(ctypes.Structure):
    _fields_ = [("W", ctypes.c_int), ("H", ctypes.c_int), ("C", PF), ("A", PF), ("Ht", PF), ("E", PF), ("G", PF)]
p = lambda a: a.ctypes.data_as(PF)
fa = lambda a: np.ascontiguousarray(a, np.float32)
S = 3

def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

class Canvas:
    """All coordinates in pt; the pixels are S times as fine."""
    def __init__(s, W, H):
        s.w, s.h = W, H; s.W, s.H = round(W * S), round(H * S)
        s.C = np.zeros((s.H, s.W, 3), np.float32); s.E = np.zeros_like(s.C)
        s.A = np.zeros((s.H, s.W), np.float32); s.Ht = np.zeros_like(s.A); s.G = np.zeros_like(s.A)
        s.cv = Cv(s.W, s.H, p(s.C), p(s.A), p(s.Ht), p(s.E), p(s.G))

    def stroke(s, pts, width, pigs, seed, taper=None, load=None, tail=None, relief=1.0, gloss=0.55, em=0.0, rough=0.10,
               streak=2.6, alpha=1.0, shadow=0.55, cap=None, wet=0.12, groove=1.0, dry=0.0, contrast=2.1, slen=95):
        q = catmull(pts, max(1.0, 1.3 / S)); x, y = fa(q[:, 0] * S), fa(q[:, 1] * S)
        d = np.hypot(np.diff(x), np.diff(y)); ps = fa(np.concatenate([[0], np.cumsum(d)])); n = len(x); Ln = float(ps[-1])
        u = ps / max(Ln, 1e-6); hw = np.full(n, width * S / 2, np.float32)
        if taper is not None: hw *= np.interp(u, np.linspace(0, 1, len(taper)), taper).astype(np.float32)
        load = Ln * 1.6 if load is None else load * S; tail = width * S * 0.7 if tail is None else tail * S
        cap = width * S * 0.16 if cap is None else cap * S
        P = fa([load, tail, relief * (3.0 + 0.030 * width * S), gloss, em, rough, streak * S, alpha, cap, wet, groove, dry, contrast, slen * S])
        pg = fa(np.array([hexc(c) if isinstance(c, str) else c for c in pigs]).ravel())
        hw = fa(hw)
        if shadow and s.A.max() > 0:   # the wet paint underneath falls into this stroke's shadow
            t = Canvas(s.w, s.h)
            L.stroke(ctypes.byref(t.cv), p(x), p(y), p(ps), p(hw), n, p(pg), len(pigs), p(P), ctypes.c_uint32(seed & 0xffffffff))
            k = max(1.5, min(7, width * S * 0.035))
            m = np.float32([[1, 0, k * 0.8], [0, 1, k]])
            sh = cv2.warpAffine(cv2.GaussianBlur(t.A, (0, 0), k), m, (s.W, s.H))
            s.C *= (1 - shadow * sh)[..., None]
        L.stroke(ctypes.byref(s.cv), p(x), p(y), p(ps), p(hw), n, p(pg), len(pigs), p(P), ctypes.c_uint32(seed & 0xffffffff))

    def drop(s, x, y, r, col, seed, ex=1.0, ang=0.0, dome=1.0, gloss=0.8, em=0.0, alpha=1.0):
        c = fa(hexc(col) if isinstance(col, str) else col)
        L.drop(ctypes.byref(s.cv), F(x * S), F(y * S), F(r * S), F(ex), F(ang), p(c), F(dome * r * S * 0.9), F(gloss), F(em), F(alpha), ctypes.c_uint32(seed & 0xffffffff))

    def lit(s, strength=0.55, spec=1.0, ambient=0.0):
        """Light from the top left over the height map: relief, wet highlights, dark in the grooves. RGB, not premultiplied."""
        h = cv2.GaussianBlur(s.Ht, (0, 0), 0.7)
        gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * strength; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * strength
        nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * nz, -gy * nz
        lx, ly, lz = np.array([-0.52, -0.62, 0.59]) / np.linalg.norm([-0.52, -0.62, 0.59])
        dif = (nx * lx + ny * ly + nz * lz) / lz
        dif = np.clip(dif, 0, 2.1); dif = np.where(dif > 1, 1 + (dif - 1) * 0.62, 0.20 + 0.80 * dif)
        ao = np.clip(1 + (h - cv2.GaussianBlur(h, (0, 0), 7)) * 0.045, 0.55, 1.18)
        hx, hy, hz = np.array([lx, ly, lz + 1]) / np.linalg.norm([lx, ly, lz + 1])
        nh = np.clip(nx * hx + ny * hy + nz * hz, 0, 1)
        sp = (nh ** 70) * 0.75 + (nh ** 16) * 0.16
        flat = (hz ** 70) * 0.75 + (hz ** 16) * 0.16
        sp = np.clip(sp - flat, 0, 1) * s.G * spec
        rgb = s.C * (dif * ao)[..., None]
        rgb = rgb + (1 - np.clip(rgb, 0, 1)) * sp[..., None] * np.array([1, 0.97, 0.92], np.float32)
        k = np.clip(s.E.max(2), 0, 1)[..., None] * 0.42
        return np.clip(rgb * (1 - k) + (s.C * (0.72 + 0.28 * dif[..., None])) * k + s.E * 0.20, 0, 1)

def catmull(pts, step):
    P = [np.array(q, float) for q in pts]
    if len(P) == 2: P = [P[0], P[0] * 2 / 3 + P[1] / 3, P[0] / 3 + P[1] * 2 / 3, P[1]]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i-1], P[i], P[i+1], P[i+2]; n = max(2, int(np.linalg.norm(c - b) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return np.concatenate(out + [P[-2][None]])

def over(dst, src):
    """premultiplied RGBA float"""
    return src + dst * (1 - src[..., 3:4])
def pm(rgb, a): return np.dstack([rgb * a[..., None], a])
def blur(a, s):
    if s * 1.0 > 12:  # wide blurs at quarter size
        h, w = a.shape[:2]; q = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
