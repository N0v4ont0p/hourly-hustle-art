# Day Burn: the day as one heavy stroke of oil paint that burns from midnight to midnight.
import sys, os, json
os.environ["OIL"] = "/home/claude/oil/liboil2.so"
from oil import *
from hustle import FONT, crop, save, over, pm
from PIL import Image, ImageDraw, ImageFont
SPEC = {
 "small": dict(W=162, H=162, label=(11.5, 15, 25.5, .07), fuse=(121, 54, 15, 147), sky=80),
 "medium": dict(W=342, H=162, label=(14, 18, 28, .10), tag=(35.5, 324, 90, "r"), fuse=(130, 50, 18, 324), sky=44, num=(18, 222, 95)),
 "large": dict(W=342, H=358, label=(17.5, 20, 38, .12), tag=(46, 20, 199, "l"), fuse=(256, 92, 20, 322), marks=(12.5, 337), sky=146),
 "extraLarge": dict(W=342, H=554, label=(20.5, 22, 45, .12), tag=(66, 22, 232, "l"), fuse=(378, 156, 22, 320), marks=(13.5, 522), sky=166),
 "extraWide": dict(W=742, H=358, label=(17.5, 20, 38, .12), tag=(104, 722, 124, "r"), fuse=(248, 104, 20, 722), marks=(13, 337), sky=146),
}
LIVE = ["#8A1004", "#E23A08", "#FF7A10", "#C81E06", "#FFB01C", "#F04A0A", "#FFDF5A", "#FF6410"]
CHAR = ["#050405", "#141113", "#221D20", "#0A0809", "#312B2E", "#100D0F"]
DEAD = ["#3A3A42", "#6E6E78", "#9A9AA4", "#52525C", "#C6C6CE", "#7C7C86"]

def words(W, H, sp):
    im = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(im); F = lambda pt: ImageFont.truetype(FONT, pt * S)
    def put(txt, pt, x, base, track=0, a=1.0, anchor="l"):
        f = F(pt); tr = track * pt * S; w = sum(f.getlength(ch) + tr for ch in txt) - tr
        X = x * S - (w if anchor == "r" else w / 2 if anchor == "m" else f.getbbox(txt[0], anchor="ls")[0])
        for ch in txt: d.text((X, base * S), ch, font=f, fill=int(255 * a), anchor="ls"); X += f.getlength(ch) + tr
    pt, x, b, tr = sp["label"]; put("OPPORTUNITIES LEFT", pt, x, b, tr)
    if "tag" in sp: pt, x, b, an = sp["tag"]; put("HUSTLE.", pt, x, b, .01, 1, an)
    if "marks" in sp:
        pt, b = sp["marks"]; x0, x1 = sp["fuse"][2:]
        for h, t in [(0, "12 AM"), (6, "6 AM"), (12, "NOON"), (18, "6 PM"), (24, "12 AM")]:
            put(t, pt, x0 + (x1 - x0) * h / 24, b, .05, .82, "l" if h == 0 else "r" if h == 24 else "m")
    return np.asarray(im).astype(np.float32) / 255

def field(c, sx, sy, seed):
    o = np.zeros((c.H, c.W), np.float32); L.noise2(c.W, c.H, F(sx * S), F(sy * S), ctypes.c_uint32(seed), p(o)); return o
def cracks(c, cx, cy, seed):
    a = np.zeros((c.H, c.W), np.float32); b = np.zeros_like(a); L.cells(c.W, c.H, F(cx * S), F(cy * S), ctypes.c_uint32(seed), p(a), p(b)); return a, b

def family(name, hours, out):
    sp = SPEC[name]; W, H = sp["W"], sp["H"]; cy, th, x0, x1 = sp["fuse"]; txt = words(W, H, sp)
    am = .55 if th > 120 else 1.0
    path = [(-.14 * W, cy + th * .05), (.2 * W, cy - th * .07 * am), (.52 * W, cy + th * .06 * am), (.8 * W, cy - th * .05 * am), (1.14 * W, cy + th * .03)]
    live = Canvas(W, H); kw = dict(streak=max(1.6, th * .034), slen=130, rough=.05, tail=2, cap=2, load=W * 9, gloss=.75, relief=1.25, contrast=2.3)
    live.stroke(path, th, LIVE, 77, **kw)
    X = np.arange(live.W, dtype=np.float32)[None] / S; Y = np.arange(live.H, dtype=np.float32)[:, None] / S
    nz = field(live, 3.2, 3.2, 5); nf = field(live, 1.1, 1.1, 6); nb = field(live, 14, 9, 7)
    e1, id1 = cracks(live, th * .105 + 1.2, th * .085 + 1.0, 21); e2, id2 = cracks(live, th * .36, th * .8, 22); e3, _ = cracks(live, th * .045 + .6, th * .04 + .6, 23)
    for h in hours:
        r = random.Random(h * 131 + W); tip = x0 + (x1 - x0) * h / 24; grow = .84 + .34 * h / 23; sd = lambda: r.randrange(1 << 30)
        c = Canvas(W, H); u = np.linspace(0, 1, 60); xs = -.14 * W + 1.28 * W * u
        # the oldest end has burnt away from both sides
        span = max(th * 1.6, tip + .1 * W); back = np.clip((tip - xs) / span, 0, 1); tp = (1 - .10 * np.clip((tip - xs) / th, 0, 1)) * (1 - .62 * back ** 1.25)
        ch = Canvas(W, H); de = Canvas(W, H)
        ch.stroke(path, th, CHAR, 77, taper=tp, **{**kw, "gloss": .5, "rough": .30}); de.stroke(path, th, DEAD, 77, taper=tp, **{**kw, "gloss": .1, "rough": .30})
        edge = tip + 1.8 * np.sin(Y * .23 + h) + 1.1 * np.sin(Y * .61 + 2 * h) + (nz - .5) * th * .16
        d = X - edge; bk = np.maximum(-d, 0); age = ss(0.5 * th, max(1.3 * th, min(3.6 * th, span * .95)), bk + (nb - .5) * th * .9); burnt = 1 - ss(-.35, .35, d)
        near = np.exp(-bk / (th * .30)); mid = np.exp(-bk / (th * .75))
        # burnt: alligator char with deep cracks, then pale ash that crumbles
        C = ch.C * (1 - age[..., None]) + de.C * age[..., None] * (.55 + .6 * id1[..., None])
        C = C * (.75 + .5 * id1[..., None] * (1 - age[..., None] * .5))
        w1 = .10 + .05 * nz; k1 = 1 - ss(w1 * .35, w1 * 1.5, e1); k2 = (1 - ss(.012, .055, e2)) ; k3 = (1 - ss(.03, .16, e3)) * .5
        crack = np.clip(np.maximum(k1 * (1 - .35 * age), k2), 0, 1); Ht = ch.Ht * (1 - age) + de.Ht * age * .8
        Ht = Ht + (id1 - .5) * 5.0 * (th / 92) ** .5 + np.sqrt(np.clip(e1, 0, 1)) * 5.5 * (th / 92) ** .5 - crack * 6 - k3 * 1.6 * (.4 + age)
        C = C * (1 - .88 * crack[..., None]) * (1 - .25 * k3[..., None])
        A = np.maximum(ch.A, 0) * (1 - ss(.80 - .30 * age ** 1.4, .86 - .30 * age ** 1.4, nz * .6 + nf * .4) * ss(.15, .5, age))
        A = A * (1 - k2 * ss(.35, .75, age) * .96)
        G = .55 * (1 - age) * (1 - crack)
        glow = np.clip(crack * mid * 1.25 + (nz > .62) * near * .35, 0, 1); heat = np.clip(near * 1.1, 0, 1)
        gc = np.dstack([np.ones_like(glow), .20 + .62 * np.clip(heat * glow, 0, 1), .02 + .34 * np.clip(heat * glow, 0, 1) ** 2])
        C = C * (1 - glow[..., None]) + gc * glow[..., None]; C = C + near[..., None] ** 1.6 * np.array([.42, .07, .01], np.float32) * (1 - glow[..., None]); E = gc * glow[..., None]
        # what is left: heat runs ahead of the edge along the strands, white-gold, over a thin scorched rim
        lum = live.C.mean(2); reach = th * (.05 + .22 * lum ** 1.5); hot = np.exp(-np.maximum(d, 0) / reach); LC = live.C + (np.array([1, .93, .62], np.float32) - live.C) * hot[..., None] * .95
        LE = np.dstack([hot, hot * .72, hot * .28]) * .9
        b = burnt[..., None]; c.C[:] = C * b + LC * (1 - b); c.E[:] = E * b + LE * (1 - b); c.A[:] = A * burnt + live.A * (1 - burnt); c.Ht[:] = Ht * burnt + (live.Ht + 1.5) * (1 - burnt); c.G[:] = G * burnt + live.G * (1 - burnt)
        # crumbs and flakes falling off the ash
        for _ in range(int(16 + th * .5)):
            q = r.random(); x = tip - (.15 + q * 3.4) * th; y = cy + th * (.40 - .22 * q) + abs(r.gauss(0, .17)) * th
            if y < H - 3: c.drop(x, y, r.uniform(.35, 1.5) * (th / 92) ** .4, r.choice(CHAR[1:5] if q < .35 else DEAD), sd(), ex=r.uniform(1, 1.9), ang=r.uniform(0, 3), dome=.7, gloss=.1)
        # the fire. It never climbs over the live digits, and stays low behind HUSTLE.
        sky = sp["sky"]
        if "tag" in sp:
            tw = ImageFont.truetype(FONT, 100).getlength("HUSTLE.") / 100 * sp["tag"][0]; tx = sp["tag"][1]; lo, hi = (tx, tx + tw) if sp["tag"][3] == "l" else (tx - tw, tx)
            inside = ss(lo - th * .25, lo + th * .1, tip) * (1 - ss(hi + th * .02, hi + th * .30, tip)); sky = sky + (sp["tag"][2] + 3 - sky) * float(inside)
        if 'num' in sp: a_, b_, f_ = sp['num']; sky = max(sky, sky + (f_ - sky) * float(1 - ss(b_ + th * .1, b_ + th * .45, tip)))
        top = cy - th * .5; rise = max(top - sky, th * .22); rise = min(rise, th * 1.05) * min(1, grow * .95)
        lean = 1.0 if 'tag' not in sp or sp['tag'][3] == 'r' else float(1 - .42 * ss(hi + th * 1.0, hi + th * .55, tip) * ss(hi - th * .1, hi + th * .2, tip))
        def flame(pig, reach, wd, n, em, spread, alpha=1.0, lo=-.47, hi=.40, dry=0.0):
            for q in range(n):
                f = (q + r.random()) / n; y0 = cy + (hi + (lo - hi) * f) * th; bx = float(np.interp(y0, Y[:, 0], edge[np.arange(live.H), np.clip(int(tip * S), 0, live.W - 1)])) + r.gauss(0, spread) * th
                hh = (y0 - top + rise) * reach * r.uniform(.55, 1.0); ln = hh * r.uniform(.30, .80) * lean; sw = r.choice([-1, 1]) * r.uniform(.03, .10) * min(hh, th * .9)
                P = [(bx + .03 * th, y0 + .02 * th), (bx - ln * .12 + sw * .5, y0 - hh * .28), (bx - ln * .52 - sw, y0 - hh * .66), (bx - ln * .80 + sw * .5, y0 - hh * .88), (bx - ln * 1.0 + sw * 1.3, y0 - hh)]
                c.stroke(P, th * wd * r.uniform(.75, 1.25), pig, sd(), taper=[.45, .95, 1.0, .62, .08], load=hh * 3.2, tail=th * .08, cap=th * .03, em=em, relief=1.25, gloss=.55, rough=.16, streak=max(.9, th * .013), slen=26, shadow=0, wet=.10, alpha=alpha, dry=dry)
        nn = max(1, th / 92) ** .5
        flame(["#2A0206", "#7E0808", "#B8140A", "#4E0406", "#D62A0C"], 1.0, .19, int(12 * nn), .22, .06, hi=.26)
        flame(["#8E0A06", "#E22C08", "#FF5210", "#B81606", "#FF7A18"], .86, .165, int(14 * nn), .36, .05, hi=.34)
        flame(["#E03A06", "#FF7A10", "#FFA81C", "#F05A0A", "#FFC83A"], .66, .13, int(14 * nn), .48, .042)
        flame(["#FF9A14", "#FFC42C", "#FFE468", "#FFB01E", "#FFF2A8"], .48, .092, int(13 * nn), .74, .036)
        flame(["#FFC83A", "#FFE98A", "#FFFBE0", "#FFD858"], .30, .058, int(11 * nn), .95, .024)
        # single licks that tear loose above the fire
        for q in range(int(5 * nn * grow)):
            hh = rise * r.uniform(.16, .34); bx = tip - rise * r.uniform(.15, .75) * lean + r.uniform(-.1, .22) * th; y0 = top - rise * r.uniform(.45, .72)
            if y0 - hh > sky - 4: c.stroke([(bx + hh * .1, y0), (bx - hh * .02, y0 - hh * .45), (bx - hh * .45, y0 - hh)], th * r.uniform(.05, .09), ["#C81E06", "#FF6A10", "#FFB42C"], sd(), taper=[.1, 1, .7, .08], em=.5, relief=1.1, rough=.04, shadow=0, streak=.9, slen=14, load=99)
        # sparks: flung paint, a thin tail and a white-hot bead
        for q in range(int((20 + th * .20) * grow)):
            a = math.radians(r.choice([r.uniform(-168, -96), r.uniform(-150, -30), r.uniform(-86, -12)])); v = (.30 + 1.05 * r.random() ** 1.5) * th * grow; oy = cy + r.uniform(-.40, .20) * th
            ex, ey = tip + math.cos(a) * v, oy + math.sin(a) * v; ey += .16 * v
            if ey < sky - .02 * th or not 3 < ex < W - 3: continue
            hotc = r.choice(["#FFF6D0", "#FFE07A", "#FFC030", "#FF8A1C", "#FF5A14"]); tl = r.uniform(.14, .40) * v; ux, uy = math.cos(a), math.sin(a) + .25
            if r.random() < .62: c.stroke([(ex - ux * tl, ey - uy * tl), (ex - ux * tl * .5, ey - uy * tl * .56), (ex, ey)], r.uniform(.8, 1.7) * (th / 92) ** .35, [hotc, "#FFB428", "#FFF3C0"], sd(), taper=[.05, .5, 1], em=.9, shadow=0, relief=.8, slen=10, cap=0, tail=.5)
            c.drop(ex, ey, r.uniform(.45, 1.9) * (th / 92) ** .35, hotc, sd(), ex=r.uniform(1, 1.6), ang=a, em=.95)
        # light it, then let the fire light everything around it
        rgb = c.lit(strength=.66, spec=1.05); a = c.A
        warm = np.exp(-((X - tip) ** 2 + (Y - cy + th * .15) ** 2) / (th * .95) ** 2); rgb = np.clip(rgb * (1 + warm[..., None] * np.array([.55, .22, .04], np.float32) * burnt[..., None]), 0, 1)
        em = np.clip(c.E * a[..., None], 0, 1)
        b1 = blur(em, th * .045 * S); b2 = blur(em, th * .16 * S); b3 = blur(em, th * .42 * S)
        gl = np.clip(b1 * .55 + b2 * .85 + b3 * 1.5 * grow, 0, 1); ga = np.clip(gl.max(2), 0, .92)
        sh = cv2.warpAffine(blur(a, 7), np.float32([[1, 0, 5], [0, 1, 9]]), (c.W, c.H)) * .62
        img = np.dstack([np.zeros_like(rgb), sh * (1 - ga)]); img = over(img, np.dstack([gl * ga[..., None] / np.maximum(gl.max(2), 1e-3)[..., None], ga]))
        # smoke: dry grey-violet brushwork rising off the burnt side, under the fire
        sm = Canvas(W, H); room = max(6, top - sky)
        for q in range(4):
            sx = tip - th * r.uniform(.35, 1.5); hh = room * r.uniform(.55, .95); w_ = th * r.uniform(.12, .22)
            sm.stroke([(sx, top + th * .16), (sx - w_ * .9, top - hh * .35), (sx + w_ * .5, top - hh * .7), (sx - w_ * 1.4, top - hh)], w_, ["#1A1A26", "#34344A", "#50506A", "#262636"], sd(), taper=[.4, .9, 1.1, .7], dry=.42, load=hh * 1.8, tail=hh * .4, relief=.5, gloss=.05, shadow=0, streak=1.2)
        sa = sm.A * .50 * float(ss(0, th * .8, tip)); img = over(img, pm(sm.lit(), sa))
        img = over(img, pm(rgb, a)); scr = np.clip(b1 * .16 + b2 * .26, 0, 1); img[..., :3] = img[..., :3] + (img[..., 3:4] - img[..., :3]).clip(0) * scr
        # words: pure white, only a soft shadow of their own
        cs = np.clip(cv2.warpAffine(blur(txt, 4), np.float32([[1, 0, 2], [0, 1, 4]]), (c.W, c.H)) * 1.0, 0, 1) * .60
        img = over(img, np.dstack([np.zeros_like(rgb), cs])); img = over(img, np.dstack([txt] * 4))
        op = (img[..., 3] > .97) & (txt < .01); q = np.round(img[..., :3] * 63.75) / 63.75; img[..., :3] = np.where(op[..., None], q, img[..., :3])   # 6 bits are plenty inside textured paint
        save(crop(img), f"{out}/{name}-{h}.png", 2 / 3 if name in ("extraLarge", "extraWide") else 1, None)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); fams = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SPEC); hrs = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(24)
    for n in fams: family(n, hrs, out); print(n, flush=True)
