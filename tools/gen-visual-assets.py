# -*- coding: utf-8 -*-
"""Procedural Apple Design Award–grade visual asset generator for HyperNav-Watch6.

Generates:
  1. Flagship App Icon (1024x1024 master -> watch icon.png, brand_badge.png, Android mipmaps)
  2. 5 Liquid Glass OLED hero card backgrounds (396x292) & badge backgrounds (96x96)
  3. SF-Symbols style settings gear, sun_on, sun_off icons
  4. Keynote aurora backdrop (1600x840) for the GitHub Hero Banner
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
COMMON = REPO / "wearable" / "src" / "common"
CARDS = COMMON / "cards"
RES = REPO / "android" / "app" / "src" / "main" / "res"
BANNER_DIR = REPO / "outputs" / "brand"


def rounded_mask(size: tuple[int, int], radius: int, scale: int = 4) -> Image.Image:
    w, h = size
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * scale - 1, h * scale - 1], radius=radius * scale, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def dither(arr: np.ndarray, seed: int = 42, strength: float = 0.75) -> np.ndarray:
    rng = np.random.default_rng(seed)
    noise = rng.uniform(-strength, strength, size=arr.shape)
    return np.clip(arr + noise, 0, 255).astype(np.uint8)


def radial_glow(h: int, w: int, cx: float, cy: float, rx: float, ry: float,
                color: tuple[float, float, float], alpha: float, power: float = 1.8) -> np.ndarray:
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dist2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    falloff = np.exp(-np.power(dist2, power * 0.5) * 2.2) * alpha
    out = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        out[:, :, c] = color[c] * falloff
    return out


def render_app_icon(size: int = 1024) -> Image.Image:
    """Deep obsidian + dual-facet frosted sapphire/titanium dart + electric blue→emerald orbital arc."""
    S = size
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    nx = (x / S) * 2 - 1
    ny = (y / S) * 2 - 1

    # Deep obsidian vertical-diagonal base gradient (#04070F -> #0B162B)
    t = np.clip((ny + 1) * 0.45 + (nx + 1) * 0.15, 0, 1)
    bg = np.zeros((S, S, 3), dtype=np.float32)
    c_top = np.array([6.0, 11.0, 22.0], dtype=np.float32)
    c_bot = np.array([4.0, 7.0, 15.0], dtype=np.float32)
    bg[:] = c_top * (1 - t[:, :, None]) + c_bot * t[:, :, None]

    # Ambient electric cobalt & emerald aura behind the dart
    bg += radial_glow(S, S, S * 0.36, S * 0.38, S * 0.48, S * 0.48, (10, 132, 255), 0.38, 1.55)
    bg += radial_glow(S, S, S * 0.66, S * 0.68, S * 0.44, S * 0.44, (48, 209, 88), 0.28, 1.55)
    bg += radial_glow(S, S, S * 0.50, S * 0.46, S * 0.28, S * 0.28, (90, 200, 250), 0.18, 1.7)
    # Soft top sheen
    top_band = np.exp(-((y / S - 0.0) / 0.28) ** 2) * 0.08
    bg += np.array([150.0, 195.0, 255.0])[None, None, :] * top_band[:, :, None]

    base = Image.fromarray(dither(bg, 7, 0.8), mode="RGB").convert("RGBA")

    # Subtle glowing orbital arc sweeping behind the lower-right of the dart
    arc_scale = 2
    AS = S * arc_scale
    arc_layer = Image.new("RGBA", (AS, AS), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc_layer)
    pad = int(AS * 0.175)
    # Draw segmented smooth gradient arc from electric blue -> cyan -> emerald
    steps = 160
    start_deg, end_deg = 22, 228
    arc_w = int(AS * 0.022)
    for i in range(steps):
        f0 = i / steps
        f1 = (i + 1) / steps
        a0 = math.radians(start_deg + (end_deg - start_deg) * f0)
        a1 = math.radians(start_deg + (end_deg - start_deg) * f1)
        # Taper alpha nicely at both ends
        fade = math.sin(math.pi * f0) ** 0.75
        if f0 < 0.5:
            k = f0 * 2
            col = (int(10 * (1 - k) + 50 * k), int(132 * (1 - k) + 195 * k), int(255 * (1 - k) + 210 * k))
        else:
            k = (f0 - 0.5) * 2
            col = (int(50 * (1 - k) + 48 * k), int(195 * (1 - k) + 225 * k), int(210 * (1 - k) + 110 * k))
        rx = AS * 0.345
        ry = AS * 0.345
        cx, cy = AS * 0.50, AS * 0.51
        p0 = (cx + rx * math.cos(a0), cy + ry * math.sin(a0))
        p1 = (cx + rx * math.cos(a1), cy + ry * math.sin(a1))
        ad.line([p0, p1], fill=(*col, int(215 * fade)), width=arc_w)
    # Soft glow copy behind sharp arc
    arc_glow = arc_layer.filter(ImageFilter.GaussianBlur(radius=int(AS * 0.024)))
    base = Image.alpha_composite(base, arc_glow.resize((S, S), Image.Resampling.LANCZOS))
    base = Image.alpha_composite(base, arc_layer.resize((S, S), Image.Resampling.LANCZOS))

    # Subtle compass tick ring (4 minimal cardinal micro-dots)
    dots = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for ang_deg in (-90, 0, 90, 180):
        ang = math.radians(ang_deg)
        dx = S * 0.50 + S * 0.405 * math.cos(ang)
        dy = S * 0.50 + S * 0.405 * math.sin(ang)
        r = max(2, int(S * 0.0085))
        dd.ellipse([dx - r, dy - r, dx + r, dy + r], fill=(210, 232, 255, 95))
    base = Image.alpha_composite(base, dots)

    # Sculptural 3D dual-facet navigation dart (rotated ~22 deg clockwise from straight up)
    DS = S * 2
    def rot_pt(px: float, py: float, deg: float = 24.0) -> tuple[float, float]:
        rad = math.radians(deg)
        rx = px * math.cos(rad) - py * math.sin(rad)
        ry = px * math.sin(rad) + py * math.cos(rad)
        return (DS * 0.486 + rx * DS, DS * 0.50 + ry * DS)

    tip = rot_pt(0.0, -0.295)
    left_wing = rot_pt(-0.235, 0.235)
    right_wing = rot_pt(0.235, 0.235)
    notch = rot_pt(0.0, 0.115)

    # Soft contact drop shadow under dart
    shadow = Image.new("RGBA", (DS, DS), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    off_y = int(DS * 0.025)
    sd.polygon([(p[0], p[1] + off_y) for p in (tip, right_wing, notch, left_wing)], fill=(0, 0, 0, 175))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=int(DS * 0.032)))
    base = Image.alpha_composite(base, shadow.resize((S, S), Image.Resampling.LANCZOS))

    # Colored subtle backlight bloom directly behind dart
    bloom = Image.new("RGBA", (DS, DS), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bloom)
    bd.polygon([tip, notch, left_wing], fill=(10, 132, 255, 90))
    bd.polygon([tip, right_wing, notch], fill=(48, 209, 88, 70))
    bloom = bloom.filter(ImageFilter.GaussianBlur(radius=int(DS * 0.042)))
    base = Image.alpha_composite(base, bloom.resize((S, S), Image.Resampling.LANCZOS))

    # Render sharp dual facets with smooth internal linear shading via numpy masks
    dart_layer = Image.new("RGBA", (DS, DS), (0, 0, 0, 0))

    # Left facet: cool ice-blue frosted sapphire glass
    lm = Image.new("L", (DS, DS), 0)
    ImageDraw.Draw(lm).polygon([tip, notch, left_wing], fill=255)
    lm_arr = np.array(lm, dtype=np.float32) / 255.0

    # Right facet: luminous crisp silver-white titanium
    rm = Image.new("L", (DS, DS), 0)
    ImageDraw.Draw(rm).polygon([tip, right_wing, notch], fill=255)
    rm_arr = np.array(rm, dtype=np.float32) / 255.0

    yy, xx = np.mgrid[0:DS, 0:DS].astype(np.float32) / DS
    g = np.clip((yy - 0.18) / 0.58, 0, 1)

    # Left facet gradient (#DCEEFF -> #439DFF -> #1B68E6)
    l_rgb = np.zeros((DS, DS, 3), dtype=np.float32)
    c_l0 = np.array([220.0, 239.0, 255.0])
    c_l1 = np.array([62.0, 152.0, 255.0])
    c_l2 = np.array([28.0, 112.0, 224.0])
    k1 = np.clip(g * 1.35, 0, 1)[:, :, None]
    k2 = np.clip((g - 0.55) / 0.45, 0, 1)[:, :, None]
    l_rgb = c_l0 * (1 - k1) + c_l1 * k1
    l_rgb = l_rgb * (1 - k2) + c_l2 * k2

    # Right facet gradient (#FFFFFF -> #E6F4FF -> #A5F0C5 hint at tail)
    r_rgb = np.zeros((DS, DS, 3), dtype=np.float32)
    c_r0 = np.array([255.0, 255.0, 255.0])
    c_r1 = np.array([224.0, 240.0, 252.0])
    c_r2 = np.array([150.0, 232.0, 190.0])
    r_rgb = c_r0 * (1 - k1) + c_r1 * k1
    r_rgb = r_rgb * (1 - k2 * 0.55) + c_r2 * (k2 * 0.55)

    combined_rgb = np.zeros((DS, DS, 3), dtype=np.float32)
    combined_a = np.clip(lm_arr + rm_arr, 0, 1)
    for c in range(3):
        combined_rgb[:, :, c] = (l_rgb[:, :, c] * lm_arr + r_rgb[:, :, c] * rm_arr) / np.maximum(combined_a, 1e-4)

    dart_rgba = np.dstack([np.clip(combined_rgb, 0, 255), combined_a * 255.0]).astype(np.uint8)
    dart_layer = Image.fromarray(dart_rgba, mode="RGBA")

    # Crisp specular ridge line along center spine (tip -> notch)
    spine = Image.new("RGBA", (DS, DS), (0, 0, 0, 0))
    spd = ImageDraw.Draw(spine)
    spd.line([tip, notch], fill=(255, 255, 255, 210), width=max(2, int(DS * 0.0045)))
    spd.line([tip, right_wing], fill=(255, 255, 255, 160), width=max(2, int(DS * 0.003)))
    spd.line([tip, left_wing], fill=(180, 224, 255, 175), width=max(2, int(DS * 0.003)))
    dart_layer = Image.alpha_composite(dart_layer, spine)

    # Tip micro star glint
    glint = Image.new("RGBA", (DS, DS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glint)
    gr = int(DS * 0.018)
    gd.ellipse([tip[0] - gr, tip[1] - gr, tip[0] + gr, tip[1] + gr], fill=(255, 255, 255, 235))
    glint = glint.filter(ImageFilter.GaussianBlur(radius=int(DS * 0.012)))
    base = Image.alpha_composite(base, dart_layer.resize((S, S), Image.Resampling.LANCZOS))
    base = Image.alpha_composite(base, glint.resize((S, S), Image.Resampling.LANCZOS))

    return base


def render_glass_card(w: int, h: int, radius: int, accent: tuple[int, int, int],
                      glow_strength: float = 0.24, border_alpha: int = 120) -> Image.Image:
    """Liquid Glass OLED card with subtle radial top aura, delicate specular top edge and crisp border."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    # Obsidian vertical micro-gradient (#181B22 -> #101217)
    t = (y / h)[:, :, None]
    rgb = np.array([25.0, 28.0, 35.0]) * (1 - t) + np.array([15.0, 17.0, 22.0]) * t
    # Subtle tinted top-left ambient glow
    rgb += radial_glow(h, w, w * 0.20, h * 0.16, w * 0.56, h * 0.62, accent, glow_strength, 1.5)
    # Faint balancing sheen at top-right
    rgb += radial_glow(h, w, w * 0.85, h * 0.05, w * 0.45, h * 0.42, (255, 255, 255), 0.045, 1.8)
    # Very gentle top horizontal specular band
    top_spec = np.exp(-(y / (h * 0.065)) ** 2) * 0.075
    rgb += np.array([255.0, 255.0, 255.0])[None, None, :] * top_spec[:, :, None]

    base = Image.fromarray(dither(rgb, 11, 0.55), mode="RGB").convert("RGBA")
    mask = rounded_mask((w, h), radius, scale=4)
    base.putalpha(mask)

    # Crisp 2x-supersampled border + top luminous highlight rim
    bs = 2
    border_layer = Image.new("RGBA", (w * bs, h * bs), (0, 0, 0, 0))
    bd = ImageDraw.Draw(border_layer)
    # Outer subtle colored border
    bd.rounded_rectangle(
        [1, 1, w * bs - 2, h * bs - 2],
        radius=radius * bs - 1,
        outline=(accent[0], accent[1], accent[2], border_alpha),
        width=3,
    )
    # Delicate inner white specular top-edge highlight
    hl = Image.new("RGBA", (w * bs, h * bs), (0, 0, 0, 0))
    hld = ImageDraw.Draw(hl)
    hld.rounded_rectangle(
        [3, 3, w * bs - 4, h * bs - 4],
        radius=radius * bs - 3,
        outline=(255, 255, 255, 72),
        width=2,
    )
    hl_arr = np.array(hl, dtype=np.float32)
    yy = np.linspace(1.0, 0.0, h * bs, dtype=np.float32) ** 2.4
    hl_arr[:, :, 3] *= yy[:, None]
    hl = Image.fromarray(np.clip(hl_arr, 0, 255).astype(np.uint8), mode="RGBA")

    out = Image.alpha_composite(base, border_layer.resize((w, h), Image.Resampling.LANCZOS))
    out = Image.alpha_composite(out, hl.resize((w, h), Image.Resampling.LANCZOS))
    # Re-apply outer clean rounded mask
    r_mask = np.minimum(np.array(out.getchannel("A")), np.array(mask))
    out.putalpha(Image.fromarray(r_mask, mode="L"))
    return out


def render_glass_badge(size: int, radius: int, accent: tuple[int, int, int]) -> Image.Image:
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    t = (y / size)[:, :, None]
    rgb = np.array([accent[0] * 0.24, accent[1] * 0.24, accent[2] * 0.24]) * (1 - t) + \
          np.array([accent[0] * 0.10, accent[1] * 0.10, accent[2] * 0.10]) * t
    rgb += radial_glow(size, size, size * 0.5, size * 0.22, size * 0.65, size * 0.52, accent, 0.34, 1.45)
    rgb += radial_glow(size, size, size * 0.5, size * 0.05, size * 0.6, size * 0.28, (255, 255, 255), 0.13, 1.8)
    base = Image.fromarray(dither(rgb, 21, 0.55), mode="RGB").convert("RGBA")
    mask = rounded_mask((size, size), radius, scale=4)
    base.putalpha(mask)

    bs = 2
    border = Image.new("RGBA", (size * bs, size * bs), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        [1, 1, size * bs - 2, size * bs - 2],
        radius=radius * bs - 1,
        outline=(accent[0], accent[1], accent[2], 175),
        width=3,
    )
    out = Image.alpha_composite(base, border.resize((size, size), Image.Resampling.LANCZOS))
    r_mask = np.minimum(np.array(out.getchannel("A")), np.array(mask))
    out.putalpha(Image.fromarray(r_mask, mode="L"))
    return out


def render_sf_gear(size: int = 128) -> Image.Image:
    """Ultra-clean Apple SF-Symbols style 8-tooth precision gear."""
    S = size * 6
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = S / 2, S / 2
    col = (242, 244, 248, 255)
    num = 8
    r_outer = S * 0.39
    r_inner = S * 0.285
    for i in range(num):
        ang = math.radians(i * 45.0)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        hw_in = S * 0.088
        hw_out = S * 0.064
        p1 = (cx + dx * r_inner * 0.88 + px * hw_in, cy + dy * r_inner * 0.88 + py * hw_in)
        p2 = (cx + dx * r_outer + px * hw_out, cy + dy * r_outer + py * hw_out)
        p3 = (cx + dx * r_outer - px * hw_out, cy + dy * r_outer - py * hw_out)
        p4 = (cx + dx * r_inner * 0.88 - px * hw_in, cy + dy * r_inner * 0.88 - py * hw_in)
        d.polygon([p1, p2, p3, p4], fill=col)
    trim = Image.new("L", (S, S), 0)
    ImageDraw.Draw(trim).ellipse([cx - r_outer * 0.99, cy - r_outer * 0.99, cx + r_outer * 0.99, cy + r_outer * 0.99], fill=255)
    d.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], fill=col)
    hole = S * 0.145
    d.ellipse([cx - hole, cy - hole, cx + hole, cy + hole], fill=(0, 0, 0, 0))
    alpha = np.minimum(np.array(im.getchannel("A")), np.array(trim))
    im.putalpha(Image.fromarray(alpha, mode="L"))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def render_sun(size: int = 128, active: bool = True) -> Image.Image:
    S = size * 6
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = S / 2, S / 2
    if active:
        col = (48, 209, 88, 255)
        r_core = S * 0.175
        d.ellipse([cx - r_core, cy - r_core, cx + r_core, cy + r_core], fill=col)
        rw = max(4, int(S * 0.056))
        r0, r1 = S * 0.265, S * 0.385
        for i in range(8):
            ang = math.radians(i * 45.0)
            p0 = (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
            p1 = (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
            d.line([p0, p1], fill=col, width=rw)
            cr = rw / 2
            for tp in (p0, p1):
                d.ellipse([tp[0] - cr, tp[1] - cr, tp[0] + cr, tp[1] + cr], fill=col)
    else:
        # Clean crescent moon representing power-saving mode
        col = (174, 174, 178, 255)
        r = S * 0.31
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        cr = S * 0.255
        ox, oy = cx + S * 0.135, cy - S * 0.115
        d.ellipse([ox - cr, oy - cr, ox + cr, oy + cr], fill=(0, 0, 0, 0))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def render_banner_bg(w: int = 1600, h: int = 840) -> Image.Image:
    """Apple keynote–grade dark obsidian backdrop with smooth electric blue / emerald / amber aurora ribbons."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = x / w
    ny = y / h
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:, :, 0] = 3.0 + 4.0 * ny
    rgb[:, :, 1] = 6.0 + 8.0 * ny
    rgb[:, :, 2] = 14.0 + 18.0 * (1.0 - np.abs(nx - 0.52))

    # Sweeping ambient aurora ribbons
    wave1 = 0.62 + 0.11 * np.sin(nx * 4.2 + 0.4)
    band1 = np.exp(-((ny - wave1) / 0.22) ** 2)
    rgb += np.array([10.0, 128.0, 255.0])[None, None, :] * (band1 * 0.24)[:, :, None]

    wave2 = 0.72 - 0.10 * np.cos(nx * 3.5 - 0.6)
    band2 = np.exp(-((ny - wave2) / 0.18) ** 2)
    rgb += np.array([48.0, 209.0, 88.0])[None, None, :] * (band2 * 0.17)[:, :, None]

    # Subtle localized hero glows
    rgb += radial_glow(h, w, w * 0.18, h * 0.30, w * 0.36, h * 0.48, (10, 132, 255), 0.24, 1.55)
    rgb += radial_glow(h, w, w * 0.62, h * 0.58, w * 0.34, h * 0.42, (48, 209, 88), 0.16, 1.65)
    rgb += radial_glow(h, w, w * 0.90, h * 0.42, w * 0.24, h * 0.38, (255, 159, 10), 0.14, 1.7)

    # Very subtle top-edge vignette
    vig = 1.0 - 0.30 * np.clip(((nx - 0.5) * 1.6) ** 2 + ((ny - 0.5) * 1.6) ** 2, 0, 1)
    rgb *= vig[:, :, None]

    return Image.fromarray(dither(rgb, 99, 0.9), mode="RGB")


def main() -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    BANNER_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Flagship App Icon
    master_icon = render_app_icon(1024)
    master_icon.save(BANNER_DIR / "app-icon-1024.png", optimize=True)

    # Watch desktop icon (192x192 rounded squircle so it looks sharp on HyperOS circular/squircle launcher)
    watch_icon = master_icon.resize((192, 192), Image.Resampling.LANCZOS)
    watch_icon.save(COMMON / "icon.png", optimize=True)

    # Idle brand badge (120x120 rounded 30px with subtle bright bevel)
    bb = master_icon.resize((120, 120), Image.Resampling.LANCZOS).convert("RGBA")
    bb.putalpha(rounded_mask((120, 120), 30, scale=4))
    rim = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle([1, 1, 238, 238], radius=59, outline=(255, 255, 255, 110), width=3)
    bb = Image.alpha_composite(bb, rim.resize((120, 120), Image.Resampling.LANCZOS))
    bb.save(COMMON / "brand_badge.png", optimize=True)

    # Android mipmaps (square + round)
    mipmaps = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in mipmaps.items():
        mdir = RES / folder
        mdir.mkdir(parents=True, exist_ok=True)
        sq = master_icon.resize((px, px), Image.Resampling.LANCZOS).convert("RGBA")
        sq.putalpha(rounded_mask((px, px), max(8, round(px * 0.225)), scale=4))
        sq.save(mdir / "ic_launcher.png", optimize=True)
        rd = master_icon.resize((px, px), Image.Resampling.LANCZOS).convert("RGBA")
        cm = Image.new("L", (px * 4, px * 4), 0)
        ImageDraw.Draw(cm).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
        rd.putalpha(cm.resize((px, px), Image.Resampling.LANCZOS))
        rd.save(mdir / "ic_launcher_round.png", optimize=True)

    # 2. Liquid Glass OLED Hero Cards (396x292) & Badge Backgrounds (96x96)
    themes = {
        "walk": ((48, 209, 88), 0.26, 138),
        "metro": ((10, 132, 255), 0.28, 148),
        "drive": ((50, 173, 230), 0.25, 138),
        "alert": ((255, 159, 10), 0.30, 185),
        "idle": ((142, 168, 210), 0.14, 96),
    }
    for name, (rgb, glow, ba) in themes.items():
        card = render_glass_card(396, 292, 34, rgb, glow, ba)
        card.save(CARDS / f"card_{name}.png", optimize=True)
        badge = render_glass_badge(96, 26, rgb)
        badge.save(CARDS / f"badge_{name}.png", optimize=True)

    # 3. SF-Symbols style control icons
    render_sf_gear(128).save(COMMON / "settings.png", optimize=True)
    render_sun(128, active=True).save(COMMON / "sun_on.png", optimize=True)
    render_sun(128, active=False).save(COMMON / "sun_off.png", optimize=True)

    # 4. Keynote aurora backdrop
    render_banner_bg(1600, 840).save(BANNER_DIR / "banner-bg.png", optimize=True)

    # 5. Quick visual contact sheet for verification
    sheet = Image.new("RGB", (980, 420), (8, 10, 15))
    sheet.paste(master_icon.resize((220, 220), Image.Resampling.LANCZOS), (24, 24))
    sheet.paste(bb, (270, 24), bb)
    g_ic = render_sf_gear(96)
    s_on = render_sun(96, True)
    s_off = render_sun(96, False)
    sheet.paste(g_ic, (270, 168), g_ic)
    sheet.paste(s_on, (382, 168), s_on)
    sheet.paste(s_off, (494, 168), s_off)
    for i, nm in enumerate(("walk", "metro", "drive", "alert")):
        c = Image.open(CARDS / f"card_{nm}.png").resize((220, 162), Image.Resampling.LANCZOS)
        sheet.paste(c, (24 + i * 238, 250), c)
    sheet.save(BANNER_DIR / "assets-check.png")
    print("VISUAL_ASSETS_DONE")


if __name__ == "__main__":
    main()
