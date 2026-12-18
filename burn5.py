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
SPEC = json.load(open("/home/claude/char/burn-spec.json"))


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


FLECKS = [True]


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
    if not even and FLECKS[0]:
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
# The burnt part of the fuse: the same brush stroke, burnt through. Added to burn.py.
#  1 shrinks toward its centre line, the older the more        2 black char right behind the edge
#  3 red smoulder under the fresh char                          4 alligator cracks across the char
#  5 cracks that glow red-orange near the edge, cold further back   6 ragged, eaten edges
#  7 holes where it has crumbled                                 8 breaks: dead ash falls apart in pieces
#  9 dead ash pales to grey, thin and powdery, at the old end   10 soot scorched around it
# 11 white calcined ash specks                                  12 blisters and pits in the char
# 13 flakes of ash that drop away, some still glowing           14 crumbs of ash heaped under it
# 15 dying embers left in the old cracks                        16 last threads of smoke from the cold ash


def noise1(n, cell, rng):
    """1D value noise in 0..1 along n px, one random value every `cell` px, smoothly joined."""
    k = n // cell + 3
    v = rng.random(k)
    x = np.arange(n) / cell
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return v[i] * (1 - f) + v[i + 1] * f


def noise2(h, w, cell, rng):
    g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    n = np.asarray(Image.fromarray(g, "F").resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC))[cell:cell + h, cell:cell + w]
    lo, hi = np.percentile(n, 1), np.percentile(n, 99)
    return np.clip((n - lo) / (hi - lo), 0, 1)


def gblur(a, r):
    if a.ndim == 2:
        return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0
    return np.stack([gblur(a[..., i], r) for i in range(a.shape[2])], axis=2)


def burnt(ash, d, X, Y, cy, th, W, H, h, Tx, x0):
    Hs, Ws = ash.shape[:2]
    rng = np.random.default_rng(h * 101 + W)
    pr = random.Random(h * 211 + W)
    back = np.maximum(-d, 0)                                  # pt behind the burning edge
    age = smooth(0, 3.4 * th, back)                           # 0 fresh char .. 1 long-dead ash
    near = 1 - smooth(0.0, 1.3 * th, back)                    # the hot crust right behind the edge
    gone = (1 - smooth(-1.2, 1.2, d))                         # 1 where it has burnt

    # 1 shrink toward the centre line
    # and the oldest burn is eaten away from both sides: the trail tapers toward the start of the day
    span = max(th * 1.5, Tx - x0)
    frac = np.clip((back - 1.2 * th) / (span - 1.2 * th), 0, 1)
    s = (1 - 0.15 * smooth(0, 1.4 * th, back)) * (1 - 0.52 * frac ** 1.15)
    rows = np.clip(np.round(cy * S + (Y - cy * S) / s), 0, Hs - 1).astype(np.int64)
    a = np.take_along_axis(ash, rows[..., None].repeat(4, 2), axis=0)
    al = a[..., 3]
    lum = np.where(al > 1e-3, a[..., :3].mean(2) / np.maximum(al, 1e-3), 0)
    t = np.clip((lum - 0.26) / 0.36, 0, 1)                    # the brush streaks, kept
    # 2 char, 9 dead ash: black at the edge, charcoal, then pale grey powder at the old end
    char = np.array([0.050, 0.040, 0.045], np.float32)
    coal = np.array([0.17, 0.165, 0.18], np.float32)
    dead = np.array([0.52, 0.53, 0.58], np.float32)
    k1 = smooth(0.05, 0.45, age)[..., None]
    k2 = smooth(0.45, 1.0, age)[..., None]
    col = (char * (1 - k1) + coal * k1) * (1 - k2) + dead * k2
    col = col * (0.62 + 0.75 * t[..., None])
    # 3 red smoulder in the fresh char
    col = col + np.array([0.62, 0.12, 0.02], np.float32) * (near ** 2.4 * (0.35 + 0.65 * (1 - t)))[..., None]
    alpha = np.clip(al * 2.1, 0, 1) * (0.97 - 0.38 * age)
    # 6 ragged edges, eaten more the older it is
    rel = (Y / S - cy) / (th * 0.5 * s)
    ntop = noise1(Ws, int(2.5 * S), rng) * 0.6 + noise1(Ws, int(7 * S), rng) * 0.4
    nbot = noise1(Ws, int(2.5 * S), rng) * 0.6 + noise1(Ws, int(7 * S), rng) * 0.4
    er = (0.06 + 0.42 * age) * np.where(rel < 0, ntop[None, :], nbot[None, :])
    alpha = alpha * (1 - smooth(0.98 - er - 0.07, 0.98 - er, np.abs(rel)))
    # 7 holes where it has crumbled
    n2 = noise2(Hs, Ws, max(3, int(th * 0.034 * S)), rng) * 0.65 + noise2(Hs, Ws, max(2, int(th * 0.013 * S)), rng) * 0.35
    hole = 1 - 0.28 * age ** 1.3
    alpha = alpha * (1 - smooth(hole - 0.05, hole, n2))

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Ws, Hs)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)

    def grab():
        g = np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255.0
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        return g

    def jag(x, ya, yb, amp, step):
        pts, y = [], ya
        while y < yb:
            pts.append((x + pr.uniform(-amp, amp), y)); y += step * pr.uniform(0.6, 1.4)
        pts.append((x + pr.uniform(-amp, amp), yb))
        return pts

    def poly(pts):
        c.new_path(); c.move_to(pts[0][0] * S, pts[0][1] * S)
        for p in pts[1:]:
            c.line_to(p[0] * S, p[1] * S)

    left = -0.12 * W
    # 8 breaks: the dead ash comes apart in pieces
    x = Tx - 1.3 * th
    while x > left:
        ag = min(1.0, (Tx - x) / (3.4 * th))
        poly(jag(x, cy - th * 0.7, cy + th * 0.7, 1.6, 3.0))
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width((0.5 + 2.2 * ag * pr.uniform(0.5, 1.2)) * S); c.stroke()
        x -= th * pr.uniform(0.7, 1.4) * (1.25 - 0.4 * ag)
    gap = grab()[..., 3]
    alpha = alpha * (1 - gap)

    # 4 alligator cracks: across the char, joined by short cracks along the fibre
    x = Tx - pr.uniform(1.5, 3.5)
    while x > Tx - 2.8 * th and x > left:
        ya_ = cy + th * pr.uniform(-0.6, -0.1); yb_ = cy + th * pr.uniform(0.05, 0.6)
        pts = jag(x, ya_, yb_, 2.2, 1.8)
        sk = pr.uniform(-0.25, 0.25)
        pts = [(px + (py - cy) * sk, py) for px, py in pts]
        poly(pts)
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width(pr.uniform(0.4, 0.9) * S); c.stroke()
        if pr.random() < 0.5:   # a branch
            j = pr.randrange(len(pts))
            bx, by = pts[j]
            poly([(bx, by), (bx - pr.uniform(1.5, 4), by + pr.uniform(-3, 3)), (bx - pr.uniform(4, 8), by + pr.uniform(-5, 5))])
            c.set_line_width(pr.uniform(0.3, 0.6) * S); c.stroke()
        for _ in range(pr.randint(1, 3)):
            y = cy + pr.uniform(-0.42, 0.42) * th
            ln = pr.uniform(0.12, 0.32) * th
            poly([(x, y), (x - ln * 0.5, y + pr.uniform(-1.2, 1.2)), (x - ln, y + pr.uniform(-1.6, 1.6))])
            c.set_line_width(pr.uniform(0.35, 0.75) * S); c.stroke()
        x -= th * pr.uniform(0.10, 0.34)
    crack = grab()[..., 3] * gone * smooth(0.98, 0.7, np.abs(rel))

    # 12 blisters and pits in the char; 11 white calcined specks; 15 dying embers in old cracks
    for _ in range(int(th * 0.9)):
        xx = Tx - pr.uniform(0.1, 2.2) * th
        yy = cy + pr.uniform(-0.4, 0.4) * th * 0.85
        r = pr.uniform(0.4, 1.3)
        c.new_path(); c.arc(xx * S, yy * S, r * S, 0, 2 * math.pi); c.set_source_rgba(0.0, 0.0, 0.0, 0.85); c.fill()
        c.new_path(); c.arc(xx * S, (yy + r * 0.45) * S, r * 0.55 * S, 0.2 * math.pi, 0.8 * math.pi); c.set_source_rgba(0.62, 0.6, 0.62, 0.55); c.set_line_width(0.35 * S); c.stroke()
    pits = grab()
    for _ in range(int(th * 2.2)):
        xx = pr.uniform(left, Tx - 0.6 * th)
        yy = cy + pr.uniform(-0.45, 0.45) * th * 0.85
        c.new_path(); c.arc(xx * S, yy * S, pr.uniform(0.25, 0.7) * S, 0, 2 * math.pi)
        c.set_source_rgba(0.88, 0.89, 0.92, pr.uniform(0.4, 0.85)); c.fill()
    specks = grab()
    for _ in range(int(th * 0.25)):
        xx = Tx - pr.uniform(1.2, 3.6) * th
        yy = cy + pr.uniform(-0.35, 0.35) * th
        c.new_path(); c.arc(xx * S, yy * S, pr.uniform(0.3, 0.6) * S, 0, 2 * math.pi)
        c.set_source_rgba(1.0, 0.42, 0.08, pr.uniform(0.6, 0.95)); c.fill()
    dying = grab()

    # 13 flakes that drop away (glowing near the edge); 14 crumbs heaped under the old ash
    for _ in range(int(th * 0.55)):
        q = pr.random() ** 1.6
        xx = Tx - (0.1 + q * 3.0) * th + pr.uniform(-2, 2)
        yy = cy + th * (0.32 + pr.uniform(0.0, 0.55) + 0.25 * pr.random() * (1 - q))
        rr = pr.uniform(0.6, 2.2)
        n = pr.randint(3, 5)
        ang0 = pr.uniform(0, 6.28)
        c.new_path()
        for j in range(n):
            an = ang0 + j * 6.28 / n + pr.uniform(-0.4, 0.4)
            rj = rr * pr.uniform(0.55, 1.0)
            (c.move_to if j == 0 else c.line_to)((xx + math.cos(an) * rj) * S, (yy + math.sin(an) * rj * 0.7) * S)
        c.close_path()
        if q < 0.18:
            c.set_source_rgba(1.0, 0.45, 0.08, 0.9)
        elif q < 0.5:
            c.set_source_rgba(0.10, 0.09, 0.10, 0.9)
        else:
            c.set_source_rgba(0.62, 0.63, 0.68, pr.uniform(0.5, 0.85))
        c.fill()
    for _ in range(int(th * 0.9)):
        xx = pr.uniform(left, Tx - 1.0 * th)
        ag = min(1.0, (Tx - xx) / (3.4 * th))
        if pr.random() > 0.3 + 0.7 * ag:
            continue
        yy = cy + th * 0.5 * (1 - 0.17) + abs(pr.gauss(0, 0.06 * th)) + pr.gauss(0, 0.03 * th)
        c.new_path(); c.arc(xx * S, yy * S, pr.uniform(0.3, 0.9) * S, 0, 2 * math.pi)
        c.set_source_rgba(0.56, 0.57, 0.62, pr.uniform(0.35, 0.75)); c.fill()
    flakes = grab()
    # 16 last threads of smoke from the cold ash
    for _ in range(3):
        xx = pr.uniform(max(left, Tx - 4.5 * th), Tx - 1.2 * th)
        yy = cy - th * 0.35
        c.new_path(); c.move_to(xx * S, yy * S)
        c.curve_to((xx - th * 0.1) * S, (yy - th * 0.25) * S, (xx + th * 0.12) * S, (yy - th * 0.4) * S, (xx - th * 0.05) * S, (yy - th * 0.62) * S)
        c.set_source_rgba(0.8, 0.81, 0.86, 0.06); c.set_line_width(th * 0.07 * S); c.stroke()
    threads = gblur(grab(), th * 0.05 * S)

    alpha = alpha * gone
    body = np.concatenate([col * alpha[..., None], alpha[..., None]], axis=2)
    on = alpha[..., None]
    # cracks: black in the char, glowing red-orange near the edge
    ck = (crack * alpha)[..., None]
    dark = np.concatenate([np.zeros_like(ck).repeat(3, 2), ck * 0.9], axis=2)
    hot = (ck[..., 0] * (near ** 1.3) * 0.98)[..., None]
    hotc = np.concatenate([hot * np.array([1.0, 0.45, 0.08], np.float32), hot], axis=2)
    hg = np.clip(gblur(hot[..., 0], 1.6 * S) * 1.5, 0, 0.8)[..., None]
    hglow = np.concatenate([hg * np.array([1.0, 0.22, 0.04], np.float32), hg], axis=2)
    pits = pits * on * (1 - smooth(0.4, 0.8, age))[..., None]
    specks = specks * on * smooth(0.25, 0.8, age)[..., None]
    dying = dying * on * (1 - gap[..., None])
    # 10 soot scorched around the burnt part; 3 smoulder glowing up through it
    sa = np.clip(gblur(np.roll(alpha, -int(2 * S), axis=0), th * 0.10 * S) * 0.55, 0, 0.5)[..., None]
    soot = np.concatenate([sa * np.array([0.03, 0.02, 0.02], np.float32), sa], axis=2)
    ma = np.clip(gblur(alpha * near ** 1.5, th * 0.12 * S) * 0.7, 0, 0.6)[..., None]
    smoulder = np.concatenate([ma * np.array([0.95, 0.20, 0.04], np.float32), ma], axis=2)
    under = [soot, smoulder]
    top = [dark, hglow, hotc, pits, specks, dying, flakes, threads]
    return body, under, top


# The burning edge, painted. Added to burn4.py.
#  1 a molten front: a jagged white-gold line where the fuse turns to ash
#  2 a wall of flame painted in brush flicks along the whole edge, curling back over the ash
#  3 flames in 4 coats: crimson at the back, orange, gold, white-hot at the root
#  4 the fuse's own strands glow white-gold for a few points ahead of the edge
#  5 a scorched band creeping ahead of the edge, darker streaks running into the fresh paint
#  6 frayed strands that stick out over the ash, each burning at its tip
#  7 a painted bloom: broad soft washes of orange light behind the edge
#  8 a white-hot core: a cluster of short dabs at the hottest point
#  9 warm light spilling onto the grey ash beside the edge
# 10 sparks painted as tapered flicks with comet tails, in 3 sizes
# 11 bright spark heads, the biggest with a 4-point glint
# 12 a few sparks that fall and drip below the fuse
# 13 large embers drifting up and back, each in its own soft glow
# 14 smoke in pale brush wisps that rise and curl back over the ash
# 15 heat shimmer: faint gold flecks hanging in the air above the flames
# 16 the fire grows a little through the day

CRIMSON, GOLD, WHITEHOT, SMOKE = (0.80, 0.10, 0.06), (1.00, 0.80, 0.20), (1.00, 0.97, 0.86), (0.70, 0.71, 0.78)
PARTNER.update({CRIMSON: (1.00, 0.30, 0.08), GOLD: (1.00, 0.95, 0.55), WHITEHOT: (1.00, 0.88, 0.55), SMOKE: (0.55, 0.56, 0.64)})


def flick(c, pts, w, rgb, a, rng):
    """A small tapered brush flick: 4 thin bristles that thin out to the tip, and a bright head."""
    curve = catmull(pts, 24)
    n = len(curve)
    for b in range(4):
        o = (b - 1.5) / 1.5 * w * 0.5
        c.new_path()
        for i, (x, y) in enumerate(curve):
            s = i / (n - 1)
            if i:
                dx, dy = curve[i][0] - curve[i - 1][0], curve[i][1] - curve[i - 1][1]
            else:
                dx, dy = curve[1][0] - curve[0][0], curve[1][1] - curve[0][1]
            L = math.hypot(dx, dy) or 1
            k = o * (s ** 0.8)
            (c.line_to if i else c.move_to)(x - dy / L * k, y + dx / L * k)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_width(max(0.35 * S, w * 0.45 * rng.uniform(0.6, 1.0)))
        g = cairo.LinearGradient(curve[0][0], curve[0][1], curve[-1][0], curve[-1][1])
        g.add_color_stop_rgba(0, *rgb, 0)
        g.add_color_stop_rgba(0.55, *rgb, a * rng.uniform(0.45, 0.8))
        g.add_color_stop_rgba(1, *rgb, a)
        c.set_source(g); c.stroke()


def edge_fire(name, W, H, cy, th, Tx, h, X, Y, d, band, ph=0.0):
    Hs, Ws = H * S, W * S
    pr = random.Random(h * 977 + W * 3)
    grow = 0.88 + 0.24 * h / 23                     # 16
    top = cy - th * 0.5
    sky = top - th * 0.62 * grow                     # flames reach about this high

    # 2, 3, 6, 1, 8: painted with the fuse's own brush, at S_DRAW
    def paint(ctx):
        rng = random.Random(h * 131 + W)
        # 6 frayed strands over the ash, burning at the tip
        for _ in range(int(5 + th * 0.06)):
            y = cy + rng.uniform(-0.4, 0.4) * th
            ln = rng.uniform(0.12, 0.35) * th
            p = [(Tx + 2, y), (Tx - ln * 0.5, y + rng.uniform(-2, 2)), (Tx - ln, y + rng.uniform(-3.5, 2))]
            stroke(ctx, FIRE, p, th * rng.uniform(0.025, 0.045), rng, even=False, alpha=0.9)
            ctx.new_path(); ctx.arc(p[-1][0] * S_DRAW, p[-1][1] * S_DRAW, rng.uniform(0.8, 1.5) * S_DRAW, 0, 2 * math.pi)
            ctx.set_source_rgba(1.0, 0.9, 0.55, 0.95); ctx.fill()
        # 2, 3 the wall of flame, in coats from the back to the root
        coats = [(CRIMSON, 1.0, 0.95, 0.11, 1.0), (FIRE, 0.82, 0.95, 0.09, 1.0), (GOLD, 0.58, 0.95, 0.055, 0.8)]
        FLECKS[0] = False
        for color, reach, al, wk, nk in coats:
            for _ in range(int((9 + th * 0.09) * nk)):
                y0 = cy + rng.uniform(-0.48, 0.45) * th
                x0 = Tx + rng.gauss(0.4, 1.4)
                hgt = (y0 - sky) * reach * rng.uniform(0.55, 1.0)
                lean = hgt * rng.uniform(0.25, 0.75)
                wv = rng.uniform(-0.12, 0.12) * th
                p = [(x0, y0), (x0 - lean * 0.15 + wv, y0 - hgt * 0.4), (x0 - lean * 0.55 - wv * 0.6, y0 - hgt * 0.75), (x0 - lean, y0 - hgt)]
                stroke(ctx, color, p, th * wk * rng.uniform(0.75, 1.25), rng, even=False, alpha=al)
    fire = layer(W, H, paint)

    # 7 the painted bloom: broad soft washes behind the edge
    def washes(ctx):
        rng = random.Random(h * 17 + W)
        for _ in range(5):
            y0 = cy + rng.uniform(-0.3, 0.3) * th
            p = [(Tx + th * 0.35, y0 + th * 0.2), (Tx - th * 0.1, y0 - th * 0.15), (Tx - th * 0.7, y0 - th * rng.uniform(0.3, 0.6))]
            stroke(ctx, FIRE, p, th * rng.uniform(0.7, 1.1), rng, even=False, alpha=0.35)
    wash = layer(W, H, washes)
    wash = np.stack([np.asarray(Image.fromarray((np.clip(wash[..., i], 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(th * 0.14 * S))) for i in range(4)], 2).astype(np.float32) / 255.0 * 0.9

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Ws, Hs)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)

    def grab():
        g = np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255.0
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        return g

    # 14 smoke: pale brush wisps rising from above the flames and curling back
    for _ in range(4):
        x0 = Tx - pr.uniform(0.1, 0.6) * th
        y0 = sky + th * pr.uniform(0.1, 0.35)
        pts = [(x0, y0), (x0 - th * 0.15, y0 - th * 0.18), (x0 + th * 0.05, y0 - th * 0.32), (x0 - th * pr.uniform(0.3, 0.55), y0 - th * pr.uniform(0.42, 0.6))]
        flick(c, [(x * S, y * S) for x, y in pts], th * pr.uniform(0.10, 0.16) * S, SMOKE, pr.uniform(0.10, 0.16), pr)
    smoke = grab()
    smoke = np.stack([np.asarray(Image.fromarray((np.clip(smoke[..., i], 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(th * 0.04 * S))) for i in range(4)], 2).astype(np.float32) / 255.0

    # 10, 11, 12 sparks as tapered flicks
    heads = []
    for i in range(int((16 + th * 0.4) * grow)):
        size = pr.choice([0.6, 0.6, 1.0, 1.0, 1.6])
        y = cy + pr.gauss(-0.05, 0.2) * th
        x = Tx + pr.gauss(0, 1.2)
        falling = pr.random() < 0.12
        if falling:
            ang = math.radians(pr.uniform(65, 115)); v = pr.uniform(0.2, 0.45) * th; gy = 0
        else:
            ang = math.radians(pr.choice([pr.uniform(-170, -100), pr.uniform(-80, -20), pr.uniform(-150, -40)]))
            v = pr.uniform(0.2, 0.7) * th * size ** 0.5 * grow
            gy = pr.uniform(0.2, 0.5) * v
        p0 = (x, y)
        p1 = (x + math.cos(ang) * v * 0.55, y + math.sin(ang) * v * 0.55)
        p2 = (x + math.cos(ang) * v, y + math.sin(ang) * v + gy)
        if p2[1] < sky - th * 0.15 and not falling:
            continue
        col = pr.choice([WHITEHOT, (1.0, 0.9, 0.5), GOLD, (1.0, 0.6, 0.15)])
        flick(c, [(q[0] * S, q[1] * S) for q in (p0, p1, p2)], size * 0.75 * S, col, pr.uniform(0.8, 1.0), pr)
        heads.append((p2, size, col))
    for (x, y), size, col in heads:
        r = size * pr.uniform(0.55, 0.9)
        c.new_path(); c.arc(x * S, y * S, r * S, 0, 2 * math.pi); c.set_source_rgba(1.0, 0.97, 0.88, 0.95); c.fill()
        if size >= 1.6:   # 11 a 4-point glint
            for ax, ay in ((1, 0), (0, 1)):
                g = cairo.LinearGradient((x - ax * 4) * S, (y - ay * 4) * S, (x + ax * 4) * S, (y + ay * 4) * S)
                g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0); g.add_color_stop_rgba(0.5, 1, 0.97, 0.88, 0.9); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
                c.new_path(); c.move_to((x - ax * 4) * S, (y - ay * 4) * S); c.line_to((x + ax * 4) * S, (y + ay * 4) * S)
                c.set_source(g); c.set_line_width(0.45 * S); c.stroke()
    sparks = grab()

    # 13 big embers drifting up and back, with a glow; 15 heat shimmer flecks
    for _ in range(int(6 + th * 0.08)):
        x = Tx - pr.uniform(-0.1, 0.9) * th
        y = sky + pr.uniform(-0.1, 0.9) * (cy - sky)
        c.new_path(); c.arc(x * S, y * S, pr.uniform(0.9, 1.6) * S, 0, 2 * math.pi)
        c.set_source_rgba(1.0, pr.uniform(0.45, 0.75), 0.12, pr.uniform(0.75, 1.0)); c.fill()
    emb = grab()
    eg = np.asarray(Image.fromarray((emb[..., 3] * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(2.2 * S))).astype(np.float32)[..., None] / 255.0 * 0.9
    ember_glow = np.concatenate([eg * np.array([1.0, 0.35, 0.05], np.float32), eg], 2)
    for _ in range(int(10 + th * 0.15)):
        x = Tx + pr.uniform(-0.8, 0.3) * th
        y = sky + pr.uniform(-0.25, 0.35) * th
        c.new_path(); c.arc(x * S, y * S, pr.uniform(0.25, 0.5) * S, 0, 2 * math.pi)
        c.set_source_rgba(1.0, 0.85, 0.4, pr.uniform(0.25, 0.6)); c.fill()
    shimmer = grab()

    # 3 white-hot licks at the root of the flames, 1 the molten front, 8 the white-hot core
    for _ in range(int(6 + th * 0.06)):
        y0 = cy + pr.uniform(-0.42, 0.4) * th
        x0 = Tx + pr.gauss(0.3, 1.0)
        hgt = (y0 - sky) * 0.3 * pr.uniform(0.5, 1.0)
        lean = hgt * pr.uniform(0.3, 0.7)
        pts = [(x0, y0), (x0 - lean * 0.3, y0 - hgt * 0.5), (x0 - lean, y0 - hgt)]
        flick(c, [(x * S, y * S) for x, y in pts], th * 0.035 * S, WHITEHOT, 0.95, pr)
    ex = lambda y: Tx + 2.2 * math.sin(y * 0.21 + ph) + 1.2 * math.sin(y * 0.57 + ph * 2) + 0.8 * math.sin(y * 1.3 + ph * 3)
    pts = [(ex(y) + pr.uniform(-0.4, 0.4), y) for y in [cy + th * (k / 13 - 0.5) * 0.94 for k in range(14)]]
    c.new_path(); c.move_to(pts[0][0] * S, pts[0][1] * S)
    for x, y in pts[1:]:
        c.line_to(x * S, y * S)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(1.0, 0.82, 0.3, 0.95); c.set_line_width(th * 0.05 * S); c.stroke_preserve()
    c.set_source_rgba(1.0, 0.98, 0.9, 1.0); c.set_line_width(th * 0.018 * S); c.stroke()
    for _ in range(5):
        x0 = Tx + pr.uniform(-2.0, 1.0); y0 = cy + pr.uniform(-0.2, 0.15) * th
        c.new_path(); c.save(); c.translate(x0 * S, y0 * S); c.scale(1.0, 1.7)
        c.arc(0, 0, th * pr.uniform(0.03, 0.06) * S, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1.0, 0.97, 0.86, 0.9); c.fill()
    core = grab()
    cg = np.asarray(Image.fromarray((core[..., 3] * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(th * 0.05 * S))).astype(np.float32)[..., None] / 255.0
    cg = np.clip(cg * 1.3, 0, 0.9)
    core_glow = np.concatenate([cg * np.array([1.0, 0.75, 0.3], np.float32), cg], 2)
    fire = over(over(fire, core_glow), core)

    return wash, fire, smoke, sparks, ember_glow, emb, shimmer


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
        lumv = np.where(v[..., 3] > 1e-3, v[..., :3].mean(2) / np.maximum(v[..., 3], 1e-3), 0)
        streak = np.clip((lumv - 0.45) / 0.4, 0, 1)
        scorch = (1 - 0.5 * (1 - streak) * (1 - smooth(0.0, 6.0 + 12.0 * (1 - streak), d)))[..., None]       # 5 scorch creeps further along some strands
        v[..., :3] *= scorch
        hot = (np.exp(-(d / (2.2 + 3.5 * streak)) ** 2) * (0.6 + 0.6 * streak))[..., None] * v[..., 3:4]   # 4 strands glow
        v[..., :3] = np.minimum(v[..., 3:4], v[..., :3] + hot * np.array([1.0, 0.86, 0.5], np.float32) * 1.4)
        body, under, top = burnt(ash, d, X, Y, cy, th, W, H, h, tip / S, x0)
        spill = (np.exp(-np.maximum(-d, 0) / (th * 0.45)) * 0.55)[..., None]        # 9 warm light on the ash
        body[..., :3] = np.minimum(body[..., 3:4], body[..., :3] + body[..., 3:4] * spill * np.array([0.9, 0.35, 0.06], np.float32))
        wash, fire, esmoke, esparks, ember_glow, bigemb, shimmer = edge_fire(name, W, H, cy, th, tip / S, h, X, Y, d, band, ph)
        fz_img = body * (1 - m) + v * m
        # glowing embers in the fresh ash just behind the edge
        emb = smooth(-16, -2, d) * (1 - smooth(-2, 0, d))
        # glow: a wide orange halo around the burning edge, under the stroke, and a hot flash on it
        glow_a = (np.exp(-(d / 6.0) ** 2) * band).astype(np.float32)
        g = Image.fromarray((glow_a * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(th * 0.22 * S))
        ga = np.clip(np.asarray(g).astype(np.float32)[..., None] / 255.0 * 1.25, 0, 0.95)
        glow = np.concatenate([ga * np.array([1.0, 0.42, 0.06], np.float32), ga], axis=2)
        r2 = ((X - tip) ** 2 + (Y - cy * S) ** 2) / (th * 0.5 * S) ** 2
        fa = (np.exp(-r2 * 1.6) * 0.95).astype(np.float32)[..., None]
        fcol = np.stack([np.ones_like(r2), 0.62 + 0.36 * np.exp(-r2 * 5), 0.18 + 0.7 * np.exp(-r2 * 9)], axis=2).astype(np.float32)
        flash = np.concatenate([fcol * fa, fa], axis=2)

        Tx = tip / S
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Ws, Hs)
        c = cairo.Context(surf)
        c.set_antialias(cairo.ANTIALIAS_BEST)
        # smoke: soft pale wisps that rise from the fresh ash and drift back
        for _ in range(5):
            x = Tx - rng.uniform(0, th * 0.9)
            y = cy - th * rng.uniform(0.2, 0.45)
            c.new_path(); c.move_to(x * S, y * S)
            c.curve_to((x - th * 0.2) * S, (y - th * 0.2) * S, (x + th * 0.15) * S, (y - th * 0.35) * S, (x - th * rng.uniform(0.2, 0.5)) * S, (y - th * rng.uniform(0.45, 0.65)) * S)
            c.set_source_rgba(0.85, 0.86, 0.92, rng.uniform(0.07, 0.12)); c.set_line_width(rng.uniform(0.12, 0.22) * th * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        smoke_buf = np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)[..., [2, 1, 0, 3]].copy()
        smoke = np.asarray(Image.fromarray(smoke_buf, "RGBA").filter(ImageFilter.GaussianBlur(th * 0.12 * S))).astype(np.float32) / 255.0
        c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        # sparks: a shower that arcs out of the tip and falls, hot white to orange
        for _ in range(int(30 + th * 1.3)):
            y = cy + rng.gauss(0, th * 0.22)
            x = Tx + rng.gauss(0, 1.5)
            ang = math.radians(rng.choice([rng.uniform(-170, -95), rng.uniform(-85, -25), rng.uniform(-150, -40)]))
            v = rng.uniform(5, 12 + th * 0.55) * (0.5 + rng.random() ** 2)
            gy = rng.uniform(0.25, 0.6) * v
            p0 = (x, y)
            p1 = (x + math.cos(ang) * v * 0.6, y + math.sin(ang) * v * 0.6)
            p2 = (x + math.cos(ang) * v, y + math.sin(ang) * v + gy)
            hot_c = rng.choice([(1.0, 0.97, 0.82), (1.0, 0.86, 0.4), (1.0, 0.66, 0.18), (1.0, 0.45, 0.1)])
            grad = cairo.LinearGradient(p0[0] * S, p0[1] * S, p2[0] * S, p2[1] * S)
            grad.add_color_stop_rgba(0, *hot_c, rng.uniform(0.85, 1.0))
            grad.add_color_stop_rgba(0.7, *hot_c, 0.55)
            grad.add_color_stop_rgba(1, *hot_c, 0)
            c.new_path(); c.move_to(p0[0] * S, p0[1] * S)
            c.curve_to(*(q * S for q in p1), *(q * S for q in p1), p2[0] * S, p2[1] * S)
            c.set_source(grad); c.set_line_width(rng.uniform(0.45, 1.25) * S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            if rng.random() < 0.45:   # a bright head where the spark ends
                c.new_path(); c.arc(p2[0] * S, p2[1] * S, rng.uniform(0.5, 1.1) * S, 0, 2 * math.pi)
                c.set_source_rgba(*hot_c, 0.9); c.fill()
        # loose specks of fire drifting around the tip and over the ash
        for _ in range(int(16 + th * 0.6)):
            y = cy - abs(rng.gauss(0, th * 0.55)) + th * 0.15
            x = Tx + rng.uniform(-th * 1.1, th * 0.35)
            if x < -2 or x > W + 2:
                continue
            c.new_path(); c.arc(x * S, y * S, rng.uniform(0.35, 1.0) * S, 0, 2 * math.pi)
            c.set_source_rgba(*rng.choice([(1.0, 0.9, 0.55), (1.0, 0.6, 0.15), (1.0, 0.35, 0.08)]), rng.uniform(0.55, 1.0)); c.fill()
        buf = np.frombuffer(surf.get_data(), np.uint8).reshape(Hs, Ws, 4)
        sparks = buf[..., [2, 1, 0, 3]].astype(np.float32) / 255.0
        # embers: orange specks in the fresh ash
        er = np.random.default_rng(h + W)
        spk = (er.random((Hs, Ws)) > 0.985).astype(np.float32) * emb * ash[..., 3] * 2.0
        spk = np.clip(spk, 0, 1)[..., None]
        embers = np.concatenate([spk * np.array([1.0, 0.55, 0.12], np.float32), spk], axis=2)

        img = np.zeros((Hs, Ws, 4), np.float32)
        img = over(img, wash)
        for lay in under:
            img = over(img, lay)
        img = over(img, fz_img)
        for lay in top:
            img = over(img, np.clip(lay, 0, 1))
        img = over(img, embers)
        img = over(img, esmoke)
        for lay in (fire, ember_glow, bigemb, esparks, shimmer):
            img = over(img, np.clip(lay, 0, 1))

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
    out = []
    L = sp["label"]
    out.append((L["text"], BOLD, L["pt"], L["x"], L["y"], L["track"], 1.0, "la"))
    if "tag" in sp:   # 1 fixed line, the same every hour: the fuse says the rest
        T = sp["tag"]
        for i, line in enumerate(T["lines"]):
            out.append((line, BLACK, T["pt"], T["x"], T["y"] + i * T["pt"] * 0.98, 0, 1.0, T.get("anchor", "la")))
    if "marks" in sp:
        M = sp["marks"]
        x0, x1 = sp["fuse"]["x0"], sp["fuse"]["x1"]
        for hr, lab in [(0, "12 AM"), (6, "6 AM"), (12, "NOON"), (18, "6 PM"), (24, "12 AM")]:
            x = x0 + (x1 - x0) * hr / 24
            anchor = "la" if hr == 0 else "ra" if hr == 24 else "ma"
            out.append((lab, BOLD, M["pt"], x, M["y"], 0.6, 0.72, anchor))
    for key in ("weekLabel",):
        if key in sp:
            T = sp[key]
            out.append((T["text"], BOLD, T["pt"], T["x"], T["y"], T["track"], 1.0, "la"))
    if "week" in sp:
        Wk = sp["week"]
        cw = Wk["w"] / 7
        for i, dname in enumerate("MTWTFSS"):
            out.append((dname, BOLD, Wk["pt"], Wk["x"] + cw * (i + 0.5), Wk["y"], 0, 0.72, "ma"))
    return out


for name in (ARGS or list(SPEC)):
    family(name)
