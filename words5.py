"""Renders each quote as a picture of pure white capitals, one per quote and widget size.

On a Clear or Tinted Home Screen iOS draws widget text in its own translucent glass white, which reads grey.
A full-color picture keeps its true pixels, so the quote ships as a picture: white #FFFFFF with a soft shadow.
"""
import json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, QUOTES_JS = sys.argv[1], sys.argv[2]
S = 3  # pixels per point
M = 8  # pt of margin around the room, for the shadow
BLACK = "/home/claude/fonts/BarlowCondensed-Black.ttf"
BOLD = "/home/claude/fonts/BarlowCondensed-Bold.ttf"

# family: (room width pt, room height pt, largest punch pt, smallest punch pt, vertical alignment)
ROOMS = {
    "small": (134, 134, 60, 14, "bottom"),
    "medium": (306, 134, 80, 16, "center"),
    "large": (302, 318, 130, 22, "bottom"),
    "extraLarge": (298, 510, 160, 26, "bottom"),
}

src = open(QUOTES_JS).read()
quotes = re.findall(r'^\s*"(.+)",\s*$', src.split("const QUOTES = [")[1].split("];")[0], re.M)


def split(q):
    parts = [p.strip() for p in re.findall(r"[^.?!]+[.?!]+", q)] or [q]
    return (" ".join(parts[:-1]), parts[-1]) if len(parts) > 1 else ("", q)


def wrap(text, font, width):
    lines, cur = [], ""
    for w in text.upper().split():
        t = (cur + " " + w).strip()
        if cur and font.getlength(t) > width:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def orphan(lines):
    """A short word left alone on a line of a paragraph: 'IT.', 'YOU', 'WORK.' is fine only as the whole punch."""
    return len(lines) > 1 and any(" " not in l and len(l.strip(".,?!")) <= 4 for l in lines)


def balanced(text, font, width):
    """Tries every way to break the words into lines that fit, and keeps the best: the fewest lines, lines of even
    length, and never one short word alone on the last line (one more line is allowed to avoid that)."""
    import itertools
    words = text.upper().split()
    n = len(words)
    best, fewest = None, None
    for cuts in itertools.product([0, 1], repeat=n - 1):
        lines, cur = [], [words[0]]
        for c, w in zip(cuts, words[1:]):
            if c:
                lines.append(" ".join(cur)); cur = [w]
            else:
                cur.append(w)
        lines.append(" ".join(cur))
        widths = [font.getlength(l) for l in lines]
        if max(widths) > width:
            continue
        fewest = len(lines) if fewest is None else min(fewest, len(lines))
        widest = max(widths)
        cost = sum((widest - x) ** 2 for x in widths[:-1]) / width ** 2
        if orphan(lines):
            cost += 50
        cost += 20 * len(lines)
        if best is None or cost < best[0]:
            best = (cost, lines)
    if best is None:
        return wrap(text, font, width)
    return best[1]


def layout(setup, punch, w, h, top, low):
    first = None
    for f in range(top, low - 1, -1):
        r = fit(setup, punch, w, h, f)
        if r and first is None:
            first = r
        if r and not orphan(r[4]) and not orphan(r[5]):
            return r
        if first and f < first[0] * 0.82:
            break
    if first:
        return first
    raise SystemExit(f"does not fit: {punch}")


def fit(setup, punch, w, h, f):
    if True:
        s = max(15, round(f * 0.68))
        fp, fs = ImageFont.truetype(BLACK, f * S), ImageFont.truetype(BOLD, s * S)
        if any(fp.getlength(x) > w * S for x in punch.upper().split()):
            return None
        pl, sl = balanced(punch, fp, w * S), balanced(setup, fs, w * S) if setup else []
        lp, ls = f * 0.98, s * 1.08
        need = len(sl) * ls + (s * 0.3 if sl else 0) + len(pl) * lp
        if need <= h:
            return f, s, fp, fs, pl, sl, lp, ls, need
    return None


sizes = {}
for fam, (w, h, top, low, valign) in ROOMS.items():
    sizes[fam] = []
    for i, q in enumerate(quotes):
        setup, punch = split(q)
        f, s, fp, fs, pl, sl, lp, ls, need = layout(setup, punch, w, h, top, low)
        sizes[fam].append(f)
        W, H = (w + 2 * M) * S, (h + 2 * M) * S
        text = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(text)
        y = M + (h - need if valign == "bottom" else (h - need) / 2)
        for line in sl:
            d.text((M * S, y * S), line, font=fs, fill=255, anchor="la")
            y += ls
        if sl:
            y += s * 0.3
        for line in pl:
            d.text((M * S, y * S), line, font=fp, fill=255, anchor="la")
            y += lp
        shadow = text.filter(ImageFilter.GaussianBlur(4 * S)).point(lambda v: int(v * 0.55))
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        img.paste((0, 0, 0, 255), (0, 2 * S), shadow)
        img.paste((255, 255, 255, 255), (0, 0), text)
        img.save(f"{OUT}/words-{fam}-{i}.png")
print(len(quotes), "quotes")
json.dump(sizes, open(f"{OUT}/sizes.json", "w"))
for fam in sizes:
    print(fam, min(sizes[fam]), max(sizes[fam]))
