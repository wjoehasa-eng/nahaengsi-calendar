#!/usr/bin/env python3
"""Generate app icons for the nahaengsi calendar PWA (no external assets)."""
from PIL import Image, ImageDraw, ImageFilter
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")
os.makedirs(OUT, exist_ok=True)

S = 2048  # supersampled working size


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient(size, c1, c2, c3):
    """Diagonal 3-stop gradient, drawn small then upscaled (smooth enough)."""
    small = Image.new("RGB", (96, 96))
    px = small.load()
    for y in range(96):
        for x in range(96):
            t = (x + y) / 190.0
            if t < 0.55:
                c = lerp(c1, c2, t / 0.55)
            else:
                c = lerp(c2, c3, (t - 0.55) / 0.45)
            px[x, y] = c
    return small.resize((size, size), Image.BICUBIC)


def rounded_mask(size, radius, inset=0):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([inset, inset, size - 1 - inset, size - 1 - inset],
                        radius=radius, fill=255)
    return m


def build(size, padding_ratio=0.0):
    pad = int(S * padding_ratio)
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # background tile
    tile_size = S - 2 * pad
    bg = gradient(tile_size, (255, 92, 135), (255, 126, 96), (255, 178, 64))
    tile = Image.new("RGBA", (tile_size, tile_size), (0, 0, 0, 0))
    tile.paste(bg, (0, 0), rounded_mask(tile_size, int(tile_size * 0.235)))

    # soft light from top-left
    glow = Image.new("RGBA", (tile_size, tile_size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-tile_size * 0.35, -tile_size * 0.45, tile_size * 0.85, tile_size * 0.55],
               fill=(255, 255, 255, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(tile_size // 12))
    tile = Image.alpha_composite(tile, Image.composite(glow, Image.new("RGBA", tile.size, (0, 0, 0, 0)), rounded_mask(tile_size, int(tile_size * 0.235))))
    canvas.alpha_composite(tile, (pad, pad))

    u = tile_size / 512.0  # design units -> pixels
    ox = oy = pad

    def X(v):
        return int(ox + v * u)

    def Y(v):
        return int(oy + v * u)

    # bunting garland
    gd = ImageDraw.Draw(canvas)
    pts = [(X(46), Y(128)), (X(256), Y(160)), (X(466), Y(128))]
    for i in range(len(pts) - 1):
        gd.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 150), width=int(5 * u))
    flags = [(96, 141, (255, 255, 255)), (176, 149, (255, 224, 130)),
             (256, 150, (167, 243, 208)), (336, 149, (255, 214, 228)),
             (416, 141, (255, 255, 255))]
    for cx, cy, col in flags:
        half = 26
        gd.polygon([(X(cx - half), Y(cy)), (X(cx + half), Y(cy)), (X(cx), Y(cy + 48))],
                   fill=col)

    # calendar shadow
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([X(96), Y(196), X(416), Y(452)], radius=int(44 * u),
                         fill=(120, 30, 50, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(18 * u)))
    canvas.alpha_composite(shadow)

    # calendar sheet
    gd = ImageDraw.Draw(canvas)
    gd.rounded_rectangle([X(86), Y(176), X(426), Y(430)], radius=int(46 * u),
                         fill=(255, 255, 255))
    # header band
    gd.rounded_rectangle([X(86), Y(176), X(426), Y(254)], radius=int(46 * u),
                         fill=(255, 240, 244))
    gd.rectangle([X(86), Y(222), X(426), Y(254)], fill=(255, 240, 244))

    # rings
    for cx in (176, 336):
        gd.rounded_rectangle([X(cx - 12), Y(146), X(cx + 12), Y(212)], radius=int(12 * u),
                             fill=(255, 255, 255))
        gd.rounded_rectangle([X(cx - 12), Y(146), X(cx + 12), Y(212)], radius=int(12 * u),
                             outline=(255, 170, 190), width=int(3 * u))

    # header dots (like mini month label)
    for i, col in enumerate([(255, 92, 135), (255, 168, 100), (255, 92, 135)]):
        gd.ellipse([X(140 + i * 34), Y(212), X(158 + i * 34), Y(230)], fill=col)
    gd.rounded_rectangle([X(300), Y(210), X(384), Y(232)], radius=int(11 * u),
                         fill=(255, 205, 218))

    # date grid pills (3 x 3, inside the sheet)
    colors = [
        [(255, 214, 102), (120, 220, 190), (150, 170, 255)],
        [(255, 168, 190), (255, 214, 102), (120, 220, 190)],
        [(150, 170, 255), (255, 168, 190), (255, 214, 102)],
    ]
    for r in range(3):
        for c in range(3):
            col = colors[r][c]
            cx = 132 + c * 84
            cy = 282 + r * 48
            gd.rounded_rectangle([X(cx), Y(cy), X(cx + 58), Y(cy + 30)],
                                 radius=int(12 * u), fill=col)

    # party star sticker on the bottom-right corner
    import math
    gd.ellipse([X(356), Y(358), X(452), Y(454)], fill=(255, 255, 255))
    cx, cy = 404, 406
    star = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rad = 34 if k % 2 == 0 else 15
        star.append((X(cx + math.cos(ang) * rad), Y(cy + math.sin(ang) * rad)))
    gd.polygon(star, fill=(255, 92, 135))

    # confetti
    conf = [(60, 300, (255, 255, 255, 200)), (454, 290, (255, 236, 150, 230)),
            (48, 380, (255, 214, 228, 230)), (466, 372, (255, 255, 255, 190)),
            (120, 72, (255, 255, 255, 180))]
    for cx, cy, col in conf:
        gd.rounded_rectangle([X(cx - 10), Y(cy - 4), X(cx + 10), Y(cy + 4)],
                             radius=int(4 * u), fill=col)

    return canvas.resize((size, size), Image.LANCZOS)


# Standard icons
for size in (192, 512, 1024, 180):
    icon = build(size)
    name = "apple-touch-icon.png" if size == 180 else f"icon-{size}.png"
    icon.convert("RGBA").save(os.path.join(OUT, name), optimize=True)
    print("wrote", os.path.join(OUT, name))

# Maskable icon: safe zone => shrink content to ~78%
mask_src = build(1024, padding_ratio=0.11)
mask_src.save(os.path.join(OUT, "icon-maskable-512.png"), size=(512, 512), optimize=True)
print("wrote maskable")

# favicon 32
build(64).save(os.path.join(OUT, "favicon-32.png"), size=(32, 32), optimize=True)
print("done")
