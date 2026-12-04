import math
import pygame
import ui
import os
import random

SW, SH = ui.W // 2, ui.H // 2
SHADOW = (28, 16, 58)
SKIN = (232, 190, 160)

def shade(c, f):
    if f >= 0:
        return tuple(int(v + (255 - v) * f) for v in c)
    return tuple(int(v * (1 + f)) for v in c)

def box(s, x, y, w, h, col):
    pygame.draw.rect(s, shade(col, -0.55), (x, y, w, h))
    pygame.draw.rect(s, col, (x + 1, y + 1, w - 2, h - 3))
    pygame.draw.rect(s, shade(col, 0.35), (x + 1, y + 1, w - 2, 2))
    pygame.draw.rect(s, shade(col, -0.25), (x + 1, y + h - 3, w - 2, 2))
    
def star(s, x, y, c = ui.YELLOW):
    pygame.draw.rect(s, c, (x, y - 1, 1, 3))
    pygame.draw.rect(s, c, (x - 1, y, 3, 1))
    
def cloud(s, x, y, w=40):
    for i, (ox, r) in enumerate(((0, 6), (10, 9), (22, 7), (32, 5))):
        if ox <= w:
            pygame.draw.circle(s, ui.PINK, (x + ox, y), r)
    pygame.draw.rect(s, ui.PINK, (x, y, w, 6))
    pygame.draw.rect(s, ui.CORAL, (x + 4, y - 4, w // 2, 3))
    pygame.draw.rect(s, ui.BLUE, (x, y + 6, w, 3))


def pine(s, x, base, h=36, w=26):
    for i in range(3):
        top = base - h + i * (h // 4)
        bw = w - (2 - i) * 6
        pts = [(x, top), (x + bw // 2, top + h // 2), (x - bw // 2, top + h // 2)]
        pygame.draw.polygon(s, ui.LAV, pts)
        pygame.draw.polygon(s, ui.LAV_DK, [(x, top), (x - bw // 2, top + h // 2), (x - bw // 6, top + h // 2)])
        pygame.draw.line(s, ui.YELLOW, (x, top), (x + bw // 2, top + h // 2), 1)
    pygame.draw.rect(s, (70, 45, 120), (x - 2, base - 2, 4, 6))

_art = {}
_img = {}


def load_art(name):
    if name not in _art:
        _art[name] = pygame.image.load(os.path.join(ui.HERE, "assets", "art", name + ".png")).convert_alpha()
    return _art[name]


def art_bg(room):
    """Your picture, scaled to fit the half-size canvas (park: fit to width)."""
    img = load_art(room.art)
    iw, ih = img.get_size()
    sc = SW / float(iw) if room.art == "park" else min(SW / float(iw), SH / float(ih))
    nw, nh = int(iw * sc), int(ih * sc)
    img = pygame.transform.smoothscale(img, (nw, nh)) if sc < 1 else pygame.transform.scale(img, (nw, nh))
    s = pygame.Surface((SW, SH))
    s.fill(ui.INDIGO_DK)
    s.blit(img, ((SW - nw) // 2, (SH - nh) // 2))
    return s


def sprite_img(name, w, h):
    key = (name, w, h)
    if key not in _img:
        _img[key] = pygame.transform.scale(load_art(name), (max(1, w), max(1, h)))
    return _img[key]

def make_room_bg(room):
    if room.art:
        return art_bg(room)
    s = pygame.Surface((SW, SH))
    f1, f2 = room.floor
    if room.outdoor:
        s.fill(ui.INDIGO_DK)
        for y in range(0, 76, 2):
            c = (46 + y // 6, 27 + y // 8, 91 + y // 3)
            pygame.draw.rect(s, c, (0, y, SW, 2))
        pygame.draw.circle(s, ui.YELLOW, (400, 28), 15)
        pygame.draw.circle(s, shade(ui.YELLOW, -0.12), (395, 24), 3)
        for sx, sy in ((30, 14), (90, 40), (150, 18), (210, 50), (270, 12), (330, 44), (460, 52), (60, 60), (480, 18)):
            star(s, sx, sy)
        cloud(s, 24, 30, 40)
        cloud(s, 168, 22, 30)
        cloud(s, 300, 36, 36)
        for ty in range(76, SH, 16):
            for tx in range(0, SW, 16):
                pygame.draw.rect(s, f2 if ((tx // 16 + ty // 16) % 2) else f1, (tx, ty, 16, 16))
        for i in range(60):
            gx, gy = (i * 73) % SW, 80 + (i * 41) % (SH - 84)
            pygame.draw.rect(s, shade(f1, 0.25), (gx, gy, 2, 1))
        for tx in range(8, SW, 38):
            pine(s, tx, 96, 38 + (tx % 3) * 4, 26)
        pine(s, 12, 310, 44, 30)
        pine(s, 500, 310, 44, 30)
        return s
    for ty in range(75, SH, 16):
        for tx in range(0, SW, 16):
            pygame.draw.rect(s, f2 if ((tx // 16 + ty // 16) % 2) else f1, (tx, ty, 16, 16))
    wall = room.wall
    pygame.draw.rect(s, wall, (0, 0, SW, 75))
    for bx in range(0, SW, 16):
        pygame.draw.rect(s, shade(wall, 0.06), (bx, 0, 1, 75))
    pygame.draw.rect(s, shade(wall, -0.45), (0, 72, SW, 3))
    pygame.draw.rect(s, shade(wall, 0.25), (0, 70, SW, 2))
    d = room.decor
    if d in ("home", "living", "bedroom", "kitchen"):
        for wx in ((190, 320) if d != "kitchen" else (420,)):
            pygame.draw.rect(s, shade(wall, -0.5), (wx - 2, 12, 34, 38))
            pygame.draw.rect(s, ui.INDIGO_DK, (wx, 14, 30, 34))
            star(s, wx + 8, 24)
            star(s, wx + 22, 36)
            pygame.draw.circle(s, ui.YELLOW, (wx + 22, 24), 4)
            pygame.draw.rect(s, shade(wall, 0.4), (wx + 14, 14, 2, 34))
    if d == "living":
        for fx_, fc in ((30, ui.PINK), (60, ui.YELLOW), (90, ui.BLUE)):
            pygame.draw.rect(s, shade(wall, -0.5), (fx_ - 1, 14, 24, 30))
            pygame.draw.rect(s, fc, (fx_, 15, 22, 28))
            pygame.draw.circle(s, ui.CREAM, (fx_ + 11, 29), 5)
    elif d == "bedroom":
        for px_, pc in ((30, ui.PINK), (62, ui.YELLOW)):
            pygame.draw.rect(s, shade(pc, -0.4), (px_ - 1, 14, 26, 34))
            pygame.draw.rect(s, pc, (px_, 15, 24, 32))
            star(s, px_ + 12, 31, ui.INDIGO_DK)
    elif d == "kitchen":
        for cx in range(0, 250, 36):
            pygame.draw.rect(s, shade(wall, 0.15), (cx, 8, 32, 30))
            pygame.draw.rect(s, shade(wall, -0.4), (cx, 8, 32, 30), 1)
            pygame.draw.rect(s, ui.YELLOW, (cx + 26, 22, 2, 5))
    elif d == "library":
        for bx in range(10, SW - 10, 34):
            pygame.draw.rect(s, shade(wall, -0.5), (bx, 10, 32, 56))
            for row in range(3):
                for i in range(6):
                    col = (ui.PINK, ui.BLUE, ui.YELLOW, ui.LAV_LT, ui.CORAL, ui.GOOD)[(i + row + bx // 34) % 6]
                    pygame.draw.rect(s, col, (bx + 2 + i * 5, 12 + row * 17, 4, 14))
        pygame.draw.rect(s, shade(wall, -0.5), (0, 64, SW, 8))
    elif d == "gym":
        cx = SW // 2
        pygame.draw.rect(s, ui.CREAM, (30, 95, SW - 60, SH - 110), 2)
        pygame.draw.line(s, ui.CREAM, (cx, 95), (cx, SH - 16), 2)
        pygame.draw.circle(s, ui.CREAM, (cx, 190), 32, 2)
        pygame.draw.rect(s, ui.CREAM, (cx - 36, 95, 72, 44), 2)
        pygame.draw.rect(s, ui.PINK, (30, 95, SW - 60, 3))
        for i in range(0, SW, 24):
            pygame.draw.rect(s, shade(wall, 0.2), (i, 8, 12, 5))
        for lx in (100, 256, 410):
            pygame.draw.circle(s, ui.YELLOW, (lx, 28), 6)   
    elif d == "hall":
        for lx in range(4, SW, 22):
            if 140 <= lx <= 300 or lx > 420:
                pygame.draw.rect(s, ui.VIOLET, (lx, 18, 18, 52))
                pygame.draw.rect(s, shade(ui.VIOLET, -0.4), (lx, 18, 18, 52), 1)
                for vy in (24, 28, 32):
                    pygame.draw.rect(s, shade(ui.VIOLET, -0.4), (lx + 4, vy, 10, 1))
                pygame.draw.rect(s, ui.YELLOW, (lx + 13, 50, 2, 4))
    elif d == "classroom":
        pygame.draw.circle(s, ui.CREAM, (60, 30), 10)
        pygame.draw.circle(s, shade(wall, -0.5), (60, 30), 10, 2)
        pygame.draw.line(s, shade(wall, -0.6), (60, 30), (60, 24), 1)
        pygame.draw.line(s, shade(wall, -0.6), (60, 30), (65, 30), 1)
        for ax, col in ((380, ui.PINK), (400, ui.YELLOW), (420, ui.CORAL)):
            pygame.draw.rect(s, col, (ax, 14, 14, 18))
    elif d == "bathroom":
        for gx in range(0, SW, 12):
            pygame.draw.rect(s, shade(wall, 0.2), (gx, 0, 1, 70))
        for gy in range(0, 70, 12):
            pygame.draw.rect(s, shade(wall, 0.2), (0, gy, SW, 1))
    elif d == "lunch":
        for px_ in range(20, SW, 28):
            c = (ui.PINK, ui.YELLOW, ui.CORAL, ui.BLUE)[(px_ // 28) % 4]
            pygame.draw.polygon(s, c, [(px_, 10), (px_ + 12, 10), (px_ + 6, 24)])
        pygame.draw.line(s, shade(wall, 0.3), (10, 10), (SW - 10, 10), 1)
    elif d == "guidance":
        for bx in range(300, 460, 11):
            col = (ui.PINK, ui.BLUE, ui.YELLOW, ui.GOOD)[(bx // 11) % 4]
            pygame.draw.rect(s, col, (bx, 20 + (bx % 3) * 2, 8, 44))
        pygame.draw.rect(s, shade(wall, -0.5), (296, 62, 168, 4))
        pygame.draw.circle(s, ui.YELLOW, (130, 30), 8)
    elif d == "coffee":
        pygame.draw.rect(s, (30, 20, 50), (330, 12, 110, 46))
        pygame.draw.rect(s, ui.YELLOW, (330, 12, 110, 46), 2)
        for i in range(4):
            pygame.draw.rect(s, ui.CREAM, (340, 20 + i * 9, 40 + (i % 2) * 20, 2))
        for lx in (120, 220, 420):
            pygame.draw.line(s, shade(wall, 0.3), (lx, 0), (lx, 24), 1)
            pygame.draw.circle(s, ui.YELLOW, (lx, 28), 5)
    return s

def draw_obj(s, o, t):
    x, y, w, h = o.x // 2, o.y // 2, o.w // 2, o.h // 2
    k, c = o.kind, o.color
    if k in ("npcs", "zone", "solid"):
        return
    if k.startswith("img:"):
        s.blit(sprite_img(k[4:], w, h), (x, y))
        return    
    if k == "hoop":
        pygame.draw.rect(s, (30, 16, 56), (x + w // 2 - 1, y - 14, 3, 14))
        pygame.draw.rect(s, ui.CREAM, (x + 6, y - 2, w - 12, 18))
        pygame.draw.rect(s, ui.PINK, (x + w // 2 - 8, y + 4, 16, 10), 2)
        pygame.draw.ellipse(s, ui.CORAL, (x + w // 2 - 9, y + 14, 18, 6), 2)
        return
    if k == "bleachers":
        for i in range(3):
            pygame.draw.rect(s, shade(c, -0.15 * i), (x + i * 4, y + i * 8, w - i * 8, 9))
            pygame.draw.rect(s, shade(c, -0.55), (x + i * 4, y + i * 8 + 8, w - i * 8, 1))
        return
    if k == "willow":
        cx = x + w // 2
        pygame.draw.rect(s, (110, 50, 40), (cx - 3, y + h - 26, 6, 26))
        for i, off in enumerate(range(-w // 2 + 3, w // 2 - 2, 6)):
            hh = h - 22 - abs(off) // 3
            pygame.draw.rect(s, shade(ui.PINK, -0.15), (cx + off, y + abs(off) // 4, 6, hh))
            pygame.draw.rect(s, ui.PINK, (cx + off + 1, y + abs(off) // 4, 4, hh - 3))
            pygame.draw.rect(s, ui.YELLOW, (cx + off + 4, y + abs(off) // 4 + 2, 1, hh - 8))
        return
    if k == "shelter":
        pygame.draw.rect(s, (160, 60, 150), (x, y + 12, w, 5))
        pygame.draw.rect(s, (90, 220, 190), (x + w // 2 - 22, y, 44, 10))
        for px_ in (x + 2, x + w // 2, x + w - 5):
            pygame.draw.rect(s, (160, 60, 150), (px_, y + 12, 3, h - 12))
        pygame.draw.rect(s, (120, 60, 160), (x + 5, y + 19, w // 2 - 7, h - 24))
        pygame.draw.rect(s, (120, 60, 160), (x + w // 2 + 3, y + 19, w // 2 - 8, h - 24))
        for i in range(4):
            pygame.draw.line(s, (190, 120, 210), (x + 8 + i * 12, y + 20), (x + 20 + i * 12, y + 34))
        pygame.draw.rect(s, (160, 60, 150), (x + 10, y + h - 14, w - 20, 3))
        return
    if k == "lamp":
        cx = x + w // 2
        pygame.draw.rect(s, (160, 60, 150), (cx - 2, y, 4, h))
        pygame.draw.rect(s, (160, 60, 150), (cx - 2, y, 14, 3))
        pygame.draw.rect(s, ui.YELLOW, (cx + 8, y + 3, 7, 4))
        pygame.draw.rect(s, (120, 40, 120), (cx - 5, y + h - 3, 10, 3))
        return
    if k == "car":
        pygame.draw.rect(s, shade(c, -0.5), (x, y + h // 2 - 2, w, h // 2 - 4))
        pygame.draw.rect(s, c, (x + 1, y + h // 2, w - 2, h // 2 - 8))
        pygame.draw.polygon(s, c, [(x + w // 4, y + h // 2), (x + w // 3, y + 4), (x + 2 * w // 3, y + 4), (x + 4 * w // 5, y + h // 2)])
        pygame.draw.polygon(s, (90, 90, 190), [(x + w // 3 - 2, y + h // 2 - 1), (x + w // 3 + 2, y + 7), (x + w // 2 - 1, y + 7), (x + w // 2 - 1, y + h // 2 - 1)])
        pygame.draw.polygon(s, (90, 90, 190), [(x + w // 2 + 1, y + h // 2 - 1), (x + w // 2 + 1, y + 7), (x + 2 * w // 3 - 2, y + 7), (x + 3 * w // 4, y + h // 2 - 1)])
        for wx in (x + w // 5, x + 4 * w // 5 - 2):
            pygame.draw.circle(s, (30, 16, 56), (wx + 3, y + h - 8), 6)
            pygame.draw.circle(s, ui.LAV_LT, (wx + 3, y + h - 8), 2)
        pygame.draw.rect(s, ui.YELLOW, (x, y + h // 2 + 2, 3, 4))
        return
    if k == "bush":
        for i in range(0, w - 8, 8):
            pygame.draw.circle(s, ui.LAV, (x + 8 + i, y + h // 2 + (i // 8 % 2) * 2), 9)
        pygame.draw.rect(s, ui.LAV, (x + 4, y + h // 2, w - 8, h // 2))
        for i in range(0, w, 7):
            pygame.draw.rect(s, ui.YELLOW, (x + 3 + i, y + 4 + (i * 3) % (h - 6), 2, 2))
        return
    if k == "deer":
        bw = ui.W // 40
        pygame.draw.ellipse(s, (120, 80, 100), (x + 6, y + 8, w - 14, h - 22))
        for lx in (x + 8, x + w - 14):
            pygame.draw.rect(s, (200, 120, 130), (lx, y + h - 16, 3, 14))
        pygame.draw.rect(s, (200, 120, 130), (x + w - 12, y + 2, 7, 9))
        pygame.draw.line(s, (60, 30, 50), (x + w - 10, y + 2), (x + w - 12, y - 4))
        pygame.draw.line(s, (60, 30, 50), (x + w - 7, y + 2), (x + w - 5, y - 4))
        for dx_ in (10, 16, 22):
            pygame.draw.rect(s, ui.CREAM, (x + dx_, y + 12, 1, 1))
        return
    if k == "rug":
        pygame.draw.rect(s, shade(c, -0.4), (x, y, w, h))
        pygame.draw.rect(s, c, (x + 2, y + 2, w - 4, h - 4))
        pygame.draw.rect(s, ui.PINK, (x + 6, y + 6, w - 12, h - 12), 1)
        pygame.draw.rect(s, ui.YELLOW, (x + 10, y + 10, w - 20, h - 20), 1)
        return
    if k == "shelf":
        box(s, x, y, w, h, c)
        for i, bk in enumerate((ui.PINK, ui.BLUE, ui.YELLOW, ui.LAV_LT, ui.CORAL, ui.GOOD, ui.PINK, ui.BLUE)):
            pygame.draw.rect(s, bk, (x + 4 + i * 8, y + 4, 6, h - 12))
        return
    box(s, x, y, w, h, c)
    if k == "hoop":
        pygame.draw.rect(s, (30, 16, 56), (x + w // 2 - 1, y - 14, 3, 14))
        pygame.draw.rect(s, ui.CREAM, (x + 6, y - 2, w - 12, 18))
        pygame.draw.rect(s, ui.PINK, (x + w // 2 - 8, y + 4, 16, 10), 2)
        pygame.draw.ellipse(s, ui.CORAL, (x + w // 2 - 9, y + 14, 18, 6), 2)
        return
    if k == "bleachers":
        for i in range(3):
            pygame.draw.rect(s, shade(c, -0.15 * i), (x + i * 4, y + i * 8, w - i * 8, 9))
            pygame.draw.rect(s, shade(c, -0.55), (x + i * 4, y + i * 8 + 8, w - i * 8, 1))
        return
    if k == "willow":
        cx = x + w // 2
        pygame.draw.rect(s, (110, 50, 40), (cx - 3, y + h - 26, 6, 26))
        for i, off in enumerate(range(-w // 2 + 3, w // 2 - 2, 6)):
            hh = h - 22 - abs(off) // 3
            pygame.draw.rect(s, shade(ui.PINK, -0.15), (cx + off, y + abs(off) // 4, 6, hh))
            pygame.draw.rect(s, ui.PINK, (cx + off + 1, y + abs(off) // 4, 4, hh - 3))
            pygame.draw.rect(s, ui.YELLOW, (cx + off + 4, y + abs(off) // 4 + 2, 1, hh - 8))
        return
    if k == "shelter":
        pygame.draw.rect(s, (160, 60, 150), (x, y + 12, w, 5))
        pygame.draw.rect(s, (90, 220, 190), (x + w // 2 - 22, y, 44, 10))
        for px_ in (x + 2, x + w // 2, x + w - 5):
            pygame.draw.rect(s, (160, 60, 150), (px_, y + 12, 3, h - 12))
        pygame.draw.rect(s, (120, 60, 160), (x + 5, y + 19, w // 2 - 7, h - 24))
        pygame.draw.rect(s, (120, 60, 160), (x + w // 2 + 3, y + 19, w // 2 - 8, h - 24))
        for i in range(4):
            pygame.draw.line(s, (190, 120, 210), (x + 8 + i * 12, y + 20), (x + 20 + i * 12, y + 34))
        pygame.draw.rect(s, (160, 60, 150), (x + 10, y + h - 14, w - 20, 3))
        return
    if k == "lamp":
        cx = x + w // 2
        pygame.draw.rect(s, (160, 60, 150), (cx - 2, y, 4, h))
        pygame.draw.rect(s, (160, 60, 150), (cx - 2, y, 14, 3))
        pygame.draw.rect(s, ui.YELLOW, (cx + 8, y + 3, 7, 4))
        pygame.draw.rect(s, (120, 40, 120), (cx - 5, y + h - 3, 10, 3))
        return
    if k == "car":
        pygame.draw.rect(s, shade(c, -0.5), (x, y + h // 2 - 2, w, h // 2 - 4))
        pygame.draw.rect(s, c, (x + 1, y + h // 2, w - 2, h // 2 - 8))
        pygame.draw.polygon(s, c, [(x + w // 4, y + h // 2), (x + w // 3, y + 4), (x + 2 * w // 3, y + 4), (x + 4 * w // 5, y + h // 2)])
        pygame.draw.polygon(s, (90, 90, 190), [(x + w // 3 - 2, y + h // 2 - 1), (x + w // 3 + 2, y + 7), (x + w // 2 - 1, y + 7), (x + w // 2 - 1, y + h // 2 - 1)])
        pygame.draw.polygon(s, (90, 90, 190), [(x + w // 2 + 1, y + h // 2 - 1), (x + w // 2 + 1, y + 7), (x + 2 * w // 3 - 2, y + 7), (x + 3 * w // 4, y + h // 2 - 1)])
        for wx in (x + w // 5, x + 4 * w // 5 - 2):
            pygame.draw.circle(s, (30, 16, 56), (wx + 3, y + h - 8), 6)
            pygame.draw.circle(s, ui.LAV_LT, (wx + 3, y + h - 8), 2)
        pygame.draw.rect(s, ui.YELLOW, (x, y + h // 2 + 2, 3, 4))
        return
    if k == "bush":
        for i in range(0, w - 8, 8):
            pygame.draw.circle(s, ui.LAV, (x + 8 + i, y + h // 2 + (i // 8 % 2) * 2), 9)
        pygame.draw.rect(s, ui.LAV, (x + 4, y + h // 2, w - 8, h // 2))
        for i in range(0, w, 7):
            pygame.draw.rect(s, ui.YELLOW, (x + 3 + i, y + 4 + (i * 3) % (h - 6), 2, 2))
        return
    if k == "deer":
        bw = ui.W // 40
        pygame.draw.ellipse(s, (120, 80, 100), (x + 6, y + 8, w - 14, h - 22))
        for lx in (x + 8, x + w - 14):
            pygame.draw.rect(s, (200, 120, 130), (lx, y + h - 16, 3, 14))
        pygame.draw.rect(s, (200, 120, 130), (x + w - 12, y + 2, 7, 9))
        pygame.draw.line(s, (60, 30, 50), (x + w - 10, y + 2), (x + w - 12, y - 4))
        pygame.draw.line(s, (60, 30, 50), (x + w - 7, y + 2), (x + w - 5, y - 4))
        for dx_ in (10, 16, 22):
            pygame.draw.rect(s, ui.CREAM, (x + dx_, y + 12, 1, 1))
        return
    if k == "rug":
        pygame.draw.rect(s, shade(c, -0.4), (x, y, w, h))
        pygame.draw.rect(s, c, (x + 2, y + 2, w - 4, h - 4))
        pygame.draw.rect(s, ui.PINK, (x + 6, y + 6, w - 12, h - 12), 1)
        pygame.draw.rect(s, ui.YELLOW, (x + 10, y + 10, w - 20, h - 20), 1)
        return
    if k == "shelf":
        box(s, x, y, w, h, c)
        for i, bk in enumerate((ui.PINK, ui.BLUE, ui.YELLOW, ui.LAV_LT, ui.CORAL, ui.GOOD, ui.PINK, ui.BLUE)):
            pygame.draw.rect(s, bk, (x + 4 + i * 8, y + 4, 6, h - 12))
        return
    box(s, x, y, w, h, c)
    if k == "bed":
        pygame.draw.rect(s, shade(c, 0.15), (x + 20, y + 4, w - 24, h - 9))
        pygame.draw.rect(s, shade(c, -0.25), (x + 20, y + h // 2, w - 24, 2))
        pygame.draw.rect(s, ui.CREAM, (x + 4, y + 6, 14, h - 16))
        pygame.draw.rect(s, shade(ui.CREAM, -0.2), (x + 4, y + h - 12, 14, 2))
    elif k == "table":
        pygame.draw.rect(s, shade(c, 0.18), (x + 3, y + 5, w - 6, h - 12))
        for px_ in (x + w // 4, x + 3 * w // 4):
            pygame.draw.circle(s, ui.CREAM, (px_, y + h // 2 - 2), 4)
        pygame.draw.rect(s, shade(c, -0.6), (x + 2, y + h - 3, 3, 3))
        pygame.draw.rect(s, shade(c, -0.6), (x + w - 5, y + h - 3, 3, 3))
    elif k == "desk":
        pygame.draw.rect(s, ui.BLUE, (x + 5, y + 5, 12, 8))
        pygame.draw.rect(s, ui.CREAM, (x + 19, y + 6, 10, 7))
        if w > 50:
            pygame.draw.rect(s, ui.YELLOW, (x + w - 12, y + 5, 4, 4))
    elif k == "bus":
        pygame.draw.rect(s, ui.CORAL, (x + 1, y + h // 2, w - 2, 3))
        for i in range(4):
            pygame.draw.rect(s, ui.INDIGO_DK, (x + 8 + i * 22, y + 8, 16, 14))
            pygame.draw.rect(s, ui.BLUE, (x + 9 + i * 22, y + 9, 14, 12))
        for wxx in (x + 14, x + w - 22):
            pygame.draw.circle(s, (30, 16, 56), (wxx + 4, y + h - 2), 6)
            pygame.draw.circle(s, ui.LAV_LT, (wxx + 4, y + h - 2), 2)
        pygame.draw.rect(s, ui.CREAM, (x + w - 5, y + 4, 4, 6))
    elif k == "bench":
        for i in range(1, 3):
            pygame.draw.rect(s, shade(c, -0.35), (x + 2, y + i * (h // 3), w - 4, 1))
    elif k == "counter":
        pygame.draw.rect(s, shade(c, 0.2), (x + 2, y + 3, w - 4, 5))
        pygame.draw.rect(s, ui.CREAM, (x + w - 26, y + 6, 10, 8))
        for tx in range(x + 8, x + w - 40, 22):
            pygame.draw.rect(s, ui.CREAM, (tx, y + 6, 14, 8))
            pygame.draw.rect(s, ui.PINK, (tx + 3, y + 8, 4, 4))
    elif k == "whiteboard":
        for i in range(3):
            pygame.draw.rect(s, (150, 140, 190), (x + 8, y + 5 + i * 5, w - 30 - i * 20, 1))
    elif k == "stall":
        pygame.draw.rect(s, shade(c, -0.3), (x + 6, y + 6, w - 12, h - 12), 1)
        pygame.draw.rect(s, shade(c, -0.3), (x + w // 2, y + 6, 1, h - 12))
        pygame.draw.rect(s, ui.YELLOW, (x + w // 2 - 6, y + h // 2, 3, 3))
    elif k == "sofa":
        pygame.draw.rect(s, shade(c, 0.18), (x + 3, y + 3, w - 6, h // 2))
        pygame.draw.rect(s, shade(c, -0.25), (x + w // 2, y + 3, 1, h // 2))
        pygame.draw.rect(s, shade(c, -0.35), (x, y + 2, 3, h - 4))
        pygame.draw.rect(s, shade(c, -0.35), (x + w - 3, y + 2, 3, h - 4))
    elif k == "sinks":
        for sx in (x + 8, x + w - 26):
            pygame.draw.ellipse(s, (150, 150, 200), (sx, y + 6, 18, 12))
            pygame.draw.rect(s, ui.YELLOW, (sx + 8, y + 3, 2, 3))


PROCEDURAL = ("counselor", "barista", "dad", "kid", "stranger")

def draw_kid(s, fx, fy, shirt):
    pygame.draw.ellipse(s, SHADOW, (fx - 7, fy - 3, 14, 5))
    pygame.draw.rect(s, (52, 42, 96), (fx - 4, fy - 8, 8, 8))
    pygame.draw.rect(s, shirt, (fx - 6, fy - 19, 12, 12))
    pygame.draw.rect(s, shade(shirt, 0.3), (fx - 6, fy - 19, 12, 2))
    pygame.draw.rect(s, SKIN, (fx - 4, fy - 26, 8, 8))
    pygame.draw.rect(s, (90, 60, 50), (fx - 5, fy - 28, 10, 4))
    pygame.draw.rect(s, (30, 16, 56), (fx - 2, fy - 23, 1, 2))
    pygame.draw.rect(s, (30, 16, 56), (fx + 2, fy - 23, 1, 2))

def draw_adult(s, fx, fy, kind):
    cols = {"teacher": ((90, 60, 50), ui.BLUE), "counselor": ((60, 40, 90), ui.GOOD), "barista": ((200, 120, 80), ui.PINK), "dad": ((50, 40, 60), ui.BLUE)}
    hair, shirt = cols.get(kind, ((60, 50, 80), ui.LAV))
    pygame.draw.ellipse(s, SHADOW, (fx - 9, fy - 3, 18, 6))
    pygame.draw.rect(s, (52, 42, 96), (fx - 6, fy - 13, 12, 13))
    pygame.draw.rect(s, shade(shirt, -0.5), (fx - 9, fy - 30, 18, 18))
    pygame.draw.rect(s, shirt, (fx - 8, fy - 29, 16, 16))
    pygame.draw.rect(s, shade(shirt, 0.3), (fx - 8, fy - 29, 16, 2))
    pygame.draw.rect(s, SKIN, (fx - 5, fy - 40, 10, 10))
    pygame.draw.rect(s, hair, (fx - 6, fy - 42, 12, 5))
    pygame.draw.rect(s, (30, 16, 56), (fx - 3, fy - 36, 1, 2))
    pygame.draw.rect(s, (30, 16, 56), (fx + 2, fy - 36, 1, 2))

def draw_sprite(s, name, fx, fy, direction):
    s.blit(ui.sprite(name, direction), (fx - 24, fy - 46))

STARS = ((30, 14), (90, 40), (150, 18), (210, 50), (270, 12), (330, 44), (460, 52), (60, 60), (480, 18), (120, 8), (390, 60), (240, 30))

def twinkle(s, room, t):
    if not room.outdoor:
        return
    for i, (x, y) in enumerate(STARS):
        v = math.sin(t * 2.2 + i * 1.7)
        if v > 0.35:
            star(s, x, y, ui.CREAM)
            if v > 0.85:
                pygame.draw.rect(s, ui.YELLOW, (x - 2, y, 5, 1))
                pygame.draw.rect(s, ui.YELLOW, (x, y - 2, 1, 5))

def draw_scene(s, objs, player, t):
    pname, px, py, facing, bob, moving = player, tremor = player
    items = []
    for o in objs:
        items.append((o.y + o.h, 0, o))
        for n in o.npcs:
            if n[0] in o.hidden_npcs:
                continue
            items.append((o.y + n[2], 1, (o, n)))
    items.append((py, 2, None))
    items.sort(key=lambda it: (it[0], it[1]))
    for _, kind, data in items:
        if kind == 0:
            draw_obj(s, data, t)
        elif kind == 1:
            o, n = data
            fx, fy = o.x + n[1], o.y + n[2]
            if n[0] in PROCEDURAL:
                draw_adult(s, fx // 2, fy // 2, n[0])
            else:
                pygame.draw.ellipse(s, SHADOW, (fx // 2 - 12, fy // 2 - 4, 24, 8))
                d = ui.dir_toward(px - fx, py - fy) if math.hypot(px - fx, py - fy) < 230 else "south"
                nb = 1 if math.sin(t * 2.4 + fx * 0.1) > 0.75 else 0
                draw_sprite(s, n[0], fx // 2, fy // 2, d)
        else:
            pygame.draw.ellipse(s, SHADOW, (int(px) // 2 - 12, int(py) // 2 - 4, 24, 8))
            b = int(abs(math.sin(bob)) * 2) if moving else (1 if math.sin(t * 2.0) > 0.6 else 0)
            tx = ty = 0
            if tremor > 0:
                tx = int(random.uniform(-tremor, tremor) + 0.5)
                ty = int(random.uniform(-tremor, tremor) + 0.5)
            draw_sprite(s, pname, int(px) // 2 + tx, int(py) // 2 - b + ty, facing)
