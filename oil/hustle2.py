# Hourly Hustle: 1 oil painting per quote and size, with the quote in pure white Anton capitals, 1 size, 1 weight.
import sys, os
from oil import *
from quotes import Q
from PIL import Image, ImageDraw, ImageFont
import imagequant
FONT = "/home/claude/fonts/anton-latin-400-normal.ttf"
FAM = {"small": (162, 162, 13, 13), "medium": (342, 162, 18, 14), "large": (342, 358, 19, 20), "extraLarge": (342, 554, 21, 24)}
INSET, FEATHER = 4, 2.0
# pigments: each is one loaded brush, half mixed
BLUE = ["#060B4A", "#0F1FA6", "#1B34E0", "#0B1470", "#2F63FF", "#1428C4", "#5E93FF"]
RED = ["#4A0410", "#A80C14", "#E3260F", "#8A0812", "#FF4A12", "#C21010", "#FF8A1F"]
MAG = ["#3E0038", "#8E0A5A", "#D31678", "#6A0350", "#FF3E9A", "#A80D66", "#FF86C0"]
VIO = ["#17064A", "#3A129A", "#5B22D6", "#260A70", "#8A4BFF", "#3F14B0", "#B08CFF"]
GOLD = ["#A85E00", "#E89A00", "#FFC400", "#D98200", "#FFE05A", "#FFB000", "#FFF0A8"]
FIRE = ["#7A0A08", "#D21E08", "#FF5A14", "#B01208", "#FF8E1C", "#F03A0C", "#FFC23C"]
TEAL = ["#02252E", "#04606A", "#0A98A0", "#033F4A", "#24D0C8", "#067680", "#8AF2E4"]
BLACK = ["#020204", "#0A0A10", "#15151E", "#050508", "#23232F", "#0D0D14", "#3A3A4A"]
BONE = ["#8E8478", "#CFC4B2", "#F2EADB", "#B3A794", "#FFFDF6", "#DCD2C0", "#FFFFFF"]
CRIM = ["#200006", "#5E0410", "#98081A", "#3C020A", "#C81226", "#780612", "#EE3A44"]
# (under, main, second, accent, drops)
PAL = [(BLUE, RED, MAG, GOLD), (VIO, FIRE, MAG, GOLD), (VIO, MAG, BLUE, FIRE), (TEAL, BLUE, VIO, GOLD), (BLUE, FIRE, RED, GOLD),
       (BLUE, VIO, TEAL, MAG), (VIO, BLUE, RED, FIRE), (MAG, RED, VIO, GOLD)]

def compose(c, W, H, i, name, mask):
    r = random.Random(1000 + i * 77); m = math.sqrt(W * H) / 350 if name != "small" else 0.52
    U, A, B, X = PAL[i % len(PAL)]
    k = lambda pts: [(x * W, y * H) for x, y in pts]
    j = lambda v, a=0.04: v + r.uniform(-a, a)
    sd = lambda: r.randrange(1 << 30)
    fx = (lambda P: [(1 - x, y) for x, y in P]) if (i // 3) % 2 else (lambda P: P)
    big = min(W, H) if name != "extraLarge" else W * 1.12
    def st(P, w, pig, **kw):
        c.stroke(k(fx([(j(x), j(y)) for x, y in P])), w * big, pig, sd(), **kw)
    # underpainting: near-black strokes, so the words always stand on paint, also over a bright wallpaper
    deep = [tuple(v * f for v in hexc(U[q])) for q, f in ((0, 1), (1, .7), (2, .8), (3, .9), (5, .8), (1, 1), (4, .7))]
    n = {"small": 3, "medium": 3, "large": 4, "extraLarge": 5}[name]; tilt = r.uniform(-.07, .07)
    for q in range(n):
        y = (q + .5) / n; a, b = (-.12, r.uniform(1.0, 1.14)) if (q + i) % 2 else (1.12, r.uniform(-.12, .0))
        c.stroke(k([(a, y - tilt), (a * .66 + b * .34, y + r.uniform(-.03, .03)), (a * .3 + b * .7, y + r.uniform(-.03, .03)), (b, y + tilt)]), H / n * 1.22, [deep[(z + q) % 7] for z in range(7)], sd(), load=W * 1.75, tail=38 * m, gloss=.75, relief=.8)
    t = (i * 5 + i // 8) % 8
    if t == 0:      # a slash over a wave
        st([(-.15, .62), (.2, .40), (.6, .58), (1.15, .30)], .46, U)
        st([(-.12, .95), (.3, .80), (.7, .92), (1.15, .74)], .30, B, dry=.12)
        st([(.10, -.12), (.32, .25), (.62, .66), (1.02, 1.0)], .40, A, load=W * 1.7, tail=70 * m)
        st([(.68, -.08), (.82, .08), (1.12, .16)], .15, X)
    elif t == 1:    # a cross
        st([(-.1, -.1), (.3, .32), (.68, .70), (1.12, 1.12)], .42, U)
        st([(1.12, -.02), (.72, .30), (.30, .70), (-.05, 1.05)], .44, A, load=W * 1.7, tail=80 * m)
        st([(-.1, .20), (.14, .14), (.34, .02)], .16, X)
        st([(.70, 1.08), (.86, .90), (1.1, .84)], .18, B)
    elif t == 2:    # smears stacked like a wall
        for q, (y, w, pg) in enumerate([(.12, .30, U), (.40, .34, A), (.70, .33, B), (.95, .28, U)]):
            a, b = (-.12, r.uniform(.92, 1.15)) if q % 2 else (1.12, r.uniform(-.15, .05))
            st([(a, y), (a * .6 + b * .4, y - .05), (a * .3 + b * .7, y + .04), (b, y)], w, pg, load=W * 1.5, tail=60 * m)
        st([(.02, .27), (.35, .235), (.60, .27)], .07, X, load=W * .8, tail=40 * m)
    elif t == 3:    # one huge turning gesture
        st([(-.1, .10), (.3, .02), (.7, .10), (1.12, .02)], .28, B, dry=.10)
        st([(.98, .10), (.62, .02), (.18, .22), (.10, .62), (.45, .92), (.88, .80), (1.0, .50)], .36, A, load=W * 3.0, tail=90 * m)
        st([(.30, .46), (.60, .38), (1.1, .58)], .30, U)
        st([(-.1, .93), (.10, .98), (.30, 1.05)], .16, X)
    elif t == 4:    # falling blows
        for x, w, pg, l in [(.12, .30, U, 1.1), (.42, .30, A, .92), (.70, .32, B, 1.1), (.94, .26, U, .8)]:
            st([(x + .16, -.12), (x + .05, .3), (x - .02, .7), (x - .08, l)], w, pg, load=H * 1.35, tail=80 * m)
        st([(.60, .02), (.52, .34), (.50, .58)], .07, X, load=H * .8, tail=50 * m)
    elif t == 5:    # a rising wave
        st([(-.12, .30), (.25, .16), (.6, .22), (1.15, -.02)], .30, B)
        st([(-.12, 1.02), (.25, .90), (.62, .55), (1.12, .36)], .52, A, load=W * 1.9, tail=70 * m)
        st([(-.12, .66), (.20, .60), (.48, .40), (.74, .30)], .24, U, load=W * 1.1, tail=60 * m)
        st([(.62, 1.06), (.84, .90), (1.12, .84)], .20, X if X is not BONE and X is not GOLD else U)
    elif t == 6:    # torn apart from the middle
        for a in range(7):
            th = a * 6.283 / 7 + r.uniform(-.25, .25); pg = [U, A, B, U, A, U, B][a]
            st([(.5 + .06 * math.cos(th), .5 + .06 * math.sin(th)), (.5 + .4 * math.cos(th + .12), .5 + .4 * math.sin(th + .12)), (.5 + .85 * math.cos(th + .05), .5 + .85 * math.sin(th + .05))], .30, pg, taper=[.55, .9, 1.1, 1.1], load=W * 1.1, tail=70 * m)
        st([(.72, .04), (.86, .12), (1.08, .10)], .10, X)
    else:           # 2 heavy bands and a cut between them
        st([(-.12, .24), (.3, .14), (.7, .26), (1.14, .14)], .44, U)
        st([(1.14, .80), (.7, .70), (.3, .84), (-.14, .74)], .46, A, load=W * 1.8, tail=80 * m)
        st([(-.1, .56), (.35, .46), (.75, .52), (1.12, .44)], .10, X, load=W * 1.25, tail=60 * m, dry=.10)
    # the ground stays see-through: only the brush swipes under the words keep paint, with a raised wet edge
    M = mask(); c.A *= M; c.Ht *= M; c.G *= M
    # flung paint
    for q in range(int(26 + 40 * m)):
        a = r.gauss(-.6, .5); d = abs(r.gauss(0, .42)); x, y = (.72 + math.cos(a) * d) * W, (.40 + math.sin(a) * d) * H
        rad = (0.35 + 3.0 * r.random() ** 5) * (0.6 + .5 * m)
        g = INSET + FEATHER + rad * 2.6 + 3
        if not (g < x < W - g and g < y < H - g): continue
        c.drop(x, y, rad, r.choice([X[2], X[2], X[4], A[4], A[2], B[4]]), sd(), ex=r.uniform(1, 1.9), ang=a)

GAP = 0.155
def layout(text, w, h):
    """The breaks that give the largest single type size; among near ties, the most even lines."""
    ws = text.upper().replace("'", "\u2019").split(); n = len(ws); F = ImageFont.truetype(FONT, 200); cap = -F.getbbox("H", anchor="ls")[1] / 200
    ln = lambda a, b: F.getlength(" ".join(ws[a:b])) / 200
    best = None
    for mask in range(1 << (n - 1)):
        cut = [0] + [q + 1 for q in range(n - 1) if mask >> q & 1] + [n]
        if len(cut) > 9: continue
        L_ = [ln(a, b) for a, b in zip(cut, cut[1:])]; k = len(L_)
        f = min(w / max(L_), h / (cap * (k + GAP * (k - 1))))
        weak = sum(1 for a, b in zip(cut[1:-1], cut[2:]) if ws[a - 1] in ("A", "THE", "TO", "OF", "YOUR", "YOU'RE", "AN", "IN")) * .012
        sc = f * (1 - .22 * (1 - sum(L_) / k / max(L_)) - weak - (.05 if L_[-1] < .45 * max(L_) else 0))
        if best is None or sc > best[0]: best = (sc, f, [" ".join(ws[a:b]) for a, b in zip(cut, cut[1:])], cap)
    return best[1:]

def words(W, H, mx, my, text):
    f, lines, cap = layout(text, W - 2 * mx, H - 2 * my)
    F = ImageFont.truetype(FONT, f * S); k = len(lines); ch = cap * f; free = H - 2 * my - k * ch
    gap = min(free / (k - 1), ch * .30) if k > 1 else 0
    y = my + (free - gap * (k - 1)) / 2
    im = Image.new("L", (round(W * S), round(H * S)), 0); d = ImageDraw.Draw(im)
    for l in lines:
        bb = F.getbbox(l, anchor="ls"); d.text((mx * S - bb[0], (y + ch) * S), l, font=F, fill=255, anchor="ls"); y += ch + gap
    return np.asarray(im).astype(np.float32) / 255, f

def swipes(W, H, mx, my, text, i, name):
    """1 loaded brush swipe under each line, as long as its line: glass shows past the ends and at the corners"""
    f, lines, cap = layout(text, W - 2 * mx, H - 2 * my); F = ImageFont.truetype(FONT, 200); r = random.Random(500 + i)
    k = len(lines); ch = cap * f; free = H - 2 * my - k * ch; gap = min(free / (k - 1), ch * .30) if k > 1 else 0
    y = my + (free - gap * (k - 1)) / 2; c = Canvas(W, H); pitch = ch + gap; e = min(9.5, mx * .62)
    for q, l in enumerate(lines):
        w = F.getlength(l) / 200 * f; yc = y + ch / 2; hh = (ch / 2 + max(gap * .75, 7.5)) * 2
        x0 = mx - 1.5 + r.uniform(-3.2, 2.2) + hh * .10; x1 = min(mx + w + r.uniform(.45, 1.0) * ch + 9, W + 3); til = r.uniform(-.022, .022) * w
        a, b = (x0, x1); P = [(a, yc + til), (a * .66 + b * .34, yc - til * .2 + r.uniform(-1, 1)), (a * .3 + b * .7, yc + r.uniform(-1, 1)), (b, yc - til)]
        # the swipe itself stays whole under the words, and runs dry only past them
        c.stroke(P, hh, ["#808080", "#909090"], r.randrange(1 << 30), load=(mx + w + 3 - a), tail=max(10, b - mx - w - 2), rough=.24, cap=hh * .10 + e * .55, shadow=0, wet=.1)
        c.stroke([(a + 5, yc), ((a + mx + w) / 2, yc), (mx + w + 3, yc)], ch + 9, ["#808080", "#909090"], r.randrange(1 << 30), load=9999, rough=.05, shadow=0)
        y += pitch
    return np.clip(c.A, 0, 1)

def finish(c, t, dark=0.40):
    """paint, its shadow on the ground, the words and theirs; edges fade out 2 pt inside the widget"""
    a = c.A; rgb = c.lit()
    m = np.float32([[1, 0, 5], [0, 1, 8]]); sh = cv2.warpAffine(blur(a, 7), m, (c.W, c.H)) * .60
    out = np.dstack([np.zeros_like(rgb), sh])
    if t is not None:   # the painting falls back behind the words
        halo = np.clip(blur(t, 16) * 1.05, 0, 1) * dark
        rgb = rgb * (1 - halo * .72)[..., None]
        cs = np.clip(cv2.warpAffine(blur(t, 4.5), np.float32([[1, 0, 4], [0, 1, 6]]), (c.W, c.H)) * 1.05, 0, 1) * .82
    out = over(out, pm(rgb, a))
    if t is not None:
        out = over(out, np.dstack([np.zeros_like(rgb), cs])); out = over(out, np.dstack([t, t, t, t]))
    return out

def crop(out):
    k = INSET * S; out = out[k:-k, k:-k]; h, w = out.shape[:2]
    r = lambda n: np.clip(np.minimum(np.arange(n) + .5, np.arange(n)[::-1] + .5) / (FEATHER * S), 0, 1)
    f = np.outer(r(h), r(w)); f = f * f * (3 - 2 * f); return out * f[..., None].astype(np.float32)

def save(out, path, scale=1.0, colors=256, q=100):
    if scale != 1: out = cv2.resize(out, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    a = np.clip(out[..., 3:4], 0, 1); rgb = np.where(a > 1e-3, out[..., :3] / np.maximum(a, 1e-3), 0)
    im = Image.fromarray((np.clip(np.concatenate([rgb, a], 2), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    if colors: im = imagequant.quantize_pil_image(im, dithering_level=0.75, max_colors=colors, min_quality=0, max_quality=q)
    im.save(path)

def make(name, i):
    W, H, mx, my = FAM[name]; c = Canvas(W, H); compose(c, W, H, i, name, lambda: swipes(W, H, mx, my, Q[i], i, name))
    t, f = words(W, H, mx, my, Q[i]); return crop(finish(c, t)), f

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); fams = sys.argv[2].split(",") if len(sys.argv) > 2 else list(FAM); ids = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(Q))
    for n in fams:
        fs = []
        for i in ids:
            o, f = make(n, i); fs.append(f); save(o, f"{out}/{n}-{i}.png", 2 / 3 if n == "extraLarge" else 1, None if n == "small" else 256)
        print(n, "type size", round(min(fs)), "to", round(max(fs)), flush=True)
