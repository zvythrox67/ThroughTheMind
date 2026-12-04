"""Rooms for the story. All drawn in code (see pixel.py). Logic coordinates are 1024x640.
Keep x<270,y<170 free (HUD). NPC sprites come from the character folders in assets/."""

WOOD = (222, 160, 140)
WOOD_DK = (176, 112, 120)
PINK = (251, 107, 162)
CORAL = (255, 152, 154)
LAV = (142, 105, 230)
LAV_LT = (190, 160, 245)
BLUE = (86, 97, 211)
YELLOW = (250, 229, 114)
CREAM = (255, 243, 196)
GREEN = (120, 222, 178)
GRAY = (196, 190, 230)
RED = (206, 70, 80)


class Obj:
    def __init__(self, label, action, x, y, w, h, color, kind="box", deco=False, exit=False, npcs=None, tag=None):
        self.label, self.action, self.tag = label, action, tag
        self.x, self.y, self.w, self.h = x, y, w, h
        self.color, self.kind = color, kind
        self.deco, self.exit = deco, exit
        self.npcs = npcs or []
        self.to = None
        self.via = None
        self.minutes = 0
        self.sx = self.sy = 0
        self.hidden_npcs = set()

    @staticmethod
    def exit_to(label, to, sx, sy, x, y, w, h):
        o = Obj(label, None, x, y, w, h, (150, 100, 90), kind="door", exit=True)
        o.to, o.sx, o.sy = to, sx, sy
        return o

    def dist(self, px, py):
        cx = max(self.x, min(px, self.x + self.w))
        cy = max(self.y, min(py, self.y + self.h))
        return ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5


class Room:
    def __init__(self, rid, name, floor, wall, outdoor=False, decor=""):
        self.id, self.name, self.floor, self.wall = rid, name, floor, wall
        self.outdoor, self.decor = outdoor, decor
        self.art = None
        self.bounds = (50, 190, 974, 600)
        self.objs = []

    def add(self, label, action, x, y, w, h, color, kind="box", npcs=None, tag=None):
        o = Obj(label, action, x, y, w, h, color, kind, npcs=npcs, tag=tag)
        self.objs.append(o)
        return o

    def deco(self, label, x, y, w, h, color, kind="box", npcs=None):
        o = Obj(label, None, x, y, w, h, color, kind, deco=True, npcs=npcs)
        self.objs.append(o)
        return o

    def door(self, label, to, sx, sy, x, y, w, h):
        self.objs.append(Obj.exit_to(label, to, sx, sy, x, y, w, h))


ROOMS = {}


def _room(rid, name, floor, wall, outdoor=False, decor=""):
    r = Room(rid, name, floor, wall, outdoor, decor)
    ROOMS[rid] = r
    return r


def _build():
    br = _room("bedroom", "Zee's bedroom", ((86, 60, 138), (78, 54, 128)), (56, 40, 108), decor="bedroom")
    br.add("Bed", "bed", 60, 440, 200, 110, PINK, "bed")
    br.add("Desk", "desk", 800, 200, 170, 80, WOOD, "desk")
    br.deco("Bookshelf", 420, 110, 150, 46, WOOD_DK, "shelf")
    br.deco("Rug", 380, 330, 240, 90, (120, 84, 170), "rug")
    br.door("Stairs (down)", "kitchen", 525, 480, 450, 545, 150, 70)

    kt = _room("kitchen", "Downstairs", ((120, 92, 150), (112, 84, 142)), (72, 52, 120), decor="kitchen")
    kt.add("Dining table", "dining", 360, 220, 200, 80, CORAL, "table", npcs=[("mother", 245, 74)])
    kt.deco("Counter", 100, 110, 260, 46, WOOD, "counter")
    kt.deco("Fridge", 800, 100, 80, 60, GRAY, "box")
    kt.deco("Sofa", 120, 380, 170, 70, LAV_LT, "sofa")
    kt.door("Stairs (up)", "bedroom", 525, 480, 450, 545, 150, 70)
    kt.door("Front door", "bus_stop", 110, 420, 930, 430, 70, 120)

    bs = _room("bus_stop", "Bus stop", ((58, 47, 125), (52, 41, 116)), None, outdoor=True)
    bs.deco("Willow tree", 50, 215, 110, 120, PINK, "willow")
    bs.deco("Bus shelter", 420, 205, 170, 100, BLUE, "shelter")
    bs.deco("Lamp post", 640, 190, 30, 110, (140, 60, 150), "lamp")
    bs.deco("Bench", 330, 330, 150, 36, RED, "bench")
    bs.deco("Car", 520, 470, 120, 50, RED, "car")
    bs.deco("Bushes", 250, 560, 150, 36, LAV, "bush")
    bs.deco("Deer", 700, 520, 60, 46, WOOD_DK, "deer")
    bs.add("School bus", "bus", 780, 190, 200, 110, YELLOW, "bus")
    bs.door("Walk home", "kitchen", 880, 470, 40, 440, 80, 120)

    hl = _room("hall", "School hallway", ((106, 95, 179), (98, 87, 170)), (74, 63, 143), decor="hall")
    hl.deco("Bench", 300, 390, 140, 40, WOOD, "bench")
    hl.deco("Bench", 650, 390, 140, 40, WOOD, "bench")
    hl.add("Guy", "guy", 130, 380, 60, 24, LAV, "npcs", npcs=[("male_student", 30, 24)], tag="guy")
    hl.deco("Student", 640, 320, 60, 24, LAV, "npcs", npcs=[("estella", 30, 24)])
    hl.deco("Student", 360, 330, 60, 24, LAV, "npcs", npcs=[("lamar", 30, 24)])
    hl.deco("Student", 860, 470, 60, 24, LAV, "npcs", npcs=[("anika", 30, 24)])
    hl.door("Front doors", "bus_stop", 800, 400, 30, 300, 60, 130)
    hl.door("Classroom", "classroom", 120, 540, 300, 100, 130, 90)
    hl.door("Guidance room", "guidance", 200, 540, 480, 100, 130, 90)
    hl.door("Lunchroom", "lunchroom", 520, 260, 450, 545, 150, 70)
    hl.door("Library", "library", 140, 540, 930, 190, 70, 110)
    hl.door("Gym", "gym", 140, 540, 930, 340, 70, 110)

    cr = _room("classroom", "Classroom", ((122, 99, 192), (114, 91, 184)), (82, 65, 143), decor="classroom")
    cr.deco("Whiteboard", 330, 100, 360, 45, CREAM, "whiteboard")
    cr.deco("Teacher", 480, 160, 60, 24, BLUE, "npcs", npcs=[("teacher_f", 30, 24)])
    kids = {(250, 270): "asher", (450, 270): "lamar", (650, 270): "estella", (250, 380): "anika", (450, 380): "noah",
            (650, 380): "hijabi", (250, 490): "miku", (650, 490): "male_student"}
    for (dx, dy), who in kids.items():
        cr.deco("Desk", dx, dy, 110, 50, WOOD, "desk", npcs=[(who, 55, 6)])
    cr.add("Your desk", "class_desk", 450, 490, 110, 50, WOOD, "desk")
    cr.add("Podium", "present", 330, 175, 80, 40, WOOD, "desk")
    cr.door("Door (hallway)", "hall", 360, 260, 50, 500, 60, 100)

    gd = _room("guidance", "Counselor's room", ((145, 112, 214), (137, 104, 206)), (96, 72, 160), decor="guidance")
    gd.deco("Couch", 300, 230, 160, 80, PINK, "sofa")
    gd.add("Counselor", "counselor", 550, 235, 80, 60, GREEN, "npcs", npcs=[("counselor", 40, 60)])
    gd.add("Counselor's desk", "counsel_desk", 510, 305, 160, 45, WOOD, "desk")
    gd.door("Door (hallway)", "hall", 545, 260, 50, 500, 60, 100)

    lr = _room("lunchroom", "Lunchroom", ((140, 107, 208), (132, 99, 200)), (91, 68, 154), decor="lunch")
    lr.add("Lunch line", "lunch_line", 130, 205, 200, 70, WOOD, "counter")
    lr.add("Table", "lunch_table", 560, 250, 170, 70, CORAL, "table", npcs=[("anika", 60, 6), ("miku", 120, 6)], tag="a")
    lr.add("Table", "lunch_table", 800, 230, 160, 70, CORAL, "table", npcs=[("asher", 40, 6), ("lamar", 100, 6), ("noah", 140, 6)], tag="b")
    lr.add("Table", "lunch_table", 800, 440, 160, 70, CORAL, "table", npcs=[("estella", 50, 6), ("hijabi", 110, 6)], tag="c")
    lr.add("Table", "lunch_table", 300, 380, 160, 70, CORAL, "table", npcs=[("male_student", 50, 6), ("anika", 110, 6)], tag="d")
    lr.add("Table", "lunch_table", 560, 440, 170, 70, CORAL, "table", npcs=[("noah", 60, 6), ("lamar", 120, 6)], tag="e")
    lr.add("Corner table", "lunch_table", 90, 480, 170, 70, CORAL, "table", npcs=[("hijabi", 40, 6), ("estella", 100, 6), ("miku", 150, 6)], tag="corner")
    lr.door("Door (hallway)", "hall", 525, 480, 450, 100, 140, 90)

    lb = _room("library", "School library", ((150, 104, 120), (140, 96, 112)), (88, 56, 90), decor="library")
    lb.add("Reading table", "library_table", 400, 290, 220, 100, WOOD, "table")
    lb.deco("Reading table", 120, 380, 200, 90, WOOD, "table")
    lb.deco("Reading table", 700, 400, 200, 90, WOOD, "table")
    lb.door("Door (hallway)", "hall", 860, 270, 40, 500, 60, 100)

    gy = _room("gym", "Gym", ((196, 142, 104), (188, 134, 98)), (84, 62, 130), decor="gym")
    gy.add("Basketball hoop", None, 460, 190, 100, 40, PINK, "hoop")
    gy.deco("Bleachers", 640, 110, 300, 50, LAV, "bleachers")
    gy.deco("Group", 330, 330, 70, 24, LAV, "npcs", npcs=[("asher", 15, 24), ("lamar", 55, 24)])
    gy.deco("Group", 560, 300, 70, 24, LAV, "npcs", npcs=[("estella", 15, 24), ("anika", 55, 24)])
    gy.deco("Group", 700, 400, 70, 24, LAV, "npcs", npcs=[("noah", 15, 24), ("hijabi", 55, 24)])
    gy.deco("Group", 300, 500, 70, 24, LAV, "npcs", npcs=[("miku", 15, 24), ("male_student", 55, 24)])
    gy.deco("Group", 700, 545, 70, 24, LAV, "npcs", npcs=[("asher", 15, 24), ("estella", 55, 24)])
    gy.add("Mia", "kid_talk", 890, 530, 60, 24, LAV, "npcs", npcs=[("female_student", 30, 24)], tag="kid")
    gy.door("Door (hallway)", "hall", 860, 400, 40, 500, 60, 100)


_build()


def find_objs(action, tag=None):
    return [(rid, o) for rid, r in ROOMS.items() for o in r.objs if o.action == action and (tag is None or o.tag == tag)]


def route_step(frm, to):
    """The door (or the bus) to use in room `frm` to get towards room `to`."""
    if frm == to:
        return None
    prev, q = {frm: None}, [frm]
    while q:
        r = q.pop(0)
        for o in ROOMS[r].objs:
            nxt = o.to if o.exit else ("hall" if (o.action == "bus" and r == "bus_stop") else None)
            if nxt and nxt not in prev:
                prev[nxt] = (r, o)
                q.append(nxt)
    if to not in prev:
        return None
    cur = to
    while prev[cur][0] != frm:
        cur = prev[cur][0]
    return prev[cur][1]
