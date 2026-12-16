"""Paints the color layer of the Hourly Hustle widget: real-looking brush strokes on a transparent ground.

Each stroke is a Catmull-Rom curve with a tapered width. It is laid as a solid body, then covered by
many thin bristle lines that jitter in tone, wobble a little and run out early near the edges (dry brush),
then a few pale bristles for the wet sheen, then a few flecks of paint. One PNG per widget size.
"""
import math, random, sys
import cairocffi as cairo
from PIL import Image

OUT = sys.argv[1]
SCALE_DRAW, SCALE_OUT = 4, 3

ULTRA = (0.13, 0.24, 1.00)
EMBER = (1.00, 0.34, 0.10)
SUN = (1.00, 0.80, 0.05)
PINK = (1.00, 0.20, 0.50)
TEAL = (0.00, 0.74, 0.66)
PARTNER = {ULTRA: (0.36, 0.20, 1.00), EMBER: (0.92, 0.12, 0.10), SUN: (1.00, 0.58, 0.05), PINK: (0.85, 0.10, 0.62), TEAL: (0.05, 0.55, 0.85)}

# name: (width pt, height pt, strokes). Points are shares of width and height; w is a share of the shorter side.
PLANS = {
    "small": (162, 162, [
        (ULTRA, [(-0.15, 0.26), (0.25, 0.10), (0.62, 0.18), (1.15, 0.02)], 0.18),
        (EMBER, [(0.20, 0.36), (0.50, 0.22), (0.82, 0.22), (1.15, 0.32)], 0.12),
        (SUN, [(0.02, 0.06), (0.30, 0.00), (0.62, -0.02)], 0.06),
    ]),
    "medium": (342, 162, [
        (ULTRA, [(0.56, 1.15), (0.66, 0.58), (0.82, 0.34), (1.12, 0.18)], 0.32),
        (EMBER, [(0.64, -0.15), (0.74, 0.34), (0.90, 0.74), (1.06, 1.15)], 0.24),
        (SUN, [(0.82, 0.02), (0.96, 0.20), (1.10, 0.28)], 0.10),
        (PINK, [(0.64, 0.95), (0.71, 0.86), (0.78, 0.84)], 0.07),
    ]),
    "large": (342, 358, [
        (ULTRA, [(-0.15, 0.40), (0.28, 0.19), (0.70, 0.29), (1.15, 0.08)], 0.21),
        (EMBER, [(0.18, 0.03), (0.44, 0.31), (0.80, 0.42), (1.15, 0.34)], 0.15),
        (SUN, [(0.56, -0.06), (0.76, 0.12), (1.08, 0.16)], 0.07),
        (PINK, [(-0.06, 0.09), (0.10, 0.05), (0.22, 0.06)], 0.06),
    ]),
    "extraLarge": (342, 554, [
        (ULTRA, [(-0.15, 0.40), (0.26, 0.20), (0.68, 0.30), (1.15, 0.10)], 0.30),
        (EMBER, [(0.16, 0.04), (0.44, 0.30), (0.80, 0.44), (1.15, 0.38)], 0.22),
        (SUN, [(0.54, -0.05), (0.76, 0.12), (1.08, 0.17)], 0.10),
        (PINK, [(-0.06, 0.10), (0.10, 0.06), (0.24, 0.07)], 0.08),
        (TEAL, [(-0.10, 0.52), (0.20, 0.47), (0.42, 0.50)], 0.07),
    ]),
}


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
    """Positions, unit normals and the share along the length."""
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


def profile(s, seed):
    """Tapered width: a quick start, a full belly, a dragged end, with a slow wobble."""
    start = min(1.0, s / 0.08) ** 0.6
    end = min(1.0, (1 - s) / 0.22) ** 0.8
    wobble = 1 + 0.07 * math.sin(s * 11 + seed) + 0.04 * math.sin(s * 27 + seed * 2)
    return max(0.0, start * end * wobble)


def shade(c, k):
    return tuple(min(1.0, max(0.0, v * k)) for v in c)


def mix(c, w, k):
    return tuple(v + (w - v) * k for v in c)


def stroke(ctx, color, pts, width_share, W, H, rng):
    """No solid body: thin washes of under-paint, then many separate bristles that break into dry dashes,
    fine scratchy hairs that run past them, a pale wet sheen and flecks at the dragged end."""
    S = SCALE_DRAW
    wpx = width_share * min(W, H) * S
    curve, normals, share = frame(catmull([(x * W * S, y * H * S) for x, y in pts], 90))
    seed = rng.random() * 10
    partner = PARTNER[color]

    def prof(s):
        return max(0.0, min(1.0, s / 0.05) ** 0.4 * min(1.0, (1 - s) / 0.35) ** 0.7 * (1 + 0.12 * math.sin(s * 9 + seed) + 0.06 * math.sin(s * 23 + seed * 2)))

    def at(i, o, extra=0.0):
        w = wpx * prof(share[i]) / 2
        n = normals[i]
        return curve[i][0] + n[0] * (o * w + extra), curve[i][1] + n[1] * (o * w + extra)

    def trail(o, t0, t1, dry, wob, gap=0.3):
        """Line segments along offset o, broken into dashes past `dry`."""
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

    def draw(segs, rgb, alpha, lw, cap=cairo.LINE_CAP_ROUND, ridge=True):
        for g in segs:
            if ridge:
                ctx.new_path()
                for k, (x, y) in enumerate(g):
                    (ctx.line_to if k else ctx.move_to)(x + 0.5 * S, y + 0.7 * S)
                ctx.set_line_cap(cap); ctx.set_line_width(lw)
                ctx.set_source_rgba(*shade(rgb, 0.3), alpha * 0.4); ctx.stroke()
            ctx.new_path()
            for k, (x, y) in enumerate(g):
                (ctx.line_to if k else ctx.move_to)(x, y)
            ctx.set_line_cap(cap); ctx.set_line_width(lw)
            ctx.set_source_rgba(*rgb, alpha); ctx.stroke()

    def hue():
        k = rng.uniform(0.0, 0.6)
        return tuple(a + (b - a) * k for a, b in zip(color, partner))

    flat = lambda s: 0.0
    # 1. Washes of under-paint, with darker gaps between them.
    for b in range(5):
        o = -0.78 + b * 0.39 + rng.uniform(-0.05, 0.05)
        draw(trail(o, rng.uniform(0.02, 0.05), rng.uniform(0.66, 0.82), 0.95, flat), shade(hue(), rng.uniform(0.75, 0.9)), rng.uniform(0.38, 0.52), wpx * 0.22, ridge=False)
    # 2. Bristles in 5 tones and 2 hues, each its own width; the outer ones start late and run dry early.
    count = 46
    tones = [0.55, 0.74, 0.92, 1.08, 1.25]
    for b in range(count):
        o = -1 + 2 * (b + rng.uniform(0.1, 0.9)) / count
        edge = abs(o)
        t0 = rng.uniform(0, 0.04) + edge * edge * rng.uniform(0, 0.1)
        t1 = 1 - rng.uniform(0, 0.42) * (0.25 + edge)
        dry = rng.uniform(0.42, 0.78)
        ph, amp = rng.random() * 6.28, rng.uniform(0, 1.2) * S
        draw(trail(o, t0, t1, dry, lambda s: amp * math.sin(s * 17 + ph)), shade(hue(), rng.choice(tones)), rng.uniform(0.58, 1.0), max(0.7 * S, wpx / count * rng.uniform(0.8, 2.4)))
    # 3. Fine scratchy hairs that run on past the bristles at the dragged end.
    for b in range(34):
        o = rng.uniform(-0.95, 0.95)
        ph, amp = rng.random() * 6.28, rng.uniform(0, 1.6) * S
        draw(trail(o, rng.uniform(0.2, 0.6), rng.uniform(0.9, 1.0), rng.uniform(0.6, 0.85), lambda s: amp * math.sin(s * 23 + ph), gap=0.5), shade(hue(), rng.uniform(0.8, 1.2)), rng.uniform(0.45, 0.85), rng.uniform(0.35, 0.8) * S, ridge=False)
    # 4. Wet sheen: pale broken lines on the lit side.
    for b in range(4):
        draw(trail(rng.uniform(-0.6, -0.2), rng.uniform(0.05, 0.18), rng.uniform(0.45, 0.8), rng.uniform(0.25, 0.45), flat), mix(color, 1.0, 0.62), rng.uniform(0.3, 0.55), rng.uniform(0.6, 1.3) * S, ridge=False)
    # 5. Flecks of paint near the dragged end.
    end = curve[-1]
    for _ in range(rng.randint(4, 8)):
        r = rng.uniform(0.5, 2.2) * S
        ctx.new_path(); ctx.arc(end[0] + rng.gauss(0, wpx * 0.45), end[1] + rng.gauss(0, wpx * 0.45), r, 0, 2 * math.pi)
        ctx.set_source_rgba(*shade(hue(), rng.uniform(0.85, 1.1)), rng.uniform(0.6, 0.95)); ctx.fill()


for name, (W, H, strokes) in PLANS.items():
    rng = random.Random(1987 + len(name))
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SCALE_DRAW, H * SCALE_DRAW)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    for color, pts, w in strokes:
        stroke(ctx, color, pts, w, W, H, rng)
    path = f"{OUT}/{name}-3x.png"
    surface.write_to_png(path)
    img = Image.open(path).convert("RGBA").resize((W * SCALE_OUT, H * SCALE_OUT), Image.LANCZOS)
    img.save(f"{OUT}/paint-{name}.png")
    print(name, img.size)
