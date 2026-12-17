"""Paints the Day Burn widget: one picture per widget size and hour of the day.

The day is a fuse: a long brush stroke across the widget that runs off both edges. Hours gone are ash,
hours left are vivid ember and sun yellow, and the burning tip (charred, glowing, throwing sparks) marks
the start of this hour. All white words that do not tick (the label, the line of the hour, the hour marks,
the seconds gone) are drawn in here as pure #FFFFFF, so iOS keeps them white on a Clear Home Screen.
The live countdowns are iOS text, laid by widget.js into the slots of SPEC.

Usage: python3 burn.py OUT [family ...] [--hours 0,12]
"""
import json, math, random, sys
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
ARGS = [a for a in sys.argv[2:] if not a.startswith("--")]
HOURS = list(range(24))
if "--hours" in sys.argv:
    HOURS = [int(x) for x in sys.argv[sys.argv.index("--hours") + 1].split(",")]
    ARGS = [a for a in ARGS if a != sys.argv[sys.argv.index("--hours") + 1]]
S_DRAW, S = 4, 3          # px per pt while painting, and in the output
INSET = 2                 # the picture stands 2 pt in from each edge (iOS keeps color only for a picture smaller than the widget)
FEATHER = 4
BLACK = "/home/claude/fonts/BarlowCondensed-Black.ttf"
BOLD = "/home/claude/fonts/BarlowCondensed-Bold.ttf"

ULTRA, PINK = (0.13, 0.24, 1.00), (1.00, 0.20, 0.50)
FIRE, FLAME = (1.00, 0.33, 0.07), (1.00, 0.70, 0.08)
ASH, CINDER = (0.50, 0.52, 0.60), (0.32, 0.33, 0.40)
PARTNER = {ULTRA: (0.36, 0.20, 1.00), PINK: (0.85, 0.10, 0.62), FIRE: (1.00, 0.74, 0.10), FLAME: (1.00, 0.88, 0.30),
           ASH: (0.48, 0.50, 0.58), CINDER: (0.30, 0.31, 0.38)}

# The line of each hour: short for small, long for the other sizes. Loss, the clock and finishing win the day;
# the night hours send you to sleep, since rest is part of winning tomorrow.
LINES = [
    ("NEW DAY.", "FRESH DAY. SLEEP NOW. ATTACK AT DAWN."),
    ("SLEEP.", "REST IS TRAINING. GO TO BED."),
    ("SLEEP.", "RECOVER NOW. TOMORROW NEEDS YOU SHARP."),
    ("RECHARGE.", "SLEEP. THE DAY AHEAD WILL TEST YOU."),
    ("REST UP.", "REST NOW. RISE READY TO WORK."),
    ("FIRST LIGHT.", "THE EARLY HOURS BELONG TO WINNERS."),
    ("RISE.", "BEAT THE DAY BEFORE IT BEATS YOU."),
    ("LOCK IN.", "THIS HOUR SETS THE TONE FOR TODAY."),
    ("NO WARM-UP.", "THE DAY IS MOVING. MOVE FASTER."),
    ("FULL SPEED.", "EVERY SECOND YOU WORK NOW COMPOUNDS."),
    ("GUARD IT.", "DISTRACTION IS THEFT. PROTECT YOUR TIME."),
    ("TICK TOCK.", "NOON IS COMING. WHAT HAVE YOU DONE?"),
    ("HALF GONE.", "THE OTHER HALF DECIDES TODAY."),
    ("NO SLUMP.", "THE AFTERNOON IS WHERE MOST PEOPLE QUIT."),
    ("PUSH.", "TIRED IS A FEELING. DONE IS A FACT."),
    ("KEEP GOING.", "YOU CAN STILL WIN TODAY. PROVE IT."),
    ("DON'T COAST.", "WIN THE HOURS EVERYONE ELSE WASTES."),
    ("LIGHT FADES.", "FINISH WHAT YOU STARTED THIS MORNING."),
    ("LAST PUSH.", "ONE MORE HARD HOUR. THEN ANOTHER."),
    ("CLOSE IT OUT.", "TODAY IS ALMOST WRITTEN. MAKE IT COUNT."),
    ("FINAL HOURS.", "NOBODY GETS TODAY BACK. NOT EVEN YOU."),
    ("FINISH STRONG.", "WRAP IT UP. THEN SHUT IT DOWN."),
    ("DAY'S END.", "PLAN TOMORROW. THEN GO TO SLEEP."),
    ("LAST HOUR.", "REST NOW. TOMORROW, GO EVEN HARDER."),
]

# Everything in base points (iPhone sizes). widget.js reads the same numbers for its live slots.
SPEC = json.load(open("/home/claude/paint/burn-spec.json"))


# ---------------------------------------------------------------- brush (from the Hourly Hustle painter)
def catmull(pts, n):
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def frame(curve):
    lens = [0.0]
    for a, b in zip(curve, curve[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    total = lens[-1] or 1.0
    normals = []
    for i in range(len(curve)):
        a, b = curve[max(0, i - 1)], curve[min(len(curve) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        normals.append((-dy / d, dx / d))
    return curve, normals, [l / total for l in lens]


def shade(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def mix(c, w, k):
    return tuple(v + (w - v) * k for v in c)


def stroke(ctx, color, pts, width_pt, rng, even=False, alpha=1.0):
    """Washes, 46 bristles in 5 tones that run dry, fine hairs, a wet sheen and flecks.
    even: an even width along the whole length (the fuse), else a tapered dragged stroke."""
    Sd = S_DRAW
    wpx = width_pt * Sd
    curve, normals, share = frame(catmull([(x * Sd, y * Sd) for x, y in pts], 120))
    seed = rng.random() * 10
    partner = PARTNER[color]

    def prof(s):
        if even:
            return max(0.0, min(1.0, s / 0.02) ** 0.4 * min(1.0, (1 - s) / 0.02) ** 0.4 * (1 + 0.07 * math.sin(s * 13 + seed) + 0.04 * math.sin(s * 31 + seed * 2)))
        return max(0.0, min(1.0, s / 0.05) ** 0.4 * min(1.0, (1 - s) / 0.35) ** 0.7 * (1 + 0.12 * math.sin(s * 9 + seed) + 0.06 * math.sin(s * 23 + seed * 2)))

    def at(i, o, extra=0.0):
        w = wpx * prof(share[i]) / 2
        n = normals[i]
        return curve[i][0] + n[0] * (o * w + extra), curve[i][1] + n[1] * (o * w + extra)

    def trail(o, t0, t1, dry, wob, gap=0.3):
        segs, cur, on = [], [], True
        for i in range(len(curve)):
            s = share[i]
            if s < t0 or s > t1:
                continue
            if s > dry and rng.random() < gap * 0.35 + (s - dry) * 0.25:
                on = not on
                if cur:
                    segs.append(cur)
                cur = []
            if on:
                cur.append(at(i, o, wob(s)))
        if cur:
            segs.append(cur)
        return [g for g in segs if len(g) > 1]

    def draw(segs, rgb, a, lw, ridge=True):
        a *= alpha
        for g in segs:
            if ridge:
                ctx.new_path()
                for k, (x, y) in enumerate(g):
                    (ctx.line_to if k else ctx.move_to)(x + 0.5 * Sd, y + 0.7 * Sd)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(lw)
                ctx.set_source_rgba(*shade(rgb, 0.3), a * 0.4); ctx.stroke()
            ctx.new_path()
            for k, (x, y) in enumerate(g):
                (ctx.line_to if k else ctx.move_to)(x, y)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(lw)
            ctx.set_source_rgba(*rgb, a); ctx.stroke()

    def hue():
        k = rng.uniform(0.0, 0.6)
        return tuple(a + (b - a) * k for a, b in zip(color, partner))

    flat = lambda s: 0.0
    # On an even fuse the dry runs are rarer, so the body stays full from edge to edge.
    dry_lo, dry_hi = (0.86, 0.97) if even else (0.42, 0.78)
    for b in range(5):
        o = -0.78 + b * 0.39 + rng.uniform(-0.05, 0.05)
        draw(trail(o, rng.uniform(0.0, 0.03), rng.uniform(0.9, 1.0) if even else rng.uniform(0.66, 0.82), 0.97, flat), shade(hue(), rng.uniform(0.75, 0.9)), rng.uniform(0.38, 0.52), wpx * 0.22, ridge=False)
    count = 46
    tones = [0.55, 0.74, 0.92, 1.08, 1.25]
    for b in range(count):
        o = -1 + 2 * (b + rng.uniform(0.1, 0.9)) / count
        edge = abs(o)
        if even:
            t0, t1 = rng.uniform(0, 0.03) * (0.3 + edge), 1 - rng.uniform(0, 0.05) * (0.3 + edge)
        else:
            t0 = rng.uniform(0, 0.04) + edge * edge * rng.uniform(0, 0.1)
            t1 = 1 - rng.uniform(0, 0.42) * (0.25 + edge)
        dry = rng.uniform(dry_lo, dry_hi)
        ph, amp = rng.random() * 6.28, rng.uniform(0, 1.2) * Sd
        draw(trail(o, t0, t1, dry, lambda s: amp * math.sin(s * 17 + ph), gap=0.12 if even else 0.3), shade(hue(), rng.choice(tones)), rng.uniform(0.58, 1.0), max(0.7 * Sd, wpx / count * rng.uniform(0.8, 2.4)))
    for b in range(34):
        o = rng.uniform(-0.95, 0.95)
        ph, amp = rng.random() * 6.28, rng.uniform(0, 1.6) * Sd
        lo = rng.uniform(0.0, 0.5) if even else rng.uniform(0.2, 0.6)
        draw(trail(o, lo, rng.uniform(0.9, 1.0), rng.uniform(0.6, 0.95), lambda s: amp * math.sin(s * 23 + ph), gap=0.5), shade(hue(), rng.uniform(0.8, 1.2)), rng.uniform(0.45, 0.85), rng.uniform(0.35, 0.8) * Sd, ridge=False)
    for b in range(6 if even else 4):
        lo = rng.uniform(0.0, 0.6) if even else rng.uniform(0.05, 0.18)
        draw(trail(rng.uniform(-0.6, -0.2), lo, lo + rng.uniform(0.15, 0.4), 0.99, flat), mix(color, 1.0, 0.62), rng.uniform(0.3, 0.55), rng.uniform(0.6, 1.3) * Sd, ridge=False)
    if not even:
        end = curve[-1]
        for _ in range(rng.randint(4, 8)):
            r = rng.uniform(0.5, 2.2) * Sd
            ctx.new_path(); ctx.arc(end[0] + rng.gauss(0, wpx * 0.45), end[1] + rng.gauss(0, wpx * 0.45), r, 0, 2 * math.pi)
            ctx.set_source_rgba(*shade(hue(), rng.uniform(0.85, 1.1)), rng.uniform(0.6, 0.95) * alpha); ctx.fill()


def layer(W, H, paint):
    """Paint at S_DRAW, return a float RGBA array at S (premultiplied)."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * S_DRAW, H * S_DRAW)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    paint(ctx)
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H * S_DRAW, W * S_DRAW, 4)
    img = Image.fromarray(buf[..., [2, 1, 0, 3]].copy(), "RGBA").resize((W * S, H * S), Image.LANCZOS)
    return np.asarray(img).astype(np.float32) / 255.0   # cairo is premultiplied already


def over(dst, src):
    """Premultiplied src over dst."""
    return src + dst * (1 - src[..., 3:4])


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- words
def font(path, pt):
    return ImageFont.truetype(path, int(round(pt * S)))


def text_mask(W, H, items):
    """items: (text, font path, size pt, x pt, y pt, tracking pt, alpha 0-1, anchor). Returns (L mask, list of boxes)."""
    m = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(m)
    for txt, path, pt, x, y, track, a, anchor in items:
        f = font(path, pt)
        fill = int(255 * a)
        if track:
            widths = [f.getlength(c) + track * S for c in txt]
            total = sum(widths) - track * S
            X = x * S - (total if anchor == "ra" else total / 2 if anchor == "ma" else 0)
            for c, w in zip(txt, widths):
                d.text((X, y * S), c, font=f, fill=fill, anchor="la")
                X += w
        else:
            d.text((x * S, y * S), txt, font=f, fill=fill, anchor=anchor)
    return m


def fit_lines(text, path, pt, width, max_lines):
    """Best line breaks (even lines, no lone short word); shrinks the size until it fits."""
    import itertools
    words = text.split()
    while pt > 10:
        f = font(path, pt)
        best = None
        for cuts in itertools.product([0, 1], repeat=len(words) - 1):
            lines, cur = [], [words[0]]
            for c, w in zip(cuts, words[1:]):
                if c:
                    lines.append(" ".join(cur)); cur = [w]
                else:
                    cur.append(w)
            lines.append(" ".join(cur))
            if len(lines) > max_lines:
                continue
            ws = [f.getlength(l) / S for l in lines]
            if max(ws) > width:
                continue
            lone = len(lines) > 1 and any(" " not in l and len(l.strip(".,?!")) <= 4 for l in lines)
            ends = sum(1 for l in lines[:-1] if l[-1] in ".?!")
            cost = len(lines) * 20 + (60 if lone else 0) + 10 * sum((max(ws) - w) ** 2 for w in ws) / width ** 2 - 4 * ends
            if best is None or cost < best[0]:
                best = (cost, lines)
        if best:
            return pt, best[1]
        pt -= 1
    return pt, [text]


# ---------------------------------------------------------------- one family
def family(name):
    sp = SPEC[name]
    W, H = sp["W"], sp["H"]
    fz = sp["fuse"]
    cy, th = fz["y"], fz["thick"]
    x0, x1 = fz["x0"], fz["x1"]          # where 0:00 and 24:00 fall on the fuse
    pts = [(-0.12 * W, cy + th * 0.06), (0.22 * W, cy - th * 0.08), (0.52 * W, cy + th * 0.05), (0.80 * W, cy - th * 0.06), (1.12 * W, cy + th * 0.04)]
    core = [(x, y - th * 0.05) for x, y in pts]

    def fuse(colors, alpha):
        def p(ctx):
            rng = random.Random(4242 + W + H)
            stroke(ctx, colors[0], pts, th, rng, even=True, alpha=alpha)
            stroke(ctx, colors[1], core, th * 0.16, rng, even=True, alpha=alpha * 0.45)
        return p

    vivid = layer(W, H, fuse((FIRE, FLAME), 1.0))
    ash = layer(W, H, fuse((ASH, CINDER), 0.5))

    def accents(ctx):
        rng = random.Random(77 + W)
        for a in sp["accents"]:
            color = ULTRA if a["c"] == "ultra" else PINK
            stroke(ctx, color, [(x * W, y * H) for x, y in a["pts"]], a["w"], rng)
    accent = layer(W, H, accents)

    Hs, Ws = H * S, W * S
    X = np.arange(Ws, dtype=np.float32)[None, :].repeat(Hs, 0)
    Y = np.arange(Hs, dtype=np.float32)[:, None].repeat(Ws, 1)
    band = smooth(th * 0.75 * S, th * 0.45 * S, np.abs(Y - cy * S))   # 1 inside the fuse's height

    for h in HOURS:
        rng = random.Random(h * 31 + W)
        tip = (x0 + (x1 - x0) * h / 24) * S
        ph = rng.random() * 6
        b = tip + S * (2.2 * np.sin(Y / S * 0.21 + ph) + 1.2 * np.sin(Y / S * 0.57 + ph * 2) + 0.8 * np.sin(Y / S * 1.3 + ph * 3))
        d = (X - b) / S                                   # pt right of the burning edge
        m = smooth(-1.2, 1.2, d)[..., None]               # 1 = still to burn
        v = vivid.copy()
        char = (0.18 + 0.82 * smooth(0.0, 13.0, d))[..., None]
        v[..., :3] *= char
        hot = np.exp(-(d / 1.6) ** 2)[..., None] * v[..., 3:4]
        v[..., :3] = np.minimum(v[..., 3:4], v[..., :3] + hot * np.array([1.0, 0.78, 0.38], np.float32) * 1.25)
        fz_img = ash * (1 - m) + v * m
        # glowing embers in the fresh ash just behind the edge
        emb = smooth(-16, -2, d) * (1 - smooth(-2, 0, d))
        # glow: a soft orange halo around the burning edge, under the stroke
        glow_a = (np.exp(-(d / 5.0) ** 2) * band).astype(np.float32)
        g = Image.fromarray((glow_a * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(7 * S))
        ga = np.asarray(g).astype(np.float32)[..., None] / 255.0 * 0.85
        glow = np.concatenate([ga * np.array([1.0, 0.45, 0.08], np.float32), ga], axis=2)

        # sparks and embers, drawn with cairo at S
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Ws, Hs)
        c = cairo.Context(surf)
        c.set_antialias(cairo.ANTIALIAS_BEST)
        for _ in range(int(14 + th * 0.55)):
            y = cy + rng.gauss(0, th * 0.28)
            x = tip / S + rng.gauss(0, 2.0)
            ang = math.radians(rng.uniform(-165, -40))
            ln = rng.uniform(3, 7 + th * 0.18)
            r0 = (x * S, y * S)
            r1 = ((x + math.cos(ang) * ln) * S, (y + math.sin(ang) * ln) * S)
            hot_c = rng.choice([(1.0, 0.95, 0.7), (1.0, 0.78, 0.25), (1.0, 0.55, 0.12)])
            grad = cairo.LinearGradient(*r0, *r1)
            grad.add_color_stop_rgba(0, *hot_c, rng.uniform(0.7, 1.0))
            grad.add_color_stop_rgba(1, *hot_c, 0)
            c.set_source(grad); c.set_line_width(rng.uniform(0.5, 1.2) * S); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(*r0); c.line_to(*r1); c.stroke()
        for _ in range(int(10 + th * 0.4)):
            y = cy + rng.gauss(0, th * 0.45)
            x = tip / S + rng.uniform(-th * 0.6, th * 0.15)
            if x < -2 or x > W + 2:
                continue
            c.new_path(); c.arc(x * S, (y - abs(rng.gauss(0, th * 0.25))) * S, rng.uniform(0.35, 1.1) * S, 0, 2 * math.pi)
            c.set_source_rgba(*rng.choice([(1.0, 0.9, 0.55), (1.0, 0.6, 0.15), (1.0, 0.35, 0.08)]), rng.uniform(0.6, 1.0)); c.fill()
        buf = np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)
        sparks = buf[..., [2, 1, 0, 3]].astype(np.float32) / 255.0
        # embers: orange specks in the fresh ash
        er = np.random.default_rng(h + W)
        spk = (er.random((Hs, Ws)) > 0.985).astype(np.float32) * emb * ash[..., 3] * 2.0
        spk = np.clip(spk, 0, 1)[..., None]
        embers = np.concatenate([spk * np.array([1.0, 0.55, 0.12], np.float32), spk], axis=2)

        img = np.zeros((Hs, Ws, 4), np.float32)
        img = over(img, accent)
        img = over(img, glow)
        img = over(img, fz_img)
        img = over(img, embers)
        img = over(img, sparks)

        # words
        items = words(name, sp, h)
        m_txt = text_mask(W, H, items)
        shadow = m_txt.filter(ImageFilter.GaussianBlur(4 * S))
        sh = np.asarray(shadow).astype(np.float32)[..., None] / 255.0 * 0.6
        sh = np.roll(sh, 2 * S, axis=0)
        img = over(img, np.concatenate([np.zeros_like(sh).repeat(3, 2), sh], axis=2))
        t = np.asarray(m_txt).astype(np.float32)[..., None] / 255.0
        img = over(img, np.concatenate([t.repeat(3, 2), t], axis=2))

        # crop the inset, feather the edge, straight alpha
        k = INSET * S
        img = img[k:Hs - k, k:Ws - k]
        hh, ww = img.shape[:2]
        f = FEATHER * S
        ramp = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / f, 0, 1)
        fe = np.outer(ramp(hh), np.ones(ww)) * np.outer(np.ones(hh), ramp(ww))
        fe = (fe * fe * (3 - 2 * fe)).astype(np.float32)[..., None]
        img = img * fe
        a = img[..., 3:4]
        rgb = np.where(a > 1e-4, img[..., :3] / np.maximum(a, 1e-4), 0)
        outp = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], axis=2)
        Image.fromarray((outp * 255 + 0.5).astype(np.uint8), "RGBA").save(f"{OUT}/{name}-{h}.png")
        print(name, h, flush=True)


def words(name, sp, h):
    short, long = LINES[h]
    out = []
    L = sp["label"]
    out.append((L["text"], BOLD, L["pt"], L["x"], L["y"], L["track"], 1.0, "la"))
    P = sp["punch"]
    text = short if P.get("short") else long
    pt, lines = fit_lines(text, BLACK, P["pt"], P["w"], P["lines"])
    for i, line in enumerate(lines):
        out.append((line, BLACK, pt, P["x"], P["y"] + i * pt * 0.98, 0, 1.0, "la"))
    if "marks" in sp:
        M = sp["marks"]
        x0, x1 = sp["fuse"]["x0"], sp["fuse"]["x1"]
        for hr, lab in [(0, "12 AM"), (6, "6 AM"), (12, "NOON"), (18, "6 PM"), (24, "12 AM")]:
            x = x0 + (x1 - x0) * hr / 24
            anchor = "la" if hr == 0 else "ra" if hr == 24 else "ma"
            out.append((lab, BOLD, M["pt"], x, M["y"], 0.6, 0.72, anchor))
    for key in ("hourLabel", "goneLabel", "weekLabel"):
        if key in sp:
            T = sp[key]
            out.append((T["text"], BOLD, T["pt"], T["x"], T["y"], T["track"], 1.0, "la"))
    if "gone" in sp:
        G = sp["gone"]
        out.append((f"{h * 3600:,}", BLACK, G["pt"], G["x"], G["y"], 0, 1.0, "la"))
    if "week" in sp:
        Wk = sp["week"]
        cw = Wk["w"] / 7
        for i, dname in enumerate("MTWTFSS"):
            out.append((dname, BOLD, Wk["pt"], Wk["x"] + cw * (i + 0.5), Wk["y"], 0, 0.72, "ma"))
    return out


for name in (ARGS or list(SPEC)):
    family(name)
