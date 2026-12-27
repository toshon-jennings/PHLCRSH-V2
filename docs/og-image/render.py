#!/usr/bin/env python3
"""Render the PHLCRSH GitHub social preview (1280x640 PNG).

Editable source for docs/og-image.png. Re-run after changing copy or colours:
    python3 docs/og-image/render.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"
ROOT = Path(__file__).resolve().parents[2]
MONO = "/System/Library/Fonts/SFNSMono.ttf"
SANS = "/System/Library/Fonts/SFNS.ttf"
SERIF = "/System/Library/Fonts/NewYork.ttf"
COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"


def font(size, weight="Regular", path=MONO):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_rgba(img, path, box, mode="fit", radius=0):
    im = Image.open(path).convert("RGBA")
    bx1, by1, bx2, by2 = box
    bw, bh = bx2 - bx1, by2 - by1
    if mode == "stretch":
        im = im.resize((bw, bh), Image.LANCZOS)
    else:
        s = min(bw / im.width, bh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        bx1 += (bw - im.width) // 2
        by1 += (bh - im.height) // 2
    if radius:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
        im.putalpha(mask)
    img.paste(im, (int(bx1), int(by1)), im)
    return (int(bx1), int(by1), int(bx1 + im.width), int(by1 + im.height))


def save(img):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")


_TMP = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def fit_font(text, maxw, size, weight="Heavy", path=MONO):
    while size > 12:
        f = font(size, weight, path)
        if _TMP.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    return font(size, weight, path)


def shade(c, factor):
    r, g, b = tint(c)
    return tuple(max(0, min(255, round(v * factor))) for v in (r, g, b))


def tracked(d, xy, text, f, fill, spacing=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing
    return x


def bez(p0, p1, p2, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1],
        ))
    return pts


def dashed(d, pts, fill, width=2, dash=10, gap=7):
    dist = 0.0
    on = True
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        if seg == 0:
            continue
        ux, uy = (x2 - x1) / seg, (y2 - y1) / seg
        pos = 0.0
        while pos < seg:
            step = min((dash if on else gap) - dist, seg - pos)
            if on:
                d.line((x1 + ux * pos, y1 + uy * pos, x1 + ux * (pos + step), y1 + uy * (pos + step)), fill=fill, width=width)
            pos += step
            dist += step
            if dist >= (dash if on else gap):
                dist = 0.0
                on = not on
def main():
    INK, MUTED, BLUE, LINE = "#f1f2f8", "#8b93b5", "#5a9cf5", "#252544"
    img = Image.new("RGB", (W, H), "#0c0c18")
    d = ImageDraw.Draw(img)

    # subtle top glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((60, 40, 620, 420), fill=(90, 156, 245, 26))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)

    tracked(d, (68, 46), "PHILADELPHIA  \u00b7  STREET-LEVEL CRASH RISK", font(18, "Semibold"), MUTED, 1.8)
    wf = font(96, "Heavy", SANS)
    d.text((62, 72), "PHL", font=wf, fill=INK)
    x = 62 + tw(d, "PHL", wf)
    d.text((x, 72), "CRSH", font=wf, fill=BLUE)
    x += tw(d, "CRSH", wf) + 14
    rr(d, (x, 118, x + 58, 158), 12, fill="#14233d", outline=BLUE, width=2)
    d.text((x + 29, 138), "V2", font=font(24, "Heavy", SANS), fill=BLUE, anchor="mm")

    serif = font(33, "Medium", SERIF)
    d.text((68, 196), "Crash risk, street by street \u2014", font=serif, fill="#dfe4f4")
    d.text((68, 238), "queried locally in your browser.", font=serif, fill="#dfe4f4")

    sub = font(21, "Regular", SANS)
    y = 302
    for line in wrap(d, "Severity, speed, canopy, grade, and traffic exposure across Philadelphia road segments. DuckDB-WASM runs the whole query on your machine.", sub, 470):
        d.text((68, y), line, font=sub, fill="#b3bbd6")
        y += 30

    # legend
    d.text((68, 412), "CRASHES PER SEGMENT", font=font(16, "Semibold"), fill=MUTED)
    stops = [("#ffffff", "0"), ("#fee5d9", "1"), ("#fcae91", "3"), ("#fb6a4a", "8"), ("#de2d26", "20"), ("#a50f15", "50+")]
    sw = 72
    for k, (col, label) in enumerate(stops):
        sx = 68 + k * (sw + 6)
        rr(d, (sx, 440, sx + sw, 460), 4, fill=col)
        d.text((sx, 468), label, font=font(17, "Medium"), fill="#aab2cf")

    for k, label in enumerate(("canopy", "grade", "speed", "exposure")):
        px = 68 + k * 112
        rr(d, (px, 514, px + 98, 544), 15, fill="#121a2e", outline="#263862", width=1)
        d.text((px + 49, 529), label, font=font(17, "Medium"), fill="#9fb7e6", anchor="mm")

    d.text((68, 592), "github.com/toshon-jennings/PHLCRSH-V2", font=font(18), fill="#6f77a0")

    # ---------------- map panel ----------------
    px1, py1, px2, py2 = 588, 44, 1220, 596
    rr(d, (px1, py1, px2, py2), 24, fill="#0b0b12", outline=LINE, width=2)
    vx1, vy1, vx2, vy2 = 604, 58, 1204, 582
    rr(d, (vx1, vy1, vx2, vy2), 16, fill="#0a0a0a", outline="#1e1e3c", width=2)

    crop = Image.open(ROOT / "crash_map.png").convert("RGB").crop((96, 186, 1644, 2112))
    mh = 508
    mw = round(crop.width * mh / crop.height)
    crop = crop.resize((mw, mh), Image.LANCZOS)
    mx = vx1 + (vx2 - vx1 - mw) // 2
    my = vy1 + (vy2 - vy1 - mh) // 2
    # warm vignette glow behind map
    mg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(mg).ellipse((mx + 20, my + 120, mx + mw - 20, my + mh - 100), fill=(255, 150, 60, 22))
    mg = mg.filter(ImageFilter.GaussianBlur(50))
    img = Image.alpha_composite(img.convert("RGBA"), mg).convert("RGB")
    d = ImageDraw.Draw(img)
    img.paste(crop, (mx, my))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((vx1, vy1, vx2, vy2), radius=16, outline="#23234a", width=2)

    tracked(d, (vx1 + 16, vy1 + 14), "PHILADELPHIA, PA", font(15, "Semibold"), "#9aa2c7", 1.6)
    d.text((vx2 - 16, vy1 + 14), "2020\u20132024", font=font(15, "Medium"), fill="#7f87ad", anchor="ra")
    d.text((vx1 + 16, vy2 - 32), "ROAD-SEGMENT CRASH FREQUENCY", font=font(14), fill="#6e769c")
    save(img)


if __name__ == "__main__":
    main()
