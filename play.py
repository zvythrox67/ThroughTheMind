import math
import random

import pygame
import pixel
import ui
import world
from ui import W, H, text, panel, shaky_text

class Wait:
    modal = False
    layer = "none"
    done = False
    result = None

    def update(self, dt, s): pass
    def event(self, e, s): pass
    def draw(self, surf, s): pass
    def cheat(self, s): self.done = True


class Delay(Wait):
    def __init__(self, secs): self.left = secs
    def update(self, dt, s):
        self.left -= dt
        self.done = self.left <= 0


class WaitRoom(Wait):
    def __init__(self, room): self.room, self.goal = room, ("room", room)
    def update(self, dt, s): self.done = s.room_id == self.room and s.travel_state == 0 and not s.leaving
    def cheat(self, s): s.cheat_goto(self.room)


class WaitAction(Wait):
    def __init__(self, action, tag=None):
        self.action, self.tag, self.goal = action, tag, ("action", action, tag)
    def update(self, dt, s):
        for ev in s.events:
            if ev[0] == self.action and (self.tag is None or ev[1] == self.tag):
                s.events.remove(ev)
                self.done = True
                return
    def cheat(self, s): s.events.append([self.action, self.tag, 0.0])


class WaitHome(Wait):
    goal = ("room", "kitchen")
    def update(self, dt, s):
        for ev in s.events[:]:
            if ev[0] == "bus":
                s.events.remove(ev)
                s.travel_to("kitchen", 700, 430)
                self.done = True
                return
        if s.room_id == "kitchen" or (s.travel_state and s.pending is not None and s.pending.to == "kitchen"):
            self.done = True
    def cheat(self, s): s.cheat_goto("kitchen")


class WaitCond(Wait):
    def __init__(self, fn, cheat_fn=None, timeout=None, goal=None):
        self.fn, self.cheat_fn, self.timeout, self.goal = fn, cheat_fn, timeout, goal
    def update(self, dt, s):
        if self.timeout is not None:
            self.timeout -= dt
        if self.fn(s) or (self.timeout is not None and self.timeout <= 0):
            self.done = True
    def cheat(self, s):
        if self.cheat_fn:
            self.cheat_fn(s)
        self.timeout = 0 if self.timeout is not None else None
        self.done = True


class Fade(Wait):
    modal, layer = True, "ui"
    def __init__(self, a, b, secs): self.a, self.b, self.secs, self.t = a, b, secs, 0.0
    def update(self, dt, s):
        self.t += dt
        k = min(1.0, self.t / self.secs)
        s.fade = self.a + (self.b - self.a) * k
        if k >= 1.0:
            self.done = True
    def cheat(self, s):
        s.fade = self.b
        self.done = True


timer_badge = ui.timer_badge


class Bubble(Wait):
    modal, layer = True, "ui"
    def __init__(self, txt, secs=3.0): self.txt, self.secs, self.t = txt, secs, 0.0
    def update(self, dt, s): self.t += dt
    def event(self, e, s):
        if self.t >= self.secs and ((e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN)
                                    or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)):
            self.done = True
    def draw(self, surf, s):
        w = max(260, ui.text_width(self.txt, 40) + 60)
        h = 90
        x = int(max(10, min(W - w - 10, s.px - w / 2)))
        y = int(max(20, s.py - 96 - h - 24))
        ui.panel(surf, (x, y, w, h), (255, 243, 196, 250), 4, (251, 107, 162, 255))
        pygame.draw.polygon(surf, (255, 243, 196),
                            [(x + w // 2 - 14, y + h - 2), (x + w // 2 + 14, y + h - 2), (int(s.px), y + h + 24)])
        text(surf, self.txt, (x + w // 2, y + 18), 40, ui.INDIGO_DK, center=True)
        timer_badge(surf, x + w - 60, y + h - 4, self.secs - self.t, self.t)
    def cheat(self, s): self.done = True


class Say(Wait):
    modal, layer = True, "ui"
    def __init__(self, who, txt, kind=None):
        self.who, self.txt, self.t = who, txt, 0.0
        self.kind = kind or ("zee" if who in ("Zee", "You", "Miku") else "npc")
        self.secs = 2.0 if self.kind == "zee" else 3.0
    def update(self, dt, s):
        self.t += dt
        if self.kind == "npc" and self.t >= self.secs:
            self.done = True
    def event(self, e, s):
        if self.kind == "zee" and self.t >= self.secs and (
                (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN)
                or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)):
            self.done = True
    def draw(self, surf, s):
        lines = ui.wrap(self.txt, 30, W - 220)
        h = 70 + len(lines) * 32
        y = H - 20 - h
        ui.panel(surf, (50, y, W - 100, h), (34, 20, 70, 245))
        text(surf, self.who, (74, y + 12), 32, ui.YELLOW)
        for i, ln in enumerate(lines):
            text(surf, ln, (74, y + 50 + i * 32), 30)
        if self.kind == "zee":
            timer_badge(surf, W - 120, y + h - 30, self.secs - self.t, self.t)
    def cheat(self, s): self.done = True


def _hit(r, pos):
    return r[0] <= pos[0] <= r[0] + r[2] and r[1] <= pos[1] <= r[1] + r[3]


class Choose(Wait):
    modal, layer = True, "ui"
    def __init__(self, who, prompt, options):
        self.who, self.prompt, self.options = who, prompt, options
        self.sel, self.t, self.rects = 0, 0.0, []
    def update(self, dt, s): self.t += dt
    def pick(self, i):
        self.result = i
        self.done = True
    def event(self, e, s):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w): self.sel = (self.sel - 1) % len(self.options)
            elif e.key in (pygame.K_DOWN, pygame.K_s): self.sel = (self.sel + 1) % len(self.options)
            elif e.key == pygame.K_RETURN: self.pick(self.sel)
            elif pygame.K_1 <= e.key <= pygame.K_9 and e.key - pygame.K_1 < len(self.options):
                self.pick(e.key - pygame.K_1)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.rects):
                if _hit(r, e.pos): self.pick(i)
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if _hit(r, e.pos): self.sel = i
    def draw(self, surf, s):
        lines = ui.wrap(self.prompt, 30, W - 220)
        h = 40 + len(lines) * 32 + len(self.options) * 50 + 20
        y = H - 20 - h
        ui.panel(surf, (50, y, W - 100, h), (34, 20, 70, 247))
        text(surf, self.who, (74, y + 10), 30, ui.YELLOW)
        for i, ln in enumerate(lines):
            text(surf, ln, (74, y + 46 + i * 32), 30)
        yy = y + 46 + len(lines) * 32 + 8
        self.rects = []
        for i, o in enumerate(self.options):
            r = (74, yy, W - 148, 42)
            self.rects.append(r)
            pygame.draw.rect(surf, ui.PINK if i == self.sel else (64, 43, 115), r)
            if i == self.sel:
                pygame.draw.rect(surf, ui.YELLOW, r, 2)
            text(surf, "%d.  %s" % (i + 1, o), (r[0] + 14, r[1] + 9), 28)
            yy += 50
    def cheat(self, s): self.pick(0)


def _button(surf, rect, label, size=30, enabled=True, hover=False, color=None):
    x, y, w, h = rect
    fill = (58, 44, 104) if not enabled else (ui.PINK if hover else (color or ui.LAV_DK))
    pygame.draw.rect(surf, ui.INDIGO_DK, (x + 3, y + 5, w, h))
    pygame.draw.rect(surf, fill, rect)
    pygame.draw.rect(surf, (88, 78, 150) if not enabled else (ui.YELLOW if hover else ui.LAV_LT), rect, 3)
    lines = ui.wrap(label, size, w - 16)
    lh = ui.font(size).get_height()
    ty = y + (h - lh * len(lines)) // 2
    for ln in lines:
        text(surf, ln, (x + w // 2, ty), size, ui.TEXT if enabled else (150, 140, 190), center=True)
        ty += lh


class Tutorial(Wait):
    modal, layer = True, "ui"
    STEPS = [
        ("Welcome to Through the Mind! This quick tutorial shows you what is on the screen and what to do.", None),
        ("Move Zee with W A S D or the arrow keys.", "player"),
        ("Walk up to doors, people and objects and press E to use them. A [E] label shows up when you are close enough.", None),
        ("This is your TASK LIST. It shows your next 3 tasks. When you finish one, it disappears.", "tasks"),
        ("The yellow ARROW shows where to go next: a door, the bus, or the thing you need to use.", "arrow"),
        ("These bars are your ENERGY and HEALTH. Tasks, stress and bad nights drain them. At 0 energy you cannot keep going.", "bars"),
        ("Speech bubbles and dialog boxes have a countdown. When it turns into ENTER, press Enter to keep going.", "badge"),
        ("Sometimes anxious pop-ups appear. The screen gets dark and shakes, and everything gets harder. They pass.", None),
        ("Mini-games use the mouse or the keyboard, and each one ends with a result screen about how GAD feels.", None),
        ("Ready? Good luck, Zee!", None)]
    def __init__(self, goal=None):
        self.goal, self.i, self.t = goal, 0, 0.0
        self.skip_rect = (W - 290, 300, 250, 46)
    def update(self, dt, s): self.t += dt
    def event(self, e, s):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_RETURN: self.i += 1
            elif e.key == pygame.K_s: self.done = True
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if _hit(self.skip_rect, e.pos): self.done = True
            else: self.i += 1
        if self.i >= len(self.STEPS): self.done = True
    def draw(self, surf, s):
        if self.i >= len(self.STEPS): return
        txt, what = self.STEPS[self.i]
        rect = None
        if what == "player":
            rect = (int(s.px) - 70, int(s.py) - 130, 140, 150)
        elif what == "tasks":
            rect = s.rect_tasks
        elif what == "bars":
            rect = s.rect_bars
        elif what == "arrow":
            tgt = s.guide_target(self.goal)
            if tgt is not None:
                rect = (tgt.x - 8, tgt.y - 8, tgt.w + 16, tgt.h + 16)
                s.draw_arrow(surf, tgt)
        if rect is not None:
            x, y, w, h = [int(v) for v in rect]
            for r in ((0, 0, W, y), (0, y + h, W, H - y - h), (0, y, x, h), (x + w, y, W - x - w, h)):
                if r[2] > 0 and r[3] > 0:
                    ui.panel(surf, r, (0, 0, 0, 150), 0, None)
            pygame.draw.rect(surf, ui.YELLOW, (x, y, w, h), 4)
        else:
            ui.tint(surf, (0, 0, 0), 0.45)
        ui.panel(surf, (60, 150, W - 120, 190), (34, 20, 70, 250))
        text(surf, "Tutorial   %d / %d" % (self.i + 1, len(self.STEPS)), (84, 164), 28, ui.YELLOW)
        for k, ln in enumerate(ui.wrap(txt, 32, W - 200)):
            text(surf, ln, (84, 204 + k * 36), 32)
        if what == "badge":
            timer_badge(surf, W // 2 - 90, 308, 2, self.t)
            timer_badge(surf, W // 2 + 90, 308, 0, self.t)
        text(surf, "ENTER = next", (84, 306), 28, ui.TEXT)
        _button(surf, self.skip_rect, "Skip tutorial (S)", 26, True, _hit(self.skip_rect, pygame.mouse.get_pos()))
    def cheat(self, s): self.done = True


HINTS = {"lunch_line": "You already have your food.",
         "lunch_table": "Get your food from the lunch line first.",
         "class_desk": "That isn't your next task. Check your task list.",
         "counsel_desk": "Meet your counselor first.",
         "dining": "Check your task list: breakfast isn't next.",
         "bed": "It isn't time to sleep yet."}

ANX_ROOM = ["I can't live like this as a human!", "Why is my heart doing this?",
            "What if I mess this up?", "I don't belong here.", "Breathe... breathe..."]



class PlayScene:

    def __init__(self, app, script_fn=None):
        self.app = app
        self.rng = random.Random()
        self.time = 0.0
        self.stats = {"energy": 100.0, "health": 80.0, "relationship": 60.0, "grades": 70.0, "happiness": 60.0}
        self.tasks = []
        self.room_id = "bedroom"
        self.objs, self.bg = [], None
        self.px, self.py, self.facing, self.bob, self.moving = 340.0, 500.0, "south", 0.0, False
        self.hero = ui.HERO
        self.sleeping = False
        self.small = pygame.Surface((pixel.SW, pixel.SH))
        self.buf = pygame.Surface((W, H))
        self.vigs = {}
        self.events = []
        self.cur = None
        self.finished = False
        if script_fn is None:
            try:
                import script
                script_fn = script.story
            except Exception:
                script_fn = self._demo_script
        self.gen = script_fn(self)
        self.travel_state, self.travel_t, self.pending, self.leaving = 0, 0.0, None, False
        self.fade = 0.0
        self.pulse = 0.0
        self.pulse_on = False
        self.gloom = 0.0
        self.vibe = 0.0
        self.slow = 1.0
        self.anx_rate = 0.0
        self.anx_texts = ANX_ROOM
        self.anx_plain = False
        self.anx_cover = False
        self.anx_timer = 3.0
        self.popups, self.whispers = [], []
        self.dark = 0.0
        self.hit_flag = False
        self.hit_t = 0.0
        self.glitch = 0.0
        self.energy_drain = 0.0
        self.door_lock = False
        self.banner = None
        self.energy_banner = False
        self.flags = {}
        self.block_outside = None
        self.block_attempts = 0
        self.rect_tasks, self.rect_bars = (10, 10, 340, 120), (W - 200, 10, 190, 64)
        self.banner_timer = None
        self.toasts = []
        self.mark_tables = 0.0
        self.start_pos = (0, 0)
        self.esc_t = 0.0
        self.load_room("bedroom", 340, 500)
        self.advance()

    def _demo_script(self, s):
        s.set_tasks(["Look around your room", "Leave your room"])
        yield Say("You", "I should probably get up...")
        yield Tutorial()
        yield Bubble("What if I can't do today?")
        s.done_task("Look around your room")
        yield WaitRoom("hall")
        s.done_task("Leave your room")
        yield Say("You", "Okay. One step at a time.")

    def stat(self, k, d):
        self.stats[k] = max(0.0, min(100.0, self.stats[k] + d))

    def set_tasks(self, lst):
        self.tasks = [[t, False] for t in lst]

    def done_task(self, text_):
        for t in self.tasks:
            if t[0] == text_ and not t[1]:
                t[1] = True
                return

    def fail_task(self, text_):
        for t in self.tasks:
            if t[0] == text_ and t[1] is False:
                t[1] = "F"
                return

    def reset_npcs(self):
        for r in world.ROOMS.values():
            for o in r.objs:
                o.hidden_npcs.clear()

    def guide_target(self, goal=None):
        g = goal or (getattr(self.cur, "goal", None) if self.cur is not None else None)
        if not g:
            return None
        if g[0] == "room":
            return None if self.room_id == g[1] else world.route_step(self.room_id, g[1])
        cands = world.find_objs(g[1], g[2] if len(g) > 2 else None)
        here = [o for r, o in cands if r == self.room_id]
        if here:
            return min(here, key=lambda o: o.dist(self.px, self.py))
        return world.route_step(self.room_id, cands[0][0]) if cands else None

    def draw_arrow(self, surf, o):
        cx = o.x + o.w // 2
        pulse = 1.0 + 0.16 * math.sin(self.time * 6.0)
        bob = math.sin(self.time * 5.0) * 7
        up = o.y < 200
        by = o.y + o.h + 24 + bob if up else o.y - 12 - bob
        sg = -1 if up else 1
        def P(dx, dy, k=1.0):
            return (int(cx + dx * pulse * k), int(by + sg * dy * pulse * k))
        for k, col in ((1.18, ui.INDIGO_DK), (1.0, ui.YELLOW)):
            pygame.draw.polygon(surf, col, [P(-26, -36, k), P(26, -36, k), P(0, 0, k)])
            pygame.draw.polygon(surf, col, [P(-11, -34, k), P(11, -34, k), P(11, -78, k), P(-11, -78, k)])

    def toast(self, t):
        self.toasts.append([t, 0.0])

    def load_room(self, rid, sx, sy):
        self.room_id = rid
        self.objs = list(world.ROOMS[rid].objs)
        self.bg = pixel.make_room_bg(world.ROOMS[rid])
        self.px, self.py = float(sx), float(sy)
        self.start_pos = (self.px, self.py)
        self.near = None

    def add_npc(self, sprite, x, y, tag=None):
        o = world.Obj("", None, x - 30, y - 24, 60, 24, world.LAV, "npcs",
                      deco=True, npcs=[(sprite, 30, 24)], tag=tag)
        self.objs.append(o)
        return o

    def remove_npc(self, o):
        if o in self.objs:
            self.objs.remove(o)

    def travel_to(self, rid, sx, sy):
        class Ex: pass
        ex = Ex()
        ex.to, ex.sx, ex.sy = rid, sx, sy
        self.start_travel(ex)

    def cheat_goto(self, rid):
        spawn = {"kitchen": (525, 480), "bedroom": (340, 500), "hall": (230, 330),
                 "bus_stop": (560, 420), "classroom": (120, 540), "guidance": (200, 540),
                 "lunchroom": (520, 260), "library": (140, 540), "gym": (140, 540)}
        self.load_room(rid, *spawn.get(rid, (500, 400)))
        self.travel_state = 0
        self.leaving = False

    def clear_fx(self):
        self.pulse_on, self.vibe, self.slow = False, 0.0, 1.0
        self.anx_rate, self.anx_plain, self.anx_cover = 0.0, False, False
        self.popups, self.whispers = [], []

    def popup(self, txt=None, life=3.6):
        t_ = txt or self.rng.choice(self.anx_texts)
        base = self.cur is not None and self.cur.layer == "base"
        if not (self.anx_cover or base or self.anx_plain):
            self.popups.append({"t": t_, "dx": self.rng.randint(-70, 70),
                                "dy": -150 - self.rng.randint(0, 40), "anchor": True,
                                "age": 0.0, "life": life, "seed": self.rng.random() * 99, "size": 32})
            return
        w = ui.text_width(t_, 34) + 40
        if self.anx_cover:
            x, y, size = self.rng.randint(180, W - 520), self.rng.randint(150, 360), 46
        else:
            x, y, size = self.rng.randint(30, max(40, W - w - 30)), self.rng.randint(140, 420), 34
        self.popups.append({"t": t_, "x": x, "y": y, "age": 0.0, "life": life,
                            "seed": self.rng.random() * 99, "size": size})

    def fire_whisper(self, sx, sy, txt):
        tx, ty = self.px, self.py - 48
        d = max(1.0, math.hypot(tx - sx, ty - sy))
        self.whispers.append({"x": sx, "y": sy, "vx": (tx - sx) / d * 250,
                              "vy": (ty - sy) / d * 250, "t": txt, "age": 0.0})

    def moved_far(self, dist=60):
        return math.hypot(self.px - self.start_pos[0], self.py - self.start_pos[1]) > dist

    def advance(self, val=None):
        try:
            w = self.gen.send(val) if (self.cur is not None or getattr(self, "_started", False)) else next(self.gen)
            self._started = True
        except StopIteration:
            self.cur, self.finished = None, True
            self.app.show_start()
            return
        self.cur = w if w is not None else Delay(0)

    def cheat_step(self):
        if self.cur is not None:
            try:
                self.cur.cheat(self)
            except TypeError:
                self.cur.cheat()

    def event(self, e):
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if self.esc_t > 0:
                self.app.show_start()
            else:
                self.esc_t = 2.0
                self.toast("Press Esc again to go back to the title screen")
            return
        if self.cur is not None and self.cur.modal:
            self.cur.event(e, self)
            return
        if e.type == pygame.KEYDOWN and e.key == pygame.K_e and self.travel_state == 0 and self.near is not None:
            self.use(self.near)

    def use(self, o):
        if o.exit:
            if self.door_lock:
                self.toast("You're too tired to leave your room.")
                return
            if self.block_outside and o.to == "bus_stop":
                self.toast(self.block_outside)
                self.block_attempts += 1
                return
            self.start_travel(o)
        elif o.action:
            if o.action == "lunch_table" and not self.flags.get("got_food"):
                self.toast(HINTS["lunch_table"])
                return
            if o.action == "bus" and self.block_outside:
                self.toast(self.block_outside)
                self.block_attempts += 1
                return
            self.events.append([o.action, o.tag, 0.0])

    def start_travel(self, ex):
        if self.travel_state == 0:
            self.pending, self.travel_state, self.travel_t, self.leaving = ex, 1, 0.0, True

    def update(self, dt):
        self.time += dt
        self.esc_t = max(0.0, self.esc_t - dt)
        for t in self.toasts:
            t[1] += dt
        self.toasts = [t for t in self.toasts if t[1] < 2.6]
        self.hit_t = max(0.0, self.hit_t - dt)
        self.glitch = max(0.0, self.glitch - dt)
        self.mark_tables = max(0.0, self.mark_tables - dt)
        if self.banner_timer is not None:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        self.pulse += ((1.0 if self.pulse_on else 0.0) - self.pulse) * min(1.0, dt * 3)
        alive = any(True for _ in self.popups)
        self.dark += ((0.4 if (alive or self.hit_t > 0) else 0.0) - self.dark) * min(1.0, dt * 6)
        if self.energy_banner:
            self.banner = "Energy is low: %d" % round(self.stats["energy"])
        if self.energy_drain:
            self.stat("energy", -self.energy_drain * dt)
        for p in self.popups:
            p["age"] += dt
        self.popups = [p for p in self.popups if p["age"] < p["life"]]
        if self.anx_rate > 0:
            self.anx_timer -= dt
            if self.anx_timer <= 0:
                self.anx_timer = 60.0 / self.anx_rate * self.rng.uniform(0.7, 1.3)
                if len(self.popups) < (5 if self.anx_cover else 3):
                    self.popup()
        for w in self.whispers[:]:
            w["x"] += w["vx"] * dt
            w["y"] += w["vy"] * dt
            w["age"] += dt
            if math.hypot(w["x"] - self.px, w["y"] - (self.py - 48)) < 46:
                self.whispers.remove(w)
                self.hit_flag, self.hit_t = True, 0.7
            elif w["age"] > 4:
                self.whispers.remove(w)
        if self.travel_state:
            self.update_travel(dt)
        if self.cur is not None:
            self.cur.update(dt, self)
            if self.cur.done:
                res = self.cur.result
                self.cur = None
                self.advance(res)
        free = self.cur is None or not self.cur.modal
        self.near = None
        if free and self.travel_state == 0:
            self.move(dt)
        for ev in self.events[:]:
            ev[2] += dt
            if ev[2] > 0.6:
                self.events.remove(ev)
                self.toast(HINTS.get(ev[0], "That isn't next. Check your task list."))

    def move(self, dt):
        k = pygame.key.get_pressed()
        dx = (1 if (k[pygame.K_d] or k[pygame.K_RIGHT]) else 0) - (1 if (k[pygame.K_a] or k[pygame.K_LEFT]) else 0)
        dy = (1 if (k[pygame.K_s] or k[pygame.K_DOWN]) else 0) - (1 if (k[pygame.K_w] or k[pygame.K_UP]) else 0)
        self.moving = bool(dx or dy) and not self.sleeping
        if self.moving:
            ln = math.hypot(dx, dy)
            step = 230 * self.slow * dt
            nx, ny = self.px + dx / ln * step, self.py + dy / ln * step
            if not self.blocked(nx, self.py): self.px = nx
            if not self.blocked(self.px, ny): self.py = ny
            x0, y0, x1, y1 = world.ROOMS[self.room_id].bounds
            self.px = max(float(x0), min(float(x1), self.px))
            self.py = max(float(y0), min(float(y1), self.py))
            self.facing = ui.dir_toward(dx, dy)
            self.bob += dt * 12
        else:
            self.bob = 0.0
        best = 46.0
        for o in self.objs:
            if o.deco or (not o.action and not o.exit):
                continue
            d = o.dist(self.px, self.py)
            if d < best:
                best, self.near = d, o

    def blocked(self, x, y):
        l, t, r, b = x - 13, y - 14, x + 13, y
        for o in self.objs:
            if o.exit:
                continue
            if l < o.x + o.w and r > o.x and t < o.y + o.h and b > o.y:
                return True
        return False

    def update_travel(self, dt):
        self.travel_t += dt
        if self.travel_state == 1:
            self.fade = min(1.0, self.travel_t / 0.25)
            if self.travel_t >= 0.25:
                ex = self.pending
                self.load_room(ex.to, ex.sx, ex.sy)
                self.travel_state, self.travel_t = 2, 0.0
        else:
            self.fade = 1.0 - min(1.0, self.travel_t / 0.25)
            if self.travel_t >= 0.25:
                self.travel_state, self.fade, self.leaving = 0, 0.0, False

    def vig(self, color, inner):
        key = (color, inner)
        if key not in self.vigs:
            self.vigs[key] = ui.make_vignette(color, inner)
        return self.vigs[key]

    def draw_world(self, surf):
        self.small.blit(self.bg, (0, 0))
        pixel.twinkle(self.small, world.ROOMS[self.room_id], self.time)
        name, face = ("alien_sleep", "south") if self.sleeping else (self.hero, self.facing)
        py = 556 if self.sleeping else self.py
        px = 150 if self.sleeping else self.px
        pixel.draw_scene(self.small, self.objs,
                         (name, px, py, face, self.bob, self.moving, 0.0), self.time)
        canvas = pygame.transform.scale(self.small, (W, H))
        for o in self.objs:
            if o.label and o.kind not in ("npcs",) and not (
                    o.deco and o.kind in ("bench", "willow", "lamp", "bush", "deer", "car", "rug", "shelter")):
                lines = ui.wrap(o.label, 22, o.w - 6)
                yy = o.y + (o.h - 20 * len(lines)) // 2 if not o.npcs else o.y + o.h - 24
                for ln in lines:
                    text(canvas, ln, (o.x + o.w // 2, yy), 22, ui.CREAM, center=True, shadow=True)
                    yy += 20
        if self.mark_tables > 0:
            for o in self.objs:
                if o.action == "lunch_table":
                    pygame.draw.rect(canvas, ui.BAD, (o.x - 4, o.y - 60, o.w + 8, o.h + 64), 5)
                    text(canvas, "NO", (o.x + o.w // 2, o.y - 56), 40, ui.BAD, center=True, shadow=True)
        surf.blit(canvas, (0, 0))

    def draw(self, screen):
        cur = self.cur
        base_game = cur is not None and cur.layer == "base"
        if base_game:
            cur.draw(self.buf, self)
        else:
            self.draw_world(self.buf)
        amp = self.vibe * (1.0 if (self.popups or self.hit_t > 0) else 0.0) \
              + (10 if self.glitch > 0 else 0.0)
        ox = int(self.rng.uniform(-amp, amp)) if amp > 0 else 0
        oy = int(self.rng.uniform(-amp, amp)) if amp > 0 else 0
        screen.fill((0, 0, 0))
        screen.blit(self.buf, (ox, oy))
        if self.gloom > 0:
            ui.tint(screen, (40, 50, 90), 0.45 * self.gloom)
            gv = self.vig((10, 12, 30), 0.3)
            gv.set_alpha(int(150 * self.gloom))
            screen.blit(gv, (0, 0))
        if self.pulse > 0.01:
            beat = (0.5 + 0.5 * math.sin(self.time * 2.4)) ** 1.5
            pv = self.vig((0, 0, 0), 0.22)
            pv.set_alpha(int(255 * min(1.0, self.pulse * (0.25 + 0.75 * beat))))
            screen.blit(pv, (0, 0))
        if self.dark > 0.01:
            ui.tint(screen, (0, 0, 0), self.dark)
        if self.glitch > 0:
            for _ in range(28):
                y = self.rng.randint(0, H - 8)
                pygame.draw.rect(screen, self.rng.choice(
                    [(0, 255, 255), (255, 0, 120), (255, 255, 0), (20, 20, 20)]),
                    (0, y, W, self.rng.randint(2, 18)))
        for w in self.whispers:
            ui.bubble(screen, w["t"], w["x"], w["y"], 0.55, 1.0, 0.3, self.time, 30)
        for p in self.popups:
            a = max(0.0, min(1.0, min(p["age"] / 0.25, (p["life"] - p["age"]) / 0.5)))
            if p.get("anchor"):
                pw = ui.text_width(p["t"], p["size"]) + 34
                ui.bubble(screen, p["t"], self.px + p["dx"] - pw / 2,
                          max(20, self.py + p["dy"] - p["age"] * 20),
                          a, 2.0 + self.vibe * 0.3, p["seed"], self.time, p["size"])
            elif self.anx_plain:
                shaky_text(screen, p["t"], (p["x"], p["y"]), p["size"], ui.CREAM,
                           2.0 + self.vibe * 0.3, self.time + p["seed"])
            else:
                ui.bubble(screen, p["t"], p["x"], p["y"], a,
                          2.0 + self.vibe * 0.3, p["seed"], self.time, p["size"])
        self.draw_hud(screen, base_game)
        if not base_game and (cur is None or not cur.modal) and self.travel_state == 0:
            tgt = self.guide_target()
            if tgt is not None:
                self.draw_arrow(screen, tgt)
        if cur is not None and cur.layer == "ui":
            cur.draw(screen, self)
        elif not base_game and self.near is not None and (cur is None or not cur.modal) and self.travel_state == 0:
            text(screen, "[E]  " + (self.near.label or "Use"), (W // 2, H - 44), 34, center=True, shadow=True)
        if self.fade > 0:
            ui.tint(screen, (0, 0, 0), self.fade)

    def draw_hud(self, s, base_game):
        if not base_game:
            shown = [t for t in self.tasks if t[1] is not True][:3]
            if shown:
                h = 44 + len(shown) * 28
                self.rect_tasks = (10, 10, 330, h)
                ui.panel(s, self.rect_tasks)
                text(s, "Tasks", (22, 14), 26, ui.YELLOW)
                for i, t in enumerate(shown):
                    failed = t[1] == "F"
                    ln = ui.wrap(("X  " if failed else "-  ") + t[0], 23, 300)[0]
                    text(s, ln, (22, 42 + i * 28), 23, ui.BAD if failed else ui.TEXT)
        self.rect_bars = (W - 200, 10, 190, 62)
        ui.panel(s, self.rect_bars)
        low = self.stats["energy"] < 25 and int(self.time * 3) % 2 == 0
        for i, (lab, key) in enumerate((("Energy", "energy"), ("Health", "health"))):
            yy = 18 + i * 26
            text(s, lab, (W - 190, yy), 20)
            pygame.draw.rect(s, ui.INDIGO, (W - 120, yy + 3, 100, 12))
            v = self.stats[key]
            if v >= 1:
                pygame.draw.rect(s, ui.GOOD if v > 50 else ui.YELLOW if v > 25 else ui.BAD,
                                 (W - 120, yy + 3, max(1, int(v)), 12))
            pygame.draw.rect(s, ui.LAV, (W - 120, yy + 3, 100, 12), 2)
        if low:
            pygame.draw.rect(s, ui.BAD, self.rect_bars, 3)
        if self.banner:
            txt = self.banner if self.banner_timer is None else "%s  %d" % (self.banner, int(math.ceil(self.banner_timer)))
            w = max(420, ui.text_width(txt, 54) + 60)
            ui.panel(s, (W // 2 - w // 2, 104, w, 70), (251, 107, 162, 240), 4, (250, 229, 114, 255))
            shaky_text(s, txt, (W // 2, 116), 54, ui.WHITE, 2.0, self.time, center=True)
        y = H - 130
        for t, age in self.toasts:
            text(s, t, (W // 2, y), 28, ui.YELLOW, center=True, shadow=True)
            y -= 30
