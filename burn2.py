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
SPEC = json.load(open("/home/claude/paint/burn-spec2.json"))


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


def label_width(L):
    f = font(BLACK, 100)
    return (sum(f.getlength(c) for c in L["text"]) / S / 100 + L["trackEm"] * (len(L["text"]) - 1)) * L["pt"]


def words(sp):
    """(text, font, size pt, x pt, baseline pt, tracking pt, alpha, anchor) for each word in the picture.
    The 3 words of the lockup share 1 left edge and 1 type (Barlow Condensed Black). In the tall sizes
    HUSTLE. is set exactly as wide as OPPORTUNITIES LEFT, so the two bracket the countdown."""
    L = sp["label"]
    out = [(L["text"], BLACK, L["pt"], L["x"], L["base"], L["trackEm"] * L["pt"], 1.0, "ls")]
    if "tag" in sp:
        T = sp["tag"]
        pt = T.get("pt")
        if T.get("match"):
            f = font(BLACK, 100)
            pt = label_width(L) / (f.getlength(T["text"]) / S / 100)
        out.append((T["text"], BLACK, pt, T["x"], T["base"], 0, 1.0, T["anchor"]))
    if "marks" in sp:
        M = sp["marks"]
        x0, x1 = sp["fuse"]["x0"], sp["fuse"]["x1"]
        for hr, lab in [(0, "12 AM"), (6, "6 AM"), (12, "NOON"), (18, "6 PM"), (24, "12 AM")]:
            x = x0 + (x1 - x0) * hr / 24
            out.append((lab, BOLD, M["pt"], x, M["base"], 0.6, 0.7, "ls" if hr == 0 else "rs" if hr == 24 else "ms"))
    return out


def text_mask(W, H, items):
    m = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(m)
    for txt, path, pt, x, y, track, a, anchor in items:
        f = font(path, pt)
        fill = int(255 * a)
        widths = [f.getlength(c) + track * S for c in txt]
        total = sum(widths) - track * S
        X = x * S - (total if anchor[0] == "r" else total / 2 if anchor[0] == "m" else 0)
        for c, w in zip(txt, widths):
            d.text((X, y * S), c, font=f, fill=fill, anchor="ls")
            X += w
    return m


def blur(a, r):
    """Gaussian blur of a float array (H, W) or (H, W, 4) in 0..1, radius r px."""
    if a.ndim == 2:
        return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0
    return np.stack([blur(a[..., i], r) for i in range(a.shape[2])], axis=2)


def surface_rgba(surf, Hs, Ws):
    return np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255.0


def flame_path(c, bx, by, hg, wb, lean, sc):
    """1 tongue of flame: a round foot on the fuse, an S-curved body, a sharp tip that leans."""
    h, w, ln = hg * sc, wb * sc, lean * sc
    tx, ty = bx + ln, by - h
    c.move_to((bx - w / 2) * S, by * S)
    c.curve_to((bx - w * 0.72) * S, (by - h * 0.38) * S, (tx - w * 0.30 - ln * 0.35) * S, (by - h * 0.72) * S, tx * S, ty * S)
    c.curve_to((tx + w * 0.18 - ln * 0.2) * S, (by - h * 0.62) * S, (bx + w * 0.78) * S, (by - h * 0.32) * S, (bx + w / 2) * S, by * S)
    c.curve_to((bx + w / 2) * S, (by + w * 0.55) * S, (bx - w / 2) * S, (by + w * 0.55) * S, (bx - w / 2) * S, by * S)
    c.close_path()


HEAT = np.array([   # heat -> (r, g, b, alpha), from the cool ragged edge to the white heart
    [0.00, 0.30, 0.02, 0.00, 0.00],
    [0.18, 0.55, 0.04, 0.01, 0.55],
    [0.34, 0.90, 0.16, 0.02, 0.85],
    [0.50, 1.00, 0.42, 0.04, 0.95],
    [0.66, 1.00, 0.66, 0.14, 1.00],
    [0.82, 1.00, 0.86, 0.42, 1.00],
    [1.00, 1.00, 0.98, 0.88, 1.00]], np.float32)


def noise(h, w, cells, rng):
    """fBm value noise in 0..1, stretched upward so it reads as rising flame."""
    tot, amp, norm = 0.0, 1.0, 0.0
    cx, cy = cells
    for o in range(5):
        g = rng.random((cy * 2 ** o + 2, cx * 2 ** o + 2)).astype(np.float32)
        tot = tot + np.asarray(Image.fromarray(g, "F").resize((w, h), Image.BICUBIC)) * amp
        norm += amp; amp *= 0.55
    n = tot / norm
    lo, hi = np.percentile(n, 2), np.percentile(n, 98)
    return np.clip((n - lo) / (hi - lo), 0, 1)


def fire(Tx, cy, th, ceil_y, k, night, h, W, Hs, Ws):
    out = np.zeros((Hs, Ws, 4), np.float32)
    rng = np.random.default_rng(h * 977 + W)
    Hf = (cy - ceil_y) / th                      # flame height in fuse widths
    xa, xb = int(max(0, (Tx - 1.6 * th) * S)), int(min(Ws, (Tx + 1.0 * th) * S))
    ya, yb = int(max(0, (ceil_y - 0.1 * th) * S)), int(min(Hs, (cy + 1.0 * th) * S))
    if xb - xa < 4 or yb - ya < 4:
        return out
    X = (np.arange(xa, xb, dtype=np.float32)[None, :] / S - Tx) / th
    Y = (cy + 0.22 * th - np.arange(ya, yb, dtype=np.float32)[:, None] / S) / th
    u, v = np.broadcast_arrays(X, Y)
    rel = np.clip(v / Hf, 0, 1)
    lean = -0.30 * Hf * rel ** 1.6                   # the column bends back over the ash
    wv = 0.50 * (1 - rel) ** 0.5 + 0.05
    shape = np.exp(-((u - lean) / wv) ** 2) * smooth(-0.55, -0.15, v)
    n1 = noise(yb - ya, xb - xa, (int(6 * (xb - xa) / (S * th)) + 3, int(2.5 * (yb - ya) / (S * th)) + 2), rng)
    n2 = noise(yb - ya, xb - xa, (int(14 * (xb - xa) / (S * th)) + 3, int(5 * (yb - ya) / (S * th)) + 2), rng)
    n3 = noise(yb - ya, xb - xa, (int(28 * (xb - xa) / (S * th)) + 3, int(10 * (yb - ya) / (S * th)) + 2), rng)
    turb = 0.5 * n1 + 0.32 * n2 + 0.18 * n3
    # heat: strong low and in the core, torn into tongues and loose wisps higher up
    heat = shape * (0.45 + 1.05 * turb) * (1.15 - 0.2 * rel) - rel ** 1.3 * (1.0 - turb) * 0.62
    heat = np.clip(heat * (0.78 + 0.2 * k), 0, 1) * (1 - smooth(0.92, 1.0, rel))
    ramp = HEAT.copy()
    ramp[1:4, 2] *= 1 - 0.7 * night                 # the last hours burn redder
    ramp[1:4, 1] = np.minimum(1, ramp[1:4, 1] + 0.1 * night)
    cols = [np.interp(heat, ramp[:, 0], ramp[:, i]) for i in range(1, 5)]
    a = cols[3]
    out[ya:yb, xa:xb] = np.stack([cols[0] * a, cols[1] * a, cols[2] * a, a], axis=2)
    return blur(out, max(0.8, th * 0.006 * S))


# ---------------------------------------------------------------- one family
def family(name):
    sp = SPEC[name]
    W, H = sp["W"], sp["H"]
    fz = sp["fuse"]
    cy, th = fz["y"], fz["thick"]
    x0, x1 = fz["x0"], fz["x1"]
    ceil0 = cy - th * fz["flame"]        # flames stay under the words
    pts = [(-0.12 * W, cy + th * 0.06), (0.22 * W, cy - th * 0.08), (0.52 * W, cy + th * 0.05), (0.80 * W, cy - th * 0.06), (1.12 * W, cy + th * 0.04)]
    core = [(x, y - th * 0.05) for x, y in pts]

    def fuse(colors, alpha):
        def p(ctx):
            rng = random.Random(4242 + W + H)
            stroke(ctx, colors[0], pts, th, rng, even=True, alpha=alpha)
            stroke(ctx, colors[1], core, th * 0.16, rng, even=True, alpha=alpha * 0.45)
        return p

    vivid = layer(W, H, fuse((FIRE, FLAME), 1.0))
    ash = layer(W, H, fuse((ASH, CINDER), 0.55))

    Hs, Ws = H * S, W * S
    X = np.arange(Ws, dtype=np.float32)[None, :].repeat(Hs, 0)
    Y = np.arange(Hs, dtype=np.float32)[:, None].repeat(Ws, 1)
    band = smooth(th * 0.75 * S, th * 0.45 * S, np.abs(Y - cy * S))

    # the words, the same each hour: pure white, with a tight dark halo and a soft drop shadow so they hold over fire
    t = np.asarray(text_mask(W, H, words(sp))).astype(np.float32) / 255.0
    halo = np.clip(blur(t, 1.8 * S) * 2.0, 0, 0.88)
    drop = np.roll(blur(t, 5 * S), 2 * S, axis=0) * 0.55
    shade_a = np.maximum(halo, drop)[..., None]
    shade_l = np.concatenate([np.zeros_like(shade_a).repeat(3, 2), shade_a], axis=2)
    text_l = np.concatenate([t[..., None].repeat(3, 2), t[..., None]], axis=2)

    for h in HOURS:
        rng = random.Random(h * 31 + W)
        k = 0.8 + 0.45 * h / 23                     # the fire grows as the day runs out
        night = min(1.0, max(0.0, (h - 18) / 5))   # and turns blood red in the last hours
        tip = (x0 + (x1 - x0) * h / 24) * S
        Tx = tip / S
        ceil_y = ceil0
        if "open" in fz:   # past the end of HUSTLE. the fire has room to climb toward the countdown
            ceil_y = ceil0 + (fz["open"]["ceil"] - ceil0) * float(smooth(fz["open"]["x"], fz["open"]["x"] + 0.5 * th, Tx - 0.4 * th))
        above = smooth((ceil_y - th * 0.45) * S, (ceil_y + th * 0.02) * S, Y)[..., None]   # sparks and smoke fade out above the flames
        ph = rng.random() * 6
        b = tip + S * (2.2 * np.sin(Y / S * 0.21 + ph) + 1.2 * np.sin(Y / S * 0.57 + ph * 2) + 0.8 * np.sin(Y / S * 1.3 + ph * 3))
        d = (X - b) / S
        m = smooth(-1.2, 1.2, d)[..., None]

        # what is left: vivid, red at night, white hot just ahead of the edge
        v = vivid.copy()
        if night:
            v[..., :3] = v[..., :3] * (1 - 0.55 * night) + v[..., 3:4] * np.array([0.95, 0.07, 0.10], np.float32) * 0.55 * night
        heat = np.exp(-np.maximum(d, 0) / (th * 0.13))[..., None] * 0.85
        v[..., :3] += (v[..., 3:4] * np.array([1.0, 0.94, 0.72], np.float32) - v[..., :3]) * heat
        # what is gone: black char near the edge, grey ash further back
        charK = smooth(-th * 1.6, -0.5, d)[..., None]
        a_ = ash * (1 + 0.9 * charK)
        a_[..., 3:4] = np.minimum(a_[..., 3:4], 1.0)
        a_[..., :3] = np.minimum(a_[..., :3], a_[..., 3:4]) * (1 - 0.8 * charK)
        fz_img = a_ * (1 - m) + v * m
        # live cracks in the char
        er = np.random.default_rng(h * 7 + W)
        spk = (er.random((Hs, Ws)) > 0.968).astype(np.float32) * charK[..., 0] * (1 - m[..., 0]) * ash[..., 3] * 2.0
        spk = np.clip(blur(np.clip(spk, 0, 1), 0.6 * S) * 2.2, 0, 1)[..., None]
        embers = np.concatenate([spk * np.array([1.0, 0.42, 0.06], np.float32), spk], axis=2)

        # bloom: the whole tip lights the dark around it
        r2 = ((X - tip) ** 2 + (Y - cy * S) ** 2) / (th * S) ** 2
        R = 1.15 * k
        ba = np.clip(0.7 * np.exp(-r2 / (R * R)) * (0.65 + 0.3 * k), 0, 0.85)[..., None]
        bcol = np.array([1.0, 0.36 - 0.24 * night, 0.06], np.float32)
        bloom = np.concatenate([bcol * ba, ba], axis=2)
        ga = np.clip(blur(np.exp(-(d / 6.0) ** 2) * band, th * 0.22 * S) * 1.25, 0, 0.9)[..., None]
        edge_glow = np.concatenate([ga * np.array([1.0, 0.42 - 0.25 * night, 0.06], np.float32), ga], axis=2)

        # fire: a turbulent column of flame out of the burning end, leaning back over what has burnt,
        # coloured by heat from deep red at its ragged edges to white in its heart
        flame = fire(Tx, cy, th, ceil_y, k, night, h, W, Hs, Ws)
        flame_glow = blur(flame, th * 0.16 * S) * np.float32(0.9)
        # the fire also lights the place where the fuse burns
        c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1))
        # the fireball at the heart
        fa = np.clip(np.exp(-r2 / (0.30 * k) ** 2 * 1.4) * 0.9, 0, 0.9).astype(np.float32)[..., None]
        fcol = np.stack([np.ones_like(r2), 0.70 + 0.30 * np.exp(-r2 * 6), 0.30 + 0.68 * np.exp(-r2 * 10)], axis=2).astype(np.float32)
        flash = np.concatenate([fcol * fa, fa], axis=2)

        # smoke: pale wisps that climb out of the flames and drift back
        fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, Ws, Hs)
        c = cairo.Context(fl); c.set_antialias(cairo.ANTIALIAS_BEST)
        for _ in range(6):
            x = Tx - rng.uniform(0.1, 1.0) * th
            y = ceil_y + th * rng.uniform(0.0, 0.3)
            c.new_path(); c.move_to(x * S, y * S)
            c.curve_to((x - th * 0.25) * S, (y - th * 0.15) * S, (x + th * 0.1) * S, (y - th * 0.3) * S, (x - th * rng.uniform(0.3, 0.7)) * S, (y - th * rng.uniform(0.35, 0.55)) * S)
            c.set_source_rgba(0.86, 0.87, 0.93, rng.uniform(0.08, 0.14)); c.set_line_width(rng.uniform(0.14, 0.26) * th * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        smoke = blur(surface_rgba(fl, Hs, Ws), th * 0.12 * S) * above

        # sparks: a fountain out of the tip, hot white to deep orange, each with a glow
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        for _ in range(int((14 + th * 0.22) * k)):   # sparks spat out of the burning end: short hot streaks
            ang = math.radians(rng.uniform(-170, -10))
            r0 = rng.uniform(0.05, 0.35) * th
            ln = rng.uniform(0.06, 0.18) * th * (0.8 + 0.3 * k)
            y0 = cy - 0.1 * th + math.sin(ang) * r0
            x0_ = Tx + math.cos(ang) * r0
            x1_, y1_ = x0_ + math.cos(ang) * ln, y0 + math.sin(ang) * ln
            if y1_ < ceil_y:
                continue
            hot_c = rng.choice([(1.0, 0.98, 0.88), (1.0, 0.90, 0.5), (1.0, 0.70, 0.2)])
            grad = cairo.LinearGradient(x0_ * S, y0 * S, x1_ * S, y1_ * S)
            grad.add_color_stop_rgba(0, *hot_c, 0)
            grad.add_color_stop_rgba(1, *hot_c, 1)
            c.new_path(); c.move_to(x0_ * S, y0 * S); c.line_to(x1_ * S, y1_ * S)
            c.set_source(grad); c.set_line_width(rng.uniform(0.6, 1.3) * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.new_path(); c.arc(x1_ * S, y1_ * S, rng.uniform(0.6, 1.2) * S, 0, 2 * math.pi)
            c.set_source_rgba(1.0, 0.97, 0.85, 1.0); c.fill()
        for _ in range(int((30 + th * 0.9) * k)):   # embers riding the updraft
            q = rng.random() ** 0.8
            y = cy - q * (cy - ceil_y) * 1.05 + th * 0.1
            x = Tx - 0.3 * (cy - ceil_y) * q ** 1.6 + rng.gauss(0, 0.22 + 0.25 * q) * th
            ln = rng.uniform(1.0, 3.5)
            col = rng.choice([(1.0, 0.95, 0.7), (1.0, 0.75, 0.3), (1.0, 0.5, 0.12), (1.0, 0.32, 0.06)])
            al = rng.uniform(0.6, 1.0)
            g = cairo.LinearGradient(x * S, y * S, (x + ln * 0.3) * S, (y + ln) * S)
            g.add_color_stop_rgba(0, *col, al); g.add_color_stop_rgba(1, *col, 0)
            c.new_path(); c.move_to(x * S, y * S); c.line_to((x + ln * 0.3) * S, (y + ln) * S)
            c.set_source(g); c.set_line_width(rng.uniform(0.4, 0.9) * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.new_path(); c.arc(x * S, y * S, rng.uniform(0.35, 0.85) * S, 0, 2 * math.pi)
            c.set_source_rgba(*col, al); c.fill()
        sparks = surface_rgba(fl, Hs, Ws) * above
        spark_glow = blur(sparks, 2.2 * S) * np.float32(0.9)
        spark_glow[..., :3] = spark_glow[..., 3:4] * np.array([1.0, 0.5, 0.1], np.float32)

        img = np.zeros((Hs, Ws, 4), np.float32)
        for lay in (bloom, edge_glow, smoke, fz_img, embers, flame_glow, flame, flash, spark_glow, sparks, shade_l, text_l):
            img = over(img, np.clip(lay, 0, 1))

        k_ = INSET * S
        img = img[k_:Hs - k_, k_:Ws - k_]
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


for name in (ARGS or list(SPEC)):
    family(name)
