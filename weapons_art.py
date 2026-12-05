"""Procedural 32x32 pixel art for the weapon pack. Shapes are defined in a rotated (u, v) frame:
u runs from the handle (bottom-left) to the tip (top-right), v is across the weapon."""
import math
from PIL import Image

W = 32
OX, OY = 1.0, 31.0
R2 = math.sqrt(2)


def uv(x, y):
    px, py = x + 0.5 - OX, y + 0.5 - OY
    return (px - py) / R2, (px + py) / R2


def mix(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


def bevel(v, hw, pal):
    """pal = (darkest, dark, mid, light, brightest); light comes from the top-left."""
    t = v / hw if hw else 0
    if t < -0.78: return pal[4]
    if t < -0.15: return pal[3]
    if t < 0.15: return pal[2]
    if t < 0.70: return pal[1]
    return pal[0]


def taper(u, start, end, hw, power=1.4):
    if u <= start: return hw
    if u >= end: return 0
    return hw * (1 - ((u - start) / (end - start)) ** power)


def seg_dist(pu, pv, a, b):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = max(0, min(1, ((pu - ax) * dx + (pv - ay) * dy) / l2)) if l2 else 0
    return math.hypot(pu - (ax + t * dx), pv - (ay + t * dy))


def hsh(x, y):
    return (x * 73856093 ^ y * 19349663) & 0xFFFF


# ------------------------------------------------------------------ palettes
GOLD = ((110, 70, 15), (170, 118, 28), (228, 178, 48), (255, 218, 100), (255, 244, 170))
SILVER = ((110, 130, 165), (165, 186, 214), (214, 227, 245), (240, 246, 255), (255, 255, 255))
WOOD_DK = ((14, 8, 24), (36, 20, 54), (62, 36, 92), (94, 58, 128), (140, 100, 180))
OBS = ((8, 4, 14), (20, 10, 34), (40, 20, 66), (70, 36, 110), (122, 72, 175))
AQUA = ((16, 62, 104), (28, 112, 166), (56, 176, 220), (128, 228, 245), (224, 255, 255))
STEEL = ((80, 100, 140), (140, 165, 200), (200, 220, 242), (234, 244, 255), (255, 255, 255))
DEMON = ((18, 8, 14), (46, 16, 26), (88, 26, 38), (148, 38, 48), (222, 70, 60))
IRON = ((14, 12, 16), (34, 30, 36), (60, 54, 62), (92, 84, 96), (140, 130, 146))


def grip(u, v, base, accent, period=1.7):
    return accent if int(u / period) % 2 == 0 else base


# ------------------------------------------------------------------ weapons
def angel_sword(u, v):
    av = abs(v)
    # gem
    if 8.0 <= u < 10.4 and av < 1.3:
        return (110, 205, 255) if v < 0 else (60, 150, 235)
    # wings
    if 1.0 <= av <= 8.2:
        uc = 9.6 - 0.58 * (av - 1)
        th = max(1.7, 4.4 - 0.36 * (av - 1))
        if abs(u - uc) < th / 2:
            if u > uc + th / 2 - 0.95: return GOLD[3]
            return SILVER[4] if int(av * 0.9) % 2 == 0 else SILVER[2]
    if -0.0 <= u < 2.6 and av < 1.7: return bevel(v, 1.7, GOLD)
    if 2.6 <= u < 8.2 and av < 0.95: return grip(u, v, (150, 105, 40), (236, 200, 90))
    if 8.2 <= u <= 37.6:
        hw = taper(u, 31, 37.6, 2.15, 1.3)
        if av < hw:
            if av < 0.35 and 13 < u < 31: return (200, 235, 255)
            return bevel(v, hw, SILVER)
    return None


def demon_sword(u, v):
    av = abs(v)
    if 8.0 <= u < 10.2 and av < 1.2: return (255, 70, 50) if v < 0 else (190, 30, 30)
    # horns curving toward the tip
    if 1.2 <= av <= 7.4:
        uc = 8.6 + 0.20 * (av - 1) ** 1.6
        th = max(1.0, 3.5 - 0.42 * (av - 1))
        if abs(u - uc) < th / 2:
            return (255, 90, 60) if av > 5.8 else bevel(v, 7.4, DEMON)
    if 0 <= u < 2.6 and av < 1.6: return bevel(v, 1.6, DEMON)
    if 2.6 <= u < 8.2 and av < 1.0: return grip(u, v, (40, 18, 26), (150, 36, 44))
    if 8.2 <= u <= 37.6:
        hw = taper(u, 31, 37.6, 2.4, 1.3)
        if v > 0:
            hw += 0.95 * (((u * 0.95) % 3.0) < 1.3) * (1 if u < 32 else 0)
        if av < hw or (v > 0 and v < hw):
            if abs(v) < 0.5 and 12.5 < u < 33.5:
                return (255, 170, 70) if int(u) % 4 == 0 else (255, 84, 40)
            return bevel(v, max(hw, 1.0), DEMON)
    return None


def shadow_reaper(u, v):
    av = abs(v)
    if 0 <= u < 2.0 and av < 1.2: return bevel(v, 1.2, WOOD_DK)
    if 2.0 <= u <= 31.5 and av < 0.85:
        if 5 <= u <= 13 and int(u) % 3 == 0: return (20, 10, 34)
        return bevel(v, 0.85, WOOD_DK)
    cu, cv = 23.0, -2.0
    du, dv = u - cu, v - cv
    r = math.hypot(du, dv)
    th = math.degrees(math.atan2(-dv, du))
    if -22 <= th <= 138:
        k = (th + 22) / 160.0
        R1 = 11.2
        thick = 0.9 + 3.9 * (1 - k) ** 0.7
        R2_ = R1 - thick
        if R2_ < r < R1:
            t = (r - R2_) / (R1 - R2_)
            if t > 0.86: return (170, 140, 255)
            if t < 0.2: return (130, 230, 255)
            return (52, 30, 96) if t > 0.5 else (84, 52, 140)
    return None


def celestial_staff(u, v):
    av = abs(v)
    if 0 <= u < 2.2 and av < 1.3: return bevel(v, 1.3, GOLD)
    if 2.2 <= u <= 27.5 and av < 0.9:
        if u in (6,) or int(u) in (8, 15, 21): pass
        if int(u) in (7, 14, 20): return (150, 215, 255)
        return bevel(v, 0.9, GOLD)
    cu = 31.4
    du = u - cu
    r = math.hypot(du, v)
    if r < 3.0:
        return mix((255, 255, 255), (170, 215, 255), r / 3.0)
    if 4.3 <= r <= 5.9 and du < 1.4:
        return bevel(v, 5.9, GOLD)
    if av < 0.55 and 3.4 < du < 7.2: return (255, 245, 190)
    if abs(du) < 0.55 and 3.4 < av < 7.0: return (255, 245, 190)
    return None


def poseidons_trident(u, v):
    av = abs(v)
    if 0 <= u < 2.2 and av < 1.3: return bevel(v, 1.3, GOLD)
    if 2.2 <= u < 23.2 and av < 0.95:
        if int(u) in (9, 10, 16, 17): return (60, 190, 215)
        return bevel(v, 0.95, GOLD)
    # crossbar / base of the head
    if 22.4 <= u < 25.0 and av <= 5.6:
        return GOLD[4] if abs(u - 23.7) < 0.7 and av < 4.2 else bevel(v, 5.6, GOLD)
    # centre prong with an arrow-head barb
    if 25.0 <= u <= 38.0:
        hw = taper(u, 32.5, 38.0, 1.05, 1.1)
        if av < hw: return bevel(v, 1.05, AQUA)
        if 31.2 <= u <= 34.6 and av < 0.9 + 1.5 * (1 - (u - 31.2) / 3.4): return bevel(v, 2.4, AQUA)
    # side prongs, plain and slightly shorter
    for sv in (-4.9, 4.9):
        if 25.0 <= u <= 35.0:
            hw = taper(u, 31.5, 35.0, 0.95, 1.1)
            if abs(v - sv) < hw: return bevel(v - sv, 0.95, AQUA)
    return None


def flame_basher(u, v):
    av = abs(v)
    if 0 <= u < 2.4 and av < 1.7:
        return (255, 190, 70) if av < 0.9 else (255, 100, 30)
    if 2.4 <= u < 9.2 and av < 1.15: return grip(u, v, (42, 24, 22), (130, 40, 24), 1.5)
    if 9.2 <= u < 11.8 and av <= 5.3: return (255, 150, 50) if (av > 4.2 and int(u * 2) % 2 == 0) else bevel(v, 5.3, IRON)
    if 11.8 <= u <= 37.5 and av <= 3.75:
        prof = 0.0
        for c, h in ((-2.7, 0.62), (-1.0, 0.8), (0.9, 1.0), (2.7, 0.7)):
            prof = max(prof, h * max(0.0, 1 - abs(v - c) / 1.0))
        ut = 29.0 + 8.0 * prof
        if u <= ut:
            f = (u - 11.8) / 25.0 + 0.16 * math.sin(v * 2.1 + u * 0.55)
            base = mix((96, 14, 8), (255, 130, 24), max(0.0, min(1.0, f * 1.5)))
            if f > 0.62: base = mix(base, (255, 232, 130), min(1.0, (f - 0.62) * 3))
            if av < 0.55: base = mix(base, (255, 240, 170), 0.55)
            t = v / 3.75
            if t < -0.7: base = mix(base, (255, 245, 200), 0.4)
            elif t > 0.72: base = mix(base, (50, 6, 4), 0.5)
            return tuple(base)
    return None


def lightning_katana(u, v):
    av = abs(v)
    if 0 <= u < 1.7 and av < 1.2: return bevel(v, 1.2, GOLD)
    if 1.7 <= u < 9.0 and av < 0.95:
        diamond = (int(u / 1.6) + (1 if v > 0 else 0)) % 2
        return (215, 190, 255) if (diamond and abs(v) < 0.45) else ((74, 40, 128) if diamond else (36, 20, 66))
    if 9.0 <= u < 10.8 and av <= 3.1 and (v / 3.1) ** 2 + ((u - 9.9) / 0.95) ** 2 <= 1.8:
        return bevel(v, 3.1, GOLD)
    if 10.8 <= u <= 37.6:
        vc = 0.006 * (u - 10.8) ** 2
        vv = v - vc
        hw = taper(u, 34, 37.6, 1.6, 1.2)
        if abs(vv) < hw:
            tri = abs(((u / 3.0) % 2.0) - 1.0) * 1.4 - 0.7
            if 12 < u < 35.5 and abs(vv - tri * 0.55) < 0.5:
                return (255, 255, 190) if abs(tri) > 0.55 else (255, 226, 70)
            return bevel(vv, 1.6, STEEL)
    return None


CRACKS = [[(14, -2.6), (18, -0.6), (21, -1.6), (26, 1.6), (30.5, 0.4)],
          [(16, 2.6), (20, 1.3), (24.5, 3.0)],
          [(22, -3.1), (26, -2.2), (29, -3.1)]]


def obsidian_greatsword(u, v):
    av = abs(v)
    if 0 <= u < 3.0 and av < 2.2: return (230, 110, 255) if av < 1.0 else bevel(v, 2.2, OBS)
    if 3.0 <= u < 8.0 and av < 1.15: return grip(u, v, (16, 10, 26), (90, 44, 140), 1.6)
    if 8.0 <= u < 12.2 and av <= 6.6 - 0.55 * abs(u - 10.1) * 1.2:
        if abs(u - 10.1) < 1.0 and av < 1.3: return (240, 120, 255)
        return bevel(v, 6.6, OBS)
    if 12.2 <= u <= 37.6:
        hw = taper(u, 31, 37.6, 4.0, 1.2)
        if av < hw:
            d = min(seg_dist(u, v, c[i], c[i + 1]) for c in CRACKS for i in range(len(c) - 1))
            if d < 0.3: return (255, 190, 255)
            if d < 0.62: return (205, 60, 245)
            return bevel(v, 4.0, OBS)
    return None


WEAPONS = {
    "angel_sword": (angel_sword, (36, 44, 78), [(255, 235, 140)]),
    "demon_sword": (demon_sword, (8, 2, 6), [(255, 90, 50)]),
    "shadow_reaper": (shadow_reaper, (8, 4, 18), [(170, 140, 255), (120, 230, 255)]),
    "celestial_staff": (celestial_staff, (40, 38, 80), [(255, 250, 200), (190, 225, 255)]),
    "poseidons_trident": (poseidons_trident, (6, 28, 52), [(150, 240, 255)]),
    "flame_basher": (flame_basher, (40, 6, 4), [(255, 190, 70), (255, 120, 30)]),
    "lightning_katana": (lightning_katana, (22, 18, 50), [(255, 240, 110)]),
    "obsidian_greatsword": (obsidian_greatsword, (4, 2, 8), [(225, 100, 255)]),
}


def render(fn, outline, sparks):
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    px = img.load()
    for y in range(W):
        for x in range(W):
            c = fn(*uv(x, y))
            if c is not None: px[x, y] = tuple(c) + (255,)
    solid = {(x, y) for y in range(W) for x in range(W) if px[x, y][3]}
    for y in range(W):
        for x in range(W):
            if (x, y) in solid: continue
            if any((x + dx, y + dy) in solid for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = outline + (255,)
    # sparkles: sparse pixels two steps away from the weapon
    for y in range(W):
        for x in range(W):
            if px[x, y][3]: continue
            near = any((x + dx, y + dy) in solid for dx in range(-3, 4) for dy in range(-3, 4))
            if near and hsh(x, y) % 37 == 0:
                px[x, y] = sparks[hsh(y, x) % len(sparks)] + (255,)
    return img


def render_all():
    return {k: render(*v) for k, v in WEAPONS.items()}


if __name__ == "__main__":
    imgs = render_all()
    S = 10
    sheet = Image.new("RGBA", (4 * W * S + 20, 2 * W * S + 12), (44, 44, 54, 255))
    for i, im in enumerate(imgs.values()):
        sheet.alpha_composite(im.resize((W * S, W * S), Image.NEAREST), (4 + (i % 4) * (W * S + 4), 4 + (i // 4) * (W * S + 4)))
    sheet.save("out/weapon_preview.png")
    print("ok")
