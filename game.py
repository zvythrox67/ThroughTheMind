import random
import math

import pygame
import ui
from ui import W, H, text, panel, shaky_text

CREAM, INDIGO, INDIGO_DK, PINK, YELLOW, LAV, LAV_DK, LAV_LT, GOOD, BAD, CORAL, BLUE, VIOLET = (
    ui.CREAM, ui.INDIGO, ui.INDIGO_DK, ui.PINK, ui.YELLOW, ui.LAV, ui.LAV_DK, ui.LAV_LT, ui.GOOD, ui.BAD, ui.CORAL, ui.BLUE, ui.VIOLET)

def hit(r, pos):
    return r[0] <= pos[0] <= r[0] + r[2] and r[1] <= pos[1] <= r[1] + r[3]

def button(surf, rect, label, size=30, enabled=True, hover=False, color=None):
    x, y, w, h = rect
    fill = (58, 44, 104) if not enabled else (PINK if hover else (color or LAV_DK))
    pygame.draw.rect(surf, INDIGO_DK, (x + 3, y + 5, w, h))
    pygame.draw.rect(surf, fill, rect)
    pygame.draw.rect(surf, (88, 78, 150) if not enabled else (YELLOW if hover else LAV_LT), rect, 3)
    lines = ui.wrap(label, size, w - 16)
    lh = ui.font(size).get_height()
    ty = y + (h - lh * len(lines)) // 2
    for ln in lines:
        text(surf, ln, (x + w // 2, ty), size, ui.TEXT if enabled else (150, 140, 190), center=True)
        ty += lh

class Game:
    modal = True
    layer = "base"
    def __init__(self):
        self.done = False
        self.t = 0.0
        self.result = None 
        self.rng = random.Random()

    def finish(self, result):
        self.done = True
        self.result = result

    def update(self, dt, s):
        self.t += dt
    
    def event(self, e, s):
        pass

    def draw(self, surf, s):
        pass

    def cheat(self):
        self.finish({})

    def mouse(self):
        return pygame.mouse.get_pos()
    
class QAGame(Game):
    def __init__(self, title, asker, questions, coins, cost, good_label="Say something nice", ignore_label="Ignore", fail_line="..."):
        Game.__init__(self)
        self.title, self.asker, self.qs = title, asker, questions
        self.coins0, self.coins, self.cost = coins, coins, cost
        self.i = 0
        self.answered = self.ignored = self.points = 0
        self.fb, self.fb_t = "", 0.0
        self.good_label, self.ignore_label, self.fail_line = good_label, ignore_label, fail_line
        self.g_rect, self.i_rect = (110, 470, 380, 100), (534, 470, 380, 100)

    def choose(self, good):
        if self.fb_t > 0 or self.i >= len(self.qs):
            return
        if good and self.coins >= self.cost:
            self.coins -= self.cost
            self.answered += 1
            self.points += 20
            self.fb = "+20 points"
        else:
            self.ignored += 1
            self.fb = self.fail_line if (good or self.coins < self.cost) else "(ignored)"
        self.fb_t = 0.9
        self.i += 1

    def event(self, e, s):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_1:
                self.choose(True)
            elif e.key == pygame.K_2:
                self.choose(False)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if hit(self.g_rect, e.pos):
                self.choose(True)
            elif hit(self.i_rect, e.pos):
                self.choose(False)

    def update(self, dt, s):
        self.t += dt
        if self.fb_t > 0:
            self.fb_t -= dt
            if self.fb_t <= 0 and self.i >= len(self.qs):
                self.finish({"answered": self.answered, "ignored": self.ignored, "points": self.points, "coins": self.coins})

    def cheat(self):
        self.finish({"answered": 5, "ignored": len(self.qs) - 5, "points": 100, "coins": 10})

    def draw(self, surf, s):
        surf.fill((60, 40, 110))
        for i in range(30):
            pygame.draw.rect(surf, YELLOW, ((i * 197) % W, (i * 89) % 200, 3, 3))
        text(surf, self.title, (W // 2, 18), 44, YELLOW, center=True, shadow=True)
        # coins
        text(surf, "Energy coins", (40, 70), 30)
        pygame.draw.rect(surf, INDIGO_DK, (40, 100, 300, 22))
        pygame.draw.rect(surf, YELLOW if self.coins >= self.cost else PINK, (40, 100, int(300 * self.coins / float(self.coins0)), 22))
        pygame.draw.rect(surf, LAV, (40, 100, 300, 22), 3)
        text(surf, "%d / %d" % (self.coins, self.coins0), (350, 100), 28)
        text(surf, "Question %d of %d" % (min(self.i + 1, len(self.qs)), len(self.qs)), (W - 40, 70), 30, right=True)
        text(surf, "Points: %d" % self.points, (W - 40, 100), 30, GOOD, right=True)
        q = self.qs[min(self.i, len(self.qs) - 1)]
        panel(surf, (110, 150, 800, 260), (255, 243, 196, 245), 4, (251, 107, 162, 255))
        text(surf, self.asker, (134, 164), 32, PINK)
        amp = 0.4 + 2.2 * self.i / float(len(self.qs))
        for k, ln in enumerate(ui.wrap(q[0], 46, 740)):
            shaky_text(surf, ln, (134, 214 + k * 50), 46, INDIGO_DK, amp, self.t)
        can = self.coins >= self.cost
        mx, my = self.mouse()
        button(surf, self.g_rect, "1. %s: \"%s\"  (costs %d coins, +20)" % (self.good_label, q[1], self.cost) if can else
               "1. Not enough energy to answer...", 26, can, can and hit(self.g_rect, (mx, my)))
        button(surf, self.i_rect, "2. %s  (free, 0 points)" % self.ignore_label, 26, True, hit(self.i_rect, (mx, my)), (90, 70, 140))
        if self.fb_t > 0:
            text(surf, self.fb, (W // 2, 425), 40, GOOD if self.fb.startswith("+") else BAD, center=True, shadow=True)


class ClassPicker(Game):
    COURSES = {
        "Advanced (10 pts)": (10, ["AP Calculus", "AP Chemistry", "AP English", "AP History"]),
        "Honors (5 pts)": (5, ["Honors Algebra", "Honors Biology", "Honors English", "Honors Geography"]),
        "Regular (0 pts)": (0, ["Math", "Science", "English", "History"]),
    }

    def __init__(self, points=30, slots=6):
        Game.__init__(self)
        self.points, self.slots = points, slots
        self.picked = []
        self.msg = ""
        self.rects = []
        for ci, (cat, (cost, names)) in enumerate(self.COURSES.items()):
            for ni, n in enumerate(names):
                self.rects.append(((40 + ci * 322, 200 + ni * 72, 300, 60), cat, cost, n))
        self.ok_rect = (362, 560, 300, 60)

    def spent(self):
        return sum(c for _, c, _ in self.picked)

    def event(self, e, s):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1:
            return
        if hit(self.ok_rect, e.pos) and len(self.picked) == self.slots:
            adv = sum(1 for _, c, _ in self.picked if c == 10)
            self.finish({"classes": [(n, cat) for cat, c, n in self.picked], "spent": self.spent(), "adv": adv})
            return
        for r, cat, cost, n in self.rects:
            if hit(r, e.pos):
                item = (cat, cost, n)
                if item in self.picked:
                    self.picked.remove(item)
                    self.msg = ""
                elif len(self.picked) >= self.slots:
                    self.msg = "Your schedule only has %d periods." % self.slots
                elif self.spent() + cost > self.points:
                    self.msg = "Not enough points for that one!"
                else:
                    self.picked.append(item)
                    self.msg = ""

    def cheat(self):
        self.finish({"classes": [("AP Calculus", "Advanced"), ("AP English", "Advanced"), ("AP History", "Advanced"),
                                 ("Math", "Regular"), ("Science", "Regular"), ("English", "Regular")], "spent": 30, "adv": 3})

    def draw(self, surf, s):
        surf.fill((60, 40, 110))
        text(surf, "Pick your classes", (W // 2, 20), 54, YELLOW, center=True, shadow=True)
        text(surf, "Points left: %d / %d        Periods filled: %d / %d" % (self.points - self.spent(), self.points, len(self.picked), self.slots),
             (W // 2, 80), 34, center=True)
        text(surf, "You have %d points. Choose %d classes." % (self.points, self.slots), (W // 2, 118), 28, LAV_LT, center=True)
        for ci, cat in enumerate(self.COURSES):
            text(surf, cat, (40 + ci * 322 + 150, 160), 32, PINK if ci == 0 else YELLOW if ci == 1 else GOOD, center=True)
        mx, my = self.mouse()
        for r, cat, cost, n in self.rects:
            sel = (cat, cost, n) in self.picked
            pygame.draw.rect(surf, INDIGO_DK, (r[0] + 3, r[1] + 5, r[2], r[3]))
            pygame.draw.rect(surf, PINK if sel else (LAV_DK if not hit(r, (mx, my)) else LAV), r)
            pygame.draw.rect(surf, YELLOW if sel else LAV_LT, r, 3)
            text(surf, n + ("  [picked]" if sel else ""), (r[0] + r[2] // 2, r[1] + 16), 30, center=True)
        if self.msg:
            text(surf, self.msg, (W // 2, 520), 30, BAD, center=True)
        button(surf, self.ok_rect, "Confirm schedule", 32, len(self.picked) == self.slots, hit(self.ok_rect, (mx, my)))


ICONS = ["apple", "star", "key", "book", "heart", "moon", "bell", "leaf"]


def draw_icon(surf, kind, cx, cy, r, bg=CREAM):
    if kind == "apple":
        pygame.draw.circle(surf, (210, 50, 70), (cx, cy + 4), r)
        pygame.draw.rect(surf, (90, 50, 30), (cx - 2, cy - r - 4, 4, 10))
        pygame.draw.ellipse(surf, (80, 200, 120), (cx + 2, cy - r - 4, 18, 10))
    elif kind == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        pygame.draw.polygon(surf, (250, 200, 40), pts)
        pygame.draw.polygon(surf, (180, 120, 20), pts, 3)
    elif kind == "key":
        pygame.draw.circle(surf, (230, 180, 40), (cx - r // 2, cy), r // 2 + 4, 6)
        pygame.draw.rect(surf, (230, 180, 40), (cx - r // 4, cy - 4, r + 8, 8))
        pygame.draw.rect(surf, (230, 180, 40), (cx + r - 4, cy, 6, 14))
    elif kind == "book":
        pygame.draw.rect(surf, (70, 90, 200), (cx - r, cy - r + 6, r * 2, r * 2 - 10))
        pygame.draw.rect(surf, CREAM, (cx - r + 6, cy - r + 12, r * 2 - 12, r * 2 - 22))
        pygame.draw.rect(surf, (70, 90, 200), (cx - 2, cy - r + 6, 4, r * 2 - 10))
    elif kind == "heart":
        pygame.draw.circle(surf, PINK, (cx - r // 2, cy - 4), r // 2 + 4)
        pygame.draw.circle(surf, PINK, (cx + r // 2, cy - 4), r // 2 + 4)
        pygame.draw.polygon(surf, PINK, [(cx - r + 2, cy), (cx + r - 2, cy), (cx, cy + r)])
    elif kind == "moon":
        pygame.draw.circle(surf, YELLOW, (cx, cy), r)
        pygame.draw.circle(surf, bg, (cx + r // 2, cy - r // 4), int(r * 0.85))
    elif kind == "bell":
        pygame.draw.polygon(surf, (240, 160, 60), [(cx - r, cy + r - 6), (cx - r // 2, cy - r + 4), (cx + r // 2, cy - r + 4), (cx + r, cy + r - 6)])
        pygame.draw.circle(surf, (120, 70, 20), (cx, cy + r), 6)
    elif kind == "leaf":
        pygame.draw.ellipse(surf, (70, 190, 100), (cx - r, cy - r // 2, r * 2, r))
        pygame.draw.line(surf, (30, 110, 60), (cx - r, cy + r // 3), (cx + r, cy - r // 3), 3)

class MemoryObjects(Game):

    def __init__(self, popups=2, show_time=7.0, fail=False, cover=False):
        Game.__init__(self)
        self.items = ICONS[:]
        self.rng.shuffle(self.items)
        self.show_time, self.fail, self.cover = show_time, fail, cover
        self.phase = "show"
        self.slots = [None] * 8
        self.tray = ICONS[:]
        self.rng.shuffle(self.tray)
        self.sel = None
        self.place_t = 0.0
        self.popups = []
        self.pending = sorted(self.rng.uniform(2.0, 18.0) for _ in range(popups))
        self.closed = 0
        self.msgs = ["Did I get them right?", "Everyone is faster than me.", "What if I forget?", "They're all watching my paper.", "I'm going to fail.", "Why is my heart so loud?", "Stop shaking!", "I can't focus!", "My stomach hurts", "I wanna go home", "What is wrong with me!?", "What is I mess up?", "What if-"]
        self.cells = [(150 + (i % 4) * 190, 170 + (i // 4) * 170, 170, 150) for i in range(8)]
        self.done_rect = (362, 560, 300, 56)

    def event(self, e, s):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1:
            return
        if self.popups:
            p = self.popups[-1]
            if hit((p["x"] + p["w"] - 36, p["y"] + 6, 30, 30), e.pos):
                self.popups.pop()
                self.closed += 1
            return
        if self.phase != "place":
            return
        for i, r in enumerate(self.cells):
            if hit(r, e.pos):
                if self.slots[i] is not None:
                    self.tray.append(self.slots[i])
                    self.slots[i] = None
                elif self.sel is not None:
                    self.slots[i] = self.sel
                    self.tray.remove(self.sel)
                    self.sel = None
                return
        for k, name in enumerate(self.tray):
            if hit((60 + k * 112, 470, 100, 100), e.pos):
                self.sel = name
                return
        if hit(self.done_rect, e.pos) and all(v is not None for v in self.slots):
            self.end()

    def end(self):
        correct = sum(1 for a, b in zip(self.slots, self.items) if a == b)
        if self.fail:
            correct = min(correct, 2)
        self.finish({"correct": correct, "time": self.place_t, "popups": self.closed})

    def update(self, dt, s):
        self.t += dt
        if self.phase == "show":
            if self.t >= self.show_time:
                self.phase = "place"
        elif not self.popups:
            self.place_t += dt
            while self.pending and self.place_t >= self.pending[0]:
                self.pending.pop(0)
                w, h = (520, 300) if self.cover else (380, 170)
                x = self.rng.randint(120, W - w - 120) if not self.cover else 250
                y = self.rng.randint(140, 400) if not self.cover else 150
                self.popups.append({"x": x, "y": y, "w": w, "h": h, "t": self.rng.choice(self.msgs)})
            if self.place_t > 34:
                self.end()

    def cheat(self):
        self.finish({"correct": 4, "time": 20.0, "popups": 2})

    def draw(self, surf, s):
        surf.fill((70, 48, 120))
        text(surf, "Memory test", (W // 2, 16), 50, YELLOW, center=True, shadow=True)
        if self.phase == "show":
            text(surf, "Memorize the objects: %d" % math.ceil(max(0, self.show_time - self.t)), (W // 2, 74), 40, center=True)
            for i, r in enumerate(self.cells):
                pygame.draw.rect(surf, CREAM, r)
                pygame.draw.rect(surf, PINK, r, 4)
                draw_icon(surf, self.items[i], r[0] + r[2] // 2, r[1] + r[3] // 2, 44)
        else:
            text(surf, "Put the objects back in the same order", (W // 2, 74), 36, center=True)
            for i, r in enumerate(self.cells):
                pygame.draw.rect(surf, (90, 70, 150), r)
                pygame.draw.rect(surf, LAV_LT, r, 3)
                if self.slots[i]:
                    draw_icon(surf, self.slots[i], r[0] + r[2] // 2, r[1] + r[3] // 2, 44, (90, 70, 150))
            for k, name in enumerate(self.tray):
                r = (60 + k * 112, 470, 100, 100)
                pygame.draw.rect(surf, CREAM, r)
                pygame.draw.rect(surf, YELLOW if name == self.sel else PINK, r, 4)
                draw_icon(surf, name, r[0] + 50, r[1] + 50, 34)
            button(surf, self.done_rect, "Done", 34, all(v is not None for v in self.slots), False)
        for p in self.popups:
            panel(surf, (p["x"], p["y"], p["w"], p["h"]), (255, 243, 196, 250), 4, (251, 107, 162, 255))
            pygame.draw.rect(surf, PINK, (p["x"] + p["w"] - 36, p["y"] + 6, 30, 30))
            text(surf, "X", (p["x"] + p["w"] - 21, p["y"] + 9), 30, ui.WHITE, center=True)
            for k, ln in enumerate(ui.wrap(p["t"], 40, p["w"] - 40)):
                shaky_text(surf, ln, (p["x"] + 22, p["y"] + 60 + k * 44), 40, INDIGO_DK, 2.0, self.t)


FOODS = ["Pizza", "Salad", "Burger", "Apple", "Soup"]


def draw_food(surf, name, cx, cy):
    pygame.draw.circle(surf, CREAM, (cx, cy), 46)
    pygame.draw.circle(surf, PINK, (cx, cy), 46, 4)
    if name == "Pizza":
        pygame.draw.polygon(surf, (250, 200, 80), [(cx - 26, cy - 20), (cx + 26, cy - 20), (cx, cy + 30)])
        for dx, dy in ((-8, -10), (8, -10), (0, 8)):
            pygame.draw.circle(surf, (200, 40, 60), (cx + dx, cy + dy), 5)
    elif name == "Salad":
        pygame.draw.ellipse(surf, (80, 190, 110), (cx - 28, cy - 8, 56, 34))
        pygame.draw.circle(surf, (230, 60, 60), (cx - 8, cy - 6), 7)
        pygame.draw.circle(surf, (250, 200, 50), (cx + 10, cy - 8), 6)
    elif name == "Burger":
        pygame.draw.ellipse(surf, (220, 150, 70), (cx - 28, cy - 24, 56, 24))
        pygame.draw.rect(surf, (90, 50, 30), (cx - 28, cy - 6, 56, 10))
        pygame.draw.rect(surf, (80, 190, 90), (cx - 28, cy + 4, 56, 6))
        pygame.draw.ellipse(surf, (220, 150, 70), (cx - 28, cy + 8, 56, 18))
    elif name == "Apple":
        pygame.draw.circle(surf, (210, 50, 70), (cx, cy + 4), 24)
        pygame.draw.rect(surf, (90, 50, 30), (cx - 2, cy - 26, 4, 10))
    else:
        pygame.draw.ellipse(surf, (240, 150, 60), (cx - 28, cy - 4, 56, 32))
        pygame.draw.line(surf, (200, 200, 220), (cx - 8, cy - 8), (cx - 8, cy - 22), 3)
        pygame.draw.line(surf, (200, 200, 220), (cx + 8, cy - 8), (cx + 8, cy - 22), 3)


class FoodPick(Game):
    def __init__(self, fail=False):
        Game.__init__(self)
        self.fail = fail
        self.target = self.rng.choice(FOODS)
        self.items = []
        for n in FOODS:
            a = self.rng.uniform(0, 6.28)
            sp = self.rng.uniform(420, 560) * (1.4 if fail else 1.0)
            self.items.append({"n": n, "x": self.rng.uniform(100, W - 100), "y": self.rng.uniform(200, H - 100), "vx": math.cos(a) * sp, "vy": math.sin(a) * sp})
        self.wrong = 0
        self.limit = 8.0 if fail else 18.0
        self.words = ["Hurry up!", "What if I pick wrong?", "Everyone is waiting.", "Just choose!", "They're annoyed.", "Why can't I decide?", "I'm falling behind!", "I can't concentrate!"]
        self.bg = []
        self.bg_t = 0.0
        self.sw_t = 3.0

    def update(self, dt, s):
        self.t += dt
        for it in self.items:
            it["x"] += it["vx"] * dt
            it["y"] += it["vy"] * dt
            if it["x"] < 60 or it["x"] > W - 60:
                it["vx"] = -it["vx"]
                it["x"] = max(60, min(W - 60, it["x"]))
            if it["y"] < 150 or it["y"] > H - 60:
                it["vy"] = -it["vy"]
                it["y"] = max(150, min(H - 60, it["y"]))
        self.bg_t -= dt
        if self.bg_t <= 0:
            self.bg_t = 0.7
            self.bg = [(self.rng.choice(self.words), self.rng.randint(20, W - 300), self.rng.randint(130, H - 40)) for _ in range(6)]
        if self.fail:
            self.sw_t -= dt
            if self.sw_t <= 0:
                self.sw_t = 2.5
                self.target = self.rng.choice(FOODS)
        if self.t >= self.limit:
            self.finish({"win": False, "wrong": self.wrong, "time": self.t})

    def event(self, e, s):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for it in reversed(self.items):
                if math.hypot(e.pos[0] - it["x"], e.pos[1] - it["y"]) < 52:
                    if it["n"] == self.target and not self.fail:
                        self.finish({"win": True, "wrong": self.wrong, "time": self.t})
                    else:
                        self.wrong += 1
                        if self.wrong >= 3:
                            self.finish({"win": False, "wrong": self.wrong, "time": self.t})
                    return

    def cheat(self):
        self.finish({"win": False, "wrong": 3, "time": 9.0})

    def draw(self, surf, s):
        surf.fill((88, 62, 150))
        for t, x, y in self.bg:
            text(surf, t, (x, y), 30, (150, 120, 210))
        pygame.draw.rect(surf, INDIGO_DK, (0, 0, W, 120))
        text(surf, "Zee wants to eat:  %s" % self.target, (W // 2, 24), 56, YELLOW, center=True, shadow=True)
        text(surf, "Click it!   Mistakes: %d/3        Time: %d" % (self.wrong, max(0, math.ceil(self.limit - self.t))), (W // 2, 84), 30, center=True)
        for it in self.items:
            draw_food(surf, it["n"], int(it["x"]), int(it["y"]))


class ScrambleGame(Game):
    SENTS = [("Hi! I'm Mia, What's your name?", "Hi, my name is Zee."),
             ("Cool! Do you like this school so far?", "Yes I do"),
             ("Is it your first day? You seem nervous.", "Yes, It's my frist day, so I'm a little bit nervous."),
             ("Do you want to hang out sometime?", "Maybe we could sit together at lunch tomorrow if you want."),
             ("Yes of course! Anyway I gotta go", "See ya!")]

    def __init__(self, fail=False):
        Game.__init__(self)
        self.fail = fail
        self.i = 0
        self.ok = self.timeouts = 0
        self.limit = 3.0 if fail else 7.0
        self.start_round()

    def start_round(self):
        self.q, self.ans = self.SENTS[self.i]
        self.words = self.ans.split(" ")
        self.order = list(range(len(self.words)))
        self.rng.shuffle(self.order)
        self.chosen = []
        self.phase, self.pt, self.flash = "show", 0.0, 0.0
        self.chips = []
        for k, wi in enumerate(self.order):
            wdt = ui.text_width(self.words[wi], 36) + 30
            self.chips.append([wi, wdt])

    def layout(self):
        x, y, out = 60, 330, []
        for wi, wdt in self.chips:
            if wi in self.chosen:
                continue
            if x + wdt > W - 60:
                x, y = 60, y + 70
            out.append((wi, (x, y, wdt, 56)))
            x += wdt + 14
        return out

    def advance(self, ok):
        if ok:
            self.ok += 1
        else:
            self.timeouts += 1
        self.i += 1
        if self.i >= len(self.SENTS):
            self.finish({"correct": self.ok, "timeouts": self.timeouts})
        else:
            self.start_round()

    def update(self, dt, s):
        self.t += dt
        self.pt += dt
        self.flash = max(0.0, self.flash - dt)
        if self.phase == "show" and self.pt >= (0.8 if self.fail else 2.4):
            self.phase, self.pt = "play", 0.0
        elif self.phase == "play" and self.pt >= self.limit:
            self.advance(False)

    def event(self, e, s):
        if self.phase != "play" or e.type != pygame.MOUSEBUTTONDOWN or e.button != 1:
            return
        for wi, r in self.layout():
            if hit(r, e.pos):
                if wi == len(self.chosen):
                    self.chosen.append(wi)
                    if len(self.chosen) == len(self.words):
                        self.advance(True)
                else:
                    self.flash = 0.4
                    self.chosen = []
                return

    def cheat(self):
        self.finish({"correct": 2, "timeouts": 2})

    def draw(self, surf, s):
        surf.fill((70, 48, 120))
        text(surf, "Making conversation", (W // 2, 14), 48, YELLOW, center=True, shadow=True)
        text(surf, "Sentence %d of %d" % (self.i + 1, len(self.SENTS)), (W // 2, 66), 28, LAV_LT, center=True)
        panel(surf, (110, 100, 800, 90), (255, 243, 196, 245), 4, (251, 107, 162, 255))
        text(surf, "Mia: \"%s\"" % self.q, (134, 130), 38, INDIGO_DK)
        if self.phase == "show":
            text(surf, "Remember your reply:", (W // 2, 230), 30, center=True)
            for k, ln in enumerate(ui.wrap(self.ans, 46, 840)):
                text(surf, ln, (W // 2, 280 + k * 50), 46, YELLOW, center=True, shadow=True)
        else:
            left = max(0.0, self.limit - self.pt)
            pygame.draw.rect(surf, INDIGO_DK, (110, 210, 800, 14))
            pygame.draw.rect(surf, GOOD if left > 2 else PINK, (110, 210, int(800 * left / self.limit), 14))
            text(surf, " ".join(self.words[i] for i in self.chosen), (W // 2, 250), 40, GOOD, center=True)
            for wi, r in self.layout():
                button(surf, r, self.words[wi], 34, True, hit(r, self.mouse()))
            if self.flash > 0:
                text(surf, "Wrong order! Start again.", (W // 2, 560), 40, BAD, center=True, shadow=True)


class CheckGame(Game):
    def __init__(self, fail=False):
        Game.__init__(self)
        r = self.rng
        self.qs = []
        for i in range(5):
            if i % 2 == 0:
                a, b = r.randint(12, 49), r.randint(12, 49)
                self.qs.append(("%d + %d" % (a, b), a + b))
            else:
                a, b = r.randint(3, 9), r.randint(6, 12)
                self.qs.append(("%d x %d" % (a, b), a * b))
        self.q, self.input, self.state = 0, "", "answer"
        self.rechecks = self.trusted = self.correct = self.q_checks = 0
        self.msg, self.fail = "", fail
        self.limit = 40.0 if fail else 70.0

    def event(self, e, s):
        if e.type != pygame.KEYDOWN or self.done:
            return
        if self.state == "answer":
            if pygame.K_0 <= e.key <= pygame.K_9 and len(self.input) < 4:
                self.input += chr(e.key)
            elif e.key == pygame.K_BACKSPACE:
                self.input = self.input[:-1]
            elif e.key == pygame.K_RETURN and self.input:
                self.state, self.msg = "decide", ""
        else:
            if e.key == pygame.K_r:
                self.rechecks += 1
                self.q_checks += 1
                ok = int(self.input) == self.qs[self.q][1]
                self.msg = "Re-checking... same answer. It was right. (The doubt will come back.)" if ok else "Re-checking... something looks off. Maybe change it?"
                self.state = "answer"
                if not ok:
                    self.input = ""
            elif e.key == pygame.K_SPACE:
                if int(self.input) == self.qs[self.q][1]:
                    self.correct += 1
                if self.q_checks == 0:
                    self.trusted += 1
                self.q += 1
                self.input, self.q_checks, self.msg, self.state = "", 0, "", "answer"
                if self.q >= len(self.qs):
                    self.end()

    def end(self):
        self.finish({"correct": self.correct, "rechecks": self.rechecks, "trusted": self.trusted, "time": self.t})

    def update(self, dt, s):
        self.t += dt
        if self.t > self.limit:
            self.end()

    def cheat(self):
        self.finish({"correct": 3, "rechecks": 5, "trusted": 1, "time": 50.0})

    def draw(self, surf, s):
        surf.fill(CREAM)
        for y in range(120, H, 36):
            pygame.draw.line(surf, (190, 175, 235), (0, y), (W, y), 1)
        pygame.draw.line(surf, PINK, (110, 0), (110, H), 3)
        text(surf, "Perfect worksheet: no mistakes allowed", (150, 20), 40, VIOLET)
        if self.q >= len(self.qs):
            return
        text(surf, "Question %d of %d     Time left: %d" % (self.q + 1, len(self.qs), max(0, int(self.limit - self.t))), (150, 66), 30, (90, 90, 130))
        text(surf, self.qs[self.q][0] + " = ?", (150, 150), 92, INDIGO)
        pygame.draw.rect(surf, ui.WHITE, (150, 280, 260, 70))
        pygame.draw.rect(surf, VIOLET, (150, 280, 260, 70), 4)
        text(surf, self.input + ("_" if self.state == "answer" and int(self.t * 2) % 2 == 0 else ""), (170, 292), 66, INDIGO)
        if self.state == "decide":
            panel(surf, (150, 390, 724, 140), (46, 27, 91, 245))
            text(surf, "What if it's wrong? What if it's not PERFECT?", (180, 405), 40, YELLOW)
            text(surf, "R  =  re-check it        SPACE  =  trust yourself and move on", (180, 470), 32)
        elif self.msg:
            text(surf, self.msg, (150, 400), 28, PINK)
        else:
            text(surf, "Type your answer, then press Enter.", (150, 400), 28, LAV_DK)
        text(surf, "Re-checks: %d" % self.rechecks, (W - 40, 66), 30, PINK, right=True)


class FocusGame(Game):
    def __init__(self):
        Game.__init__(self)
        self.px = W / 2
        self.items = []
        self.spawn = 0.0
        self.good = self.good_total = self.hits = 0
        self.stun = self.flash = 0.0
        self.facing = "east"
        self.texts = ["What if I fail?", "Did I say something weird today?", "Everyone is smarter than me.", "I can't concentrate!", "What if Mom is mad?"]
        self.facts = ["Mitochondria are the powerhouse of the cell.", "Water is made of hydrogen and oxygen.", "Force equals mass times acceleration.",
                      "Photosynthesis turns sunlight into sugar.", "A noun is a person, place or thing.", "The Earth orbits the Sun.",
                      "DNA carries genetic information.", "Energy cannot be created or destroyed.", "Table salt is sodium chloride.",
                      "A metaphor compares two things directly.", "Gravity pulls objects together.", "Atoms have protons and neutrons."]
        self.dur = 24.0

    def update(self, dt, s):
        self.t += dt
        k = pygame.key.get_pressed()
        dx = (1 if (k[pygame.K_d] or k[pygame.K_RIGHT]) else 0) - (1 if (k[pygame.K_a] or k[pygame.K_LEFT]) else 0)
        if dx:
            self.facing = "east" if dx > 0 else "west"
        self.px = max(80, min(W - 80, self.px + dx * 320 * (0.4 if self.stun > 0 else 1) * dt))
        self.stun = max(0.0, self.stun - dt)
        self.flash = max(0.0, self.flash - dt)
        self.spawn -= dt
        if self.spawn <= 0 and self.t < self.dur - 2:
            self.spawn = 0.45
            cloud = self.rng.random() < 0.72
            if not cloud:
                self.good_total += 1
            self.items.append({"x": self.rng.uniform(80, W - 80), "y": -30.0, "vy": self.rng.uniform(220, 300), "cloud": cloud, "txt": self.rng.choice(self.texts)})
        for it in self.items[:]:
            it["y"] += it["vy"] * dt
            if abs(it["x"] - self.px) < 60 and H - 200 < it["y"] < H - 70:
                self.items.remove(it)
                if it["cloud"]:
                    self.hits += 1
                    self.stun = self.flash = 0.8
                else:
                    self.good += 1
            elif it["y"] > H:
                self.items.remove(it)
        if self.t >= self.dur:
            score = min(0.3, self.good / max(1.0, float(self.good_total)))
            self.finish({"score": score, "hits": self.hits, "good": self.good, "total": self.good_total})

    def cheat(self):
        self.finish({"score": 0.2, "hits": 9, "good": 3, "total": 12})

    def draw(self, surf, s):
        surf.fill((104, 82, 170))
        pygame.draw.rect(surf, INDIGO, (0, H - 60, W, 60))
        text(surf, "Homework: stay focused!  (A / D to move)", (W // 2, 20), 40, YELLOW, center=True, shadow=True)
        for it in self.items:
            x, y = int(it["x"]), int(it["y"])
            if it["cloud"]:
                for ox in (-18, 0, 18):
                    pygame.draw.circle(surf, PINK, (x + ox, y), 20)
                text(surf, it["txt"], (x, y + 28), 22, CREAM, center=True, shadow=True)
            else:
                pygame.draw.rect(surf, GOOD, (x - 28, y - 20, 56, 40))
                text(surf, "A+", (x, y - 8), 28, INDIGO_DK, center=True)
        img = ui.sprite(ui.HERO, self.facing, 3)
        surf.blit(img, (int(self.px - img.get_width() / 2), H - 60 - img.get_height() + 10))
        if self.flash > 0:
            ui.tint(surf, PINK, self.flash)
        text(surf, "Caught %d     Distractions %d" % (self.good, self.hits), (W // 2, 70), 32, ui.CREAM, center=True, shadow=True)

class VoiceGame(Game):
    def __init__(self, fail=False):
        Game.__init__(self)
        self.tremor = 2.6 if fail else 1.9
        self.x = self.v = self.in_zone = self.spike = 0.0
        self.next_spike = 4.0
        self.dur = 20.0

    def update(self, dt, s):
        self.t += dt
        k = pygame.key.get_pressed()
        dx = (1 if (k[pygame.K_d] or k[pygame.K_RIGHT]) else 0) - (1 if (k[pygame.K_a] or k[pygame.K_LEFT]) else 0)
        self.next_spike -= dt
        if self.next_spike <= 0:
            self.spike, self.next_spike = 1.5, self.rng.uniform(4, 6)
        self.spike = max(0.0, self.spike - dt)
        kk = self.tremor * (2.0 if self.spike > 0 else 1.0)
        self.v += self.rng.uniform(-1, 1) * kk * dt * 6 + dx * dt * 5.5
        self.v *= max(0.0, 1 - 0.9 * dt)
        self.x = max(-1.2, min(1.2, self.x + self.v * dt))
        if abs(self.x) < 0.22:
            self.in_zone += dt
        if self.t >= self.dur:
            self.finish({"score": self.in_zone / self.dur})

    def cheat(self):
        self.finish({"score": 0.35})

    def draw(self, surf, s):
        surf.fill((18, 14, 28))
        mx = W // 2 + self.x * 300
        wide = 1.0 + (0.5 if self.spike > 0 else 0.0)
        for i in range(9):
            ui.draw_eye(surf, 110 + i * 100, 110 + (i % 2) * 40, 26 * wide, 0.9, mx, 380)
        pygame.draw.polygon(surf, INDIGO, [(W // 2 - 60, 200), (W // 2 + 60, 200), (W // 2 + 220, H), (W // 2 - 220, H)])
        pygame.draw.rect(surf, (176, 112, 120), (W // 2 - 90, 520, 180, 90))
        img = ui.sprite(ui.HERO, "north", 3)
        surf.blit(img, (W // 2 - img.get_width() // 2, 400))
        pygame.draw.rect(surf, INDIGO, (W // 2 - 330, 300, 660, 40))
        pygame.draw.rect(surf, LAV, (W // 2 - 330, 300, 660, 40), 3)
        zw = int(0.44 * 300)
        pygame.draw.rect(surf, GOOD, (W // 2 - zw, 304, zw * 2, 32))
        pygame.draw.circle(surf, YELLOW if abs(self.x) < 0.22 else PINK, (int(mx), 320), 18)
        text(surf, "Present to the class: keep your voice steady (A / D or arrows)", (W // 2, 262), 32, center=True)
        text(surf, "%d s" % max(0, int(self.dur - self.t)), (W - 30, 20), 32, right=True)
        text(surf, "Steady: %d%%" % round(100 * self.in_zone / max(0.1, self.t)), (30, 20), 32)


class BedPopups(Game):
    LINES = ["Get out of bed!", "You have homework!", "If you don't do it, you'll fall behind.", "Everyone else is already done.",
             "You're wasting time.", "You'll fail and it will be YOUR fault.", "Get UP!", "Why can't you just do it?"]

    def __init__(self):
        Game.__init__(self)
        self.pops = []
        self.next = 0.5
        self.btn = (362, 540, 300, 64)

    def update(self, dt, s):
        self.t += dt
        self.next -= dt
        if self.next <= 0 and len(self.pops) < 14:
            self.next = 0.7
            self.pops.append((self.rng.choice(self.LINES), self.rng.randint(40, W - 420), self.rng.randint(110, 460)))

    def event(self, e, s):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and len(self.pops) >= 7 and hit(self.btn, e.pos):
            self.finish({})
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE) and len(self.pops) >= 7:
            self.finish({})

    def cheat(self):
        self.finish({})

    def draw(self, surf, s):
        surf.fill((24, 16, 48))
        img = ui.sprite("alien_lying", "south", 4)
        surf.blit(img, (W // 2 - img.get_width() // 2, H // 2 - 90))
        text(surf, "You try to sleep instead...", (W // 2, 18), 44, ui.TEXT, center=True)
        for t, x, y in self.pops:
            ui.bubble(surf, t, x, y, 1.0, 2.5, x * 0.01, self.t, 30)
        if len(self.pops) >= 7:
            button(surf, self.btn, "Get up and do it", 32, True, hit(self.btn, self.mouse()))


class CardMatch(Game):
    def __init__(self):
        Game.__init__(self)
        names = ICONS[:]
        self.cards = names + names
        self.rng.shuffle(self.cards)
        self.flipped, self.matched, self.wait = [], set(), 0.0
        self.rects = [(140 + (i % 4) * 190, 130 + (i // 4) * 120, 170, 105) for i in range(16)]
        self.limit = 70.0
        self.moves = 0

    def event(self, e, s):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1 or self.wait > 0:
            return
        for i, r in enumerate(self.rects):
            if hit(r, e.pos) and i not in self.matched and i not in self.flipped and len(self.flipped) < 2:
                self.flipped.append(i)
                if len(self.flipped) == 2:
                    self.moves += 1
                    a, b = self.flipped
                    if self.cards[a] == self.cards[b]:
                        self.matched |= {a, b}
                        self.flipped = []
                    else:
                        self.wait = 0.8
                return

    def update(self, dt, s):
        self.t += dt
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.flipped = []
        if len(self.matched) == 16 or self.t > self.limit:
            self.finish({"matches": len(self.matched) // 2, "moves": self.moves})

    def cheat(self):
        self.finish({"matches": 6, "moves": 14})

    def draw(self, surf, s):
        surf.fill((70, 48, 120))
        text(surf, "Help around the house: match the cards", (W // 2, 16), 44, YELLOW, center=True, shadow=True)
        text(surf, "Time: %d      Pairs: %d / 8" % (max(0, int(self.limit - self.t)), len(self.matched) // 2), (W // 2, 70), 30, center=True)
        for i, r in enumerate(self.rects):
            up = i in self.flipped or i in self.matched
            pygame.draw.rect(surf, CREAM if up else LAV_DK, r)
            pygame.draw.rect(surf, GOOD if i in self.matched else PINK, r, 4)
            if up:
                draw_icon(surf, self.cards[i], r[0] + r[2] // 2, r[1] + r[3] // 2, 32)
            else:
                text(surf, "?", (r[0] + r[2] // 2, r[1] + 24), 56, LAV_LT, center=True)


class WhackMole(Game):
    THOUGHTS = ["I'll fail", "They hate me", "I can't do this", "What if...", "I'm so tired", "I'm a weirdo", "Everyone is staring", "Why me?"]

    def __init__(self):
        Game.__init__(self)
        self.holes = [(190 + (i % 3) * 290, 190 + (i // 3) * 140) for i in range(9)]
        self.cur = None
        self.cur_t = 0.0
        self.next = 0.5
        self.hits = self.misses = 0
        self.dur = 30.0
        self.txt = ""

    def update(self, dt, s):
        self.t += dt
        if self.cur is not None:
            self.cur_t -= dt
            if self.cur_t <= 0:
                self.cur = None
                self.misses += 1
                self.next = 0.3
        else:
            self.next -= dt
            if self.next <= 0:
                self.cur = self.rng.randrange(9)
                self.cur_t = 1.1
                self.txt = self.rng.choice(self.THOUGHTS)
        if self.t >= self.dur:
            self.finish({"hits": self.hits, "misses": self.misses})

    def event(self, e, s):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.cur is not None:
            hx, hy = self.holes[self.cur]
            if math.hypot(e.pos[0] - hx, e.pos[1] - (hy - 20)) < 80:
                self.hits += 1
                self.cur = None
                self.next = 0.25

    def cheat(self):
        self.finish({"hits": 12, "misses": 8})

    def draw(self, surf, s):
        surf.fill((38, 30, 70))
        text(surf, "Whack the negative thoughts!", (W // 2, 16), 46, YELLOW, center=True, shadow=True)
        text(surf, "Hits: %d    Missed: %d    Time: %d" % (self.hits, self.misses, max(0, int(self.dur - self.t))), (W // 2, 70), 30, center=True)
        for i, (hx, hy) in enumerate(self.holes):
            pygame.draw.ellipse(surf, (20, 12, 40), (hx - 80, hy, 160, 50))
            if self.cur == i:
                pygame.draw.circle(surf, PINK, (hx, hy - 10), 56)
                pygame.draw.circle(surf, YELLOW, (hx, hy - 10), 56, 4)
                for k, ln in enumerate(ui.wrap(self.txt, 24, 100)):
                    text(surf, ln, (hx, hy - 30 + k * 22), 24, ui.WHITE, center=True)


class Shooter(Game):
    THOUGHTS = ["failure", "weirdo", "alone", "what if", "stupid", "tired", "can't", "everyone hates you"]

    def __init__(self):
        Game.__init__(self)
        self.x, self.y = W / 2, H - 90
        self.bullets, self.enemies = [], []
        self.spawn, self.cool = 0.0, 0.0
        self.kills, self.lives, self.target = 0, 5, 22
        self.inv = 0.0

    def update(self, dt, s):
        self.t += dt
        k = pygame.key.get_pressed()
        dx = (1 if (k[pygame.K_d] or k[pygame.K_RIGHT]) else 0) - (1 if (k[pygame.K_a] or k[pygame.K_LEFT]) else 0)
        dy = (1 if (k[pygame.K_s] or k[pygame.K_DOWN]) else 0) - (1 if (k[pygame.K_w] or k[pygame.K_UP]) else 0)
        self.x = max(40, min(W - 40, self.x + dx * 380 * dt))
        self.y = max(300, min(H - 50, self.y + dy * 380 * dt))
        self.cool -= dt
        self.inv = max(0.0, self.inv - dt)
        if k[pygame.K_SPACE] and self.cool <= 0:
            self.cool = 0.22
            self.bullets.append([self.x, self.y - 40])
        self.spawn -= dt
        if self.spawn <= 0:
            self.spawn = max(0.35, 0.9 - self.t * 0.01)
            self.enemies.append({"x": self.rng.uniform(60, W - 60), "y": -30.0, "vy": self.rng.uniform(90, 170), "t": self.rng.choice(self.THOUGHTS)})
        for b in self.bullets:
            b[1] -= 620 * dt
        self.bullets = [b for b in self.bullets if b[1] > -20]
        for en in self.enemies[:]:
            en["y"] += en["vy"] * dt
            for b in self.bullets[:]:
                if abs(b[0] - en["x"]) < 50 and abs(b[1] - en["y"]) < 28:
                    self.bullets.remove(b)
                    if en in self.enemies:
                        self.enemies.remove(en)
                        self.kills += 1
                    break
            else:
                if abs(self.x - en["x"]) < 46 and abs(self.y - en["y"]) < 40 and self.inv <= 0:
                    self.lives -= 1
                    self.inv = 1.2
                    self.enemies.remove(en)
                elif en["y"] > H:
                    self.enemies.remove(en)
        if self.lives <= 0:
            self.lives, self.kills, self.enemies, self.t = 5, 0, [], 0.0
        if self.kills >= self.target:
            self.finish({"kills": self.kills})

    def cheat(self):
        self.finish({"kills": 22})

    def draw(self, surf, s):
        surf.fill((10, 8, 30))
        for i in range(60):
            pygame.draw.rect(surf, ui.CREAM, ((i * 197) % W, int((i * 91 + self.t * (40 + i % 5 * 20)) % H), 2, 2))
        text(surf, "Shoot the thoughts and escape!   SPACE = fire", (W // 2, 14), 36, YELLOW, center=True, shadow=True)
        text(surf, "Escaped thoughts: %d / %d     Lives: %d" % (self.kills, self.target, self.lives), (W // 2, 54), 30, center=True)
        for en in self.enemies:
            x, y = int(en["x"]), int(en["y"])
            pygame.draw.ellipse(surf, (200, 40, 80), (x - 46, y - 18, 92, 36))
            pygame.draw.ellipse(surf, (255, 120, 150), (x - 22, y - 28, 44, 24))
            text(surf, en["t"], (x, y - 8), 22, ui.WHITE, center=True)
        for b in self.bullets:
            pygame.draw.rect(surf, YELLOW, (int(b[0]) - 3, int(b[1]), 6, 18))
        if self.inv <= 0 or int(self.t * 12) % 2 == 0:
            img = ui.sprite(ui.HERO, "north", 2)
            surf.blit(img, (int(self.x) - img.get_width() // 2, int(self.y) - img.get_height() // 2))


class ResultScreen(Game):

    def __init__(self, title, rows, desc, bars=True, kind="normal", bullets=None):
        Game.__init__(self)
        self.title, self.rows, self.desc, self.bars, self.kind, self.bullets = title, rows, desc, bars, kind, bullets or []

    def update(self, dt, s):
        self.t += dt

    def event(self, e, s):
        if self.t > 1.2 and ((e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER if hasattr(pygame, "K_KP_ENTER") else pygame.K_RETURN))
                             or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)):
            self.finish({})

    def cheat(self):
        self.finish({})

    def draw(self, surf, s):
        surf.fill((0, 0, 0) if self.kind == "faint" else (40, 26, 80))
        text(surf, self.title, (W // 2, 24), 60, YELLOW if self.kind != "faint" else BAD, center=True, shadow=True)
        y = 110
        for label, val in self.rows:
            text(surf, label, (90, y), 36)
            text(surf, str(val), (520, y), 36, YELLOW)
            y += 46
        for b in self.bullets:
            text(surf, "-  " + b, (90, y), 34)
            y += 46
        if self.bars and s is not None:
            bx = 600
            by = 110
            names = (("Energy", "energy", False), ("Health", "health", False), ("Relationship", "relationship", False),
                     ("Grades", "grades", False), ("Happiness", "happiness", False))
            for name, key, bad in names:
                ui.bar(surf, bx, by, name, s.stats[key], bad, 170)
                by += 40
        panel(surf, (60, 470, W - 120, 100), (20, 12, 44, 240))
        for k, ln in enumerate(ui.wrap(self.desc, 28, W - 170)[:3]):
            text(surf, ln, (84, 484 + k * 28), 28, ui.TEXT)
        if self.t > 1.2:
            text(surf, "Press ENTER to continue", (W // 2, 590), 34, YELLOW, center=True)


class TextCard(Game):

    def __init__(self, lines, secs=2.5, need_enter=False, bg=(0, 0, 0)):
        Game.__init__(self)
        self.lines, self.secs, self.need_enter, self.bg = lines, secs, need_enter, bg

    def update(self, dt, s):
        self.t += dt
        if not self.need_enter and self.t >= self.secs:
            self.finish({})

    def event(self, e, s):
        if self.need_enter and self.t > 1.0 and ((e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN) or e.type == pygame.MOUSEBUTTONDOWN):
            self.finish({})

    def cheat(self):
        self.finish({})

    def draw(self, surf, s):
        surf.fill(self.bg)
        y = H // 2 - 30 * len(self.lines)
        for i, ln in enumerate(self.lines):
            text(surf, ln, (W // 2, y + i * 62), 60 if i == 0 else 34, YELLOW if i == 0 else ui.TEXT, center=True, shadow=True)
        if self.need_enter and self.t > 1.0:
            text(surf, "Press ENTER", (W // 2, H - 70), 34, ui.TEXT, center=True)


class VideoCard(TextCard):

    def __init__(self, name):
        import os
        TextCard.__init__(self, ["Video: " + name, "(your video goes here)", "Put it at assets/video/%s.mp4 and install opencv-python" % name],
                          need_enter=True, bg=(18, 10, 40))
        self.cap = None
        self.frame = None
        path = os.path.join(ui.HERE, "assets", "video", name + ".mp4")
        try:
            import cv2 
            if os.path.exists(path):
                self.cv2 = cv2
                self.cap = cv2.VideoCapture(path)
        except Exception:
            self.cap = None

    def update(self, dt, s):
        self.t += dt
        if self.cap is not None:
            ok, fr = self.cap.read()
            if not ok:
                self.finish({})
                return
            fr = self.cv2.cvtColor(fr, self.cv2.COLOR_BGR2RGB)
            img = pygame.image.frombuffer(fr.tobytes(), (fr.shape[1], fr.shape[0]), "RGB")
            self.frame = pygame.transform.scale(img, (W, H))

    def draw(self, surf, s):
        if self.frame is not None:
            surf.blit(self.frame, (0, 0))
            text(surf, "ENTER = skip", (W - 20, H - 40), 26, ui.TEXT, right=True, shadow=True)
        else:
            TextCard.draw(self, surf, s)
