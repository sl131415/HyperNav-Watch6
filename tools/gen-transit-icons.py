# -*- coding: utf-8 -*-
"""Generate crisp Apple SF-Symbols style RGBA icons for transit navigation."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "wearable" / "src" / "common"
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)
SCALE = 4


def stroke_for(weight: int, size: int) -> int:
    # Base stroke scaled smoothly from weight 4..10
    return max(2, round((size * SCALE) * (0.042 + (weight - 4) * 0.008)))


def draw_metro(size: int, weight: int) -> Image.Image:
    S = size * SCALE
    sw = stroke_for(weight, size)
    im = Image.new("RGBA", (S, S), CLEAR)
    d = ImageDraw.Draw(im)

    # Outer train body
    x0, y0, x1, y1 = int(S * 0.24), int(S * 0.14), int(S * 0.76), int(S * 0.74)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(S * 0.11), outline=WHITE, width=sw)

    # Front windshield
    wx0, wy0, wx1, wy1 = int(S * 0.31), int(S * 0.24), int(S * 0.69), int(S * 0.48)
    d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=int(S * 0.05), fill=WHITE)

    # Twin headlights
    lr = int(S * 0.048)
    cy = int(S * 0.61)
    for cx in (int(S * 0.37), int(S * 0.63)):
        d.ellipse([cx - lr, cy - lr, cx + lr, cy + lr], fill=WHITE)

    # Rails V-shape below body
    rw = max(2, int(sw * 0.92))
    d.line([(int(S * 0.36), y1), (int(S * 0.24), int(S * 0.89))], fill=WHITE, width=rw)
    d.line([(int(S * 0.64), y1), (int(S * 0.76), int(S * 0.89))], fill=WHITE, width=rw)
    # Rail sleeper crossbar
    d.line([(int(S * 0.29), int(S * 0.83)), (int(S * 0.71), int(S * 0.83))], fill=WHITE, width=max(2, int(rw * 0.85)))

    # Small pantograph / top accent pill
    d.line([(int(S * 0.42), int(S * 0.10)), (int(S * 0.58), int(S * 0.10))], fill=WHITE, width=max(2, int(rw * 0.85)))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def draw_bus(size: int, weight: int) -> Image.Image:
    S = size * SCALE
    sw = stroke_for(weight, size)
    im = Image.new("RGBA", (S, S), CLEAR)
    d = ImageDraw.Draw(im)

    # Side mirrors
    mw = max(2, int(sw * 0.8))
    d.line([(int(S * 0.16), int(S * 0.30)), (int(S * 0.22), int(S * 0.30))], fill=WHITE, width=mw)
    d.line([(int(S * 0.16), int(S * 0.30)), (int(S * 0.16), int(S * 0.43))], fill=WHITE, width=mw)
    d.line([(int(S * 0.78), int(S * 0.30)), (int(S * 0.84), int(S * 0.30))], fill=WHITE, width=mw)
    d.line([(int(S * 0.84), int(S * 0.30)), (int(S * 0.84), int(S * 0.43))], fill=WHITE, width=mw)

    # Main bus body
    x0, y0, x1, y1 = int(S * 0.21), int(S * 0.14), int(S * 0.79), int(S * 0.76)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(S * 0.09), outline=WHITE, width=sw)

    # Route sign strip + big windshield
    d.rounded_rectangle([int(S * 0.34), int(S * 0.21), int(S * 0.66), int(S * 0.27)], radius=int(S * 0.02), fill=WHITE)
    d.rounded_rectangle([int(S * 0.27), int(S * 0.32), int(S * 0.73), int(S * 0.52)], radius=int(S * 0.04), fill=WHITE)

    # Headlights
    lr = int(S * 0.046)
    cy = int(S * 0.64)
    for cx in (int(S * 0.34), int(S * 0.66)):
        d.ellipse([cx - lr, cy - lr, cx + lr, cy + lr], fill=WHITE)

    # Wheels
    for wx0, wx1 in ((int(S * 0.27), int(S * 0.39)), (int(S * 0.61), int(S * 0.73))):
        d.rounded_rectangle([wx0, y1 - int(sw * 0.3), wx1, int(S * 0.87)], radius=int(S * 0.03), fill=WHITE)

    return im.resize((size, size), Image.Resampling.LANCZOS)


def draw_transfer(size: int, weight: int) -> Image.Image:
    S = size * SCALE
    sw = max(3, round(stroke_for(weight, size) * 1.15))
    im = Image.new("RGBA", (S, S), CLEAR)
    d = ImageDraw.Draw(im)

    # Upper arrow pointing right
    y1 = int(S * 0.36)
    d.line([(int(S * 0.18), y1), (int(S * 0.74), y1)], fill=WHITE, width=sw)
    head = int(S * 0.16)
    d.line([(int(S * 0.60), y1 - head), (int(S * 0.79), y1)], fill=WHITE, width=sw)
    d.line([(int(S * 0.60), y1 + head), (int(S * 0.79), y1)], fill=WHITE, width=sw)
    # Round caps
    r = sw // 2
    for px, py in [(int(S * 0.18), y1), (int(S * 0.60), y1 - head), (int(S * 0.60), y1 + head), (int(S * 0.79), y1)]:
        d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)

    # Lower arrow pointing left
    y2 = int(S * 0.64)
    d.line([(int(S * 0.26), y2), (int(S * 0.82), y2)], fill=WHITE, width=sw)
    d.line([(int(S * 0.40), y2 - head), (int(S * 0.21), y2)], fill=WHITE, width=sw)
    d.line([(int(S * 0.40), y2 + head), (int(S * 0.21), y2)], fill=WHITE, width=sw)
    for px, py in [(int(S * 0.82), y2), (int(S * 0.40), y2 - head), (int(S * 0.40), y2 + head), (int(S * 0.21), y2)]:
        d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)

    return im.resize((size, size), Image.Resampling.LANCZOS)


def draw_exit(size: int, weight: int) -> Image.Image:
    S = size * SCALE
    sw = stroke_for(weight, size)
    im = Image.new("RGBA", (S, S), CLEAR)
    d = ImageDraw.Draw(im)

    # Smooth rounded door frame, then cleanly erase right side to create open doorway
    x0, y0, x1, y1 = int(S * 0.18), int(S * 0.18), int(S * 0.62), int(S * 0.82)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(S * 0.09), outline=WHITE, width=sw)
    cut_x = int(S * 0.50)
    d.rectangle([cut_x, y0 - sw, x1 + sw, y1 + sw], fill=CLEAR)
    # Round caps at the cut endpoints
    dr = sw // 2
    cy_top = y0 + sw // 2
    cy_bot = y1 - sw // 2
    for cy in (cy_top, cy_bot):
        d.ellipse([cut_x - dr, cy - dr, cut_x + dr, cy + dr], fill=WHITE)

    # Outward arrow pointing right
    cy = int(S * 0.50)
    asw = max(3, round(sw * 1.12))
    d.line([(int(S * 0.36), cy), (int(S * 0.80), cy)], fill=WHITE, width=asw)
    head = int(S * 0.17)
    d.line([(int(S * 0.64), cy - head), (int(S * 0.84), cy)], fill=WHITE, width=asw)
    d.line([(int(S * 0.64), cy + head), (int(S * 0.84), cy)], fill=WHITE, width=asw)
    r = asw // 2
    for px, py in [(int(S * 0.36), cy), (int(S * 0.64), cy - head), (int(S * 0.64), cy + head), (int(S * 0.84), cy)]:
        d.ellipse([px - r, py - r, px + r, py + r], fill=WHITE)

    return im.resize((size, size), Image.Resampling.LANCZOS)


GENERATORS = {
    "metro": draw_metro,
    "bus": draw_bus,
    "transfer": draw_transfer,
    "exit": draw_exit,
}


def main():
    count = 0
    for weight in range(4, 11):
        out_dir = ROOT / "arrows" / str(weight)
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, fn in GENERATORS.items():
            img = fn(160, weight)
            img.save(out_dir / f"{name}.png", format="PNG")
            count += 1
    for name, fn in GENERATORS.items():
        img = fn(192, 8)
        img.save(ROOT / f"{name}.png", format="PNG")
        count += 1
    print(f"GENERATED_ICONS={count}")


if __name__ == "__main__":
    main()
