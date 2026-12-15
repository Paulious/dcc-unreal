# Floor 1 plan using ProceduralDungeon's placement rules.
# Rooms are handmade shapes. A seed places them on a grid by matching doors.
# A room that would overlap another room is rejected. The same seed rebuilds
# the same plan. This script only draws the plan. It does not build a level.

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# East, North, West, South.
VEC = [(1, 0), (0, 1), (-1, 0), (0, -1)]
OPP = [2, 3, 0, 1]
CW = [3, 0, 1, 2]

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "Docs"


def rot_xy(x, y, w, h, k):
    for _ in range(k % 4):
        x, y = y, w - 1 - x
        w, h = h, w
    return x, y, w, h


def rot_dir(d, k):
    for _ in range(k % 4):
        d = CW[d]
    return d


# (w, h, doors). A door is (x, y, facing, type) on the room's own cells.
SHAPES = {
    "arrival": (3, 3, [(2, 1, 0, "hall")]),
    "street": (4, 1, [(0, 0, 2, "hall"), (3, 0, 0, "hall")]),
    "corner": (2, 2, [(0, 0, 2, "hall"), (1, 1, 1, "hall")]),
    "tee": (3, 2, [(0, 0, 2, "hall"), (2, 0, 0, "hall"), (1, 1, 1, "hall")]),
    "cross": (3, 3, [(2, 1, 0, "hall"), (1, 2, 1, "hall"), (0, 1, 2, "hall"), (1, 0, 3, "hall")]),
    "mob": (4, 2, [(0, 0, 2, "hall"), (3, 1, 0, "hall")]),
    "den": (3, 2, [(0, 1, 2, "hall")]),
    "puzzle": (3, 2, [(0, 1, 2, "hall")]),
    "tavern": (3, 3, [(0, 1, 2, "hall")]),
    "spur_guild": (2, 1, [(0, 0, 2, "hall"), (1, 0, 0, "guild")]),
    "spur_safe": (2, 1, [(0, 0, 2, "hall"), (1, 0, 0, "safe")]),
    "spur_boss": (2, 1, [(0, 0, 2, "hall"), (1, 0, 0, "boss")]),
    "guild": (4, 3, [(0, 1, 2, "hall")]),
    "safe": (3, 3, [(0, 1, 2, "hall")]),
    "nboss": (3, 3, [(0, 1, 2, "hall")]),
    "bboss": (4, 4, [(0, 2, 2, "hall")]),
    "city": (5, 4, [(0, 2, 2, "hall"), (4, 1, 0, "stair")]),
    "hidden": (2, 3, [(0, 1, 2, "hall"), (1, 2, 1, "stair")]),
}


class Door:
    def __init__(self, cell, facing, kind):
        self.cell = cell
        self.facing = facing
        self.kind = kind
        self.connected = False
        self.other = None


class Room:
    def __init__(self, kind, name, cells, doors, borough=""):
        self.kind = kind
        self.name = name
        self.cells = cells
        self.doors = doors
        self.borough = borough


class Dungeon:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.seed = seed
        self.occ = {}
        self.rooms = []

    def _transformed(self, kind, rot):
        w, h, doors = SHAPES[kind]
        cells = []
        for x in range(w):
            for y in range(h):
                cells.append(rot_xy(x, y, w, h, rot)[:2])
        out = []
        for x, y, facing, typ in doors:
            rx, ry, _, _ = rot_xy(x, y, w, h, rot)
            out.append((rx, ry, rot_dir(facing, rot), typ))
        return cells, out

    def try_place(self, kind, src, src_door, name, borough=""):
        target = (
            src_door.cell[0] + VEC[src_door.facing][0],
            src_door.cell[1] + VEC[src_door.facing][1],
        )
        want = OPP[src_door.facing]
        rots = [0, 1, 2, 3]
        self.rng.shuffle(rots)
        for rot in rots:
            cells, doors = self._transformed(kind, rot)
            matches = [i for i, d in enumerate(doors) if d[2] == want and d[3] == src_door.kind]
            self.rng.shuffle(matches)
            for i in matches:
                ox = target[0] - doors[i][0]
                oy = target[1] - doors[i][1]
                world = [(ox + c[0], oy + c[1]) for c in cells]
                if any(c in self.occ for c in world):
                    continue
                # Only the first hall may touch the stair. Later rooms have to sit further in.
                if self.rooms and src is not self.rooms[0]:
                    stair = set(self.rooms[0].cells)
                    if any(
                        (x + dx, y + dy) in stair
                        for x, y in world
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    ):
                        continue
                inst_doors = []
                for x, y, facing, typ in doors:
                    inst_doors.append(Door((ox + x, oy + y), facing, typ))
                room = Room(kind, name, world, inst_doors, borough)
                for c in world:
                    self.occ[c] = room
                link(src_door, inst_doors[i])
                self.rooms.append(room)
                return room
        return None

    def open_doors(self, room, kind="hall"):
        return [d for d in room.doors if not d.connected and d.kind == kind]

    def ahead(self, room, entered_facing):
        """The hall door that continues away from the door we came in through."""
        want = OPP[entered_facing]
        straight = [d for d in self.open_doors(room) if d.facing == want]
        if straight:
            return straight[0]
        rest = self.open_doors(room)
        return rest[0] if rest else None


def link(a, b):
    a.connected = True
    b.connected = True
    a.other = b
    b.other = a


def chain(dungeon, room, door, kinds, borough):
    """Place a line of rooms. Returns the last room and the facing of its entry door."""
    entered = door.facing
    for kind in kinds:
        nxt = dungeon.try_place(kind, room, door, kind, borough)
        if nxt is None and kind == "street":
            nxt = dungeon.try_place("corner", room, door, "corner", borough)
        if nxt is None:
            return room, entered
        entered = OPP[door.facing]
        # The new room's matching door faces back toward us.
        door = dungeon.ahead(nxt, entered)
        room = nxt
        if door is None:
            return room, entered
    return room, entered


def hang(dungeon, room, kind, name, borough):
    """Attach one room to any free hall door. Returns the room, or None."""
    doors = dungeon.open_doors(room)
    dungeon.rng.shuffle(doors)
    for door in doors:
        leaf = dungeon.try_place(kind, room, door, name, borough)
        if leaf is not None:
            return leaf
    return None


def build(seed):
    d = Dungeon(seed)
    w, h, doors = SHAPES["arrival"]
    cells = [(x, y) for x in range(w) for y in range(h)]
    inst_doors = [Door((x, y), f, t) for x, y, f, t in doors]
    start = Room("arrival", "Stairs in", cells, inst_doors, "Arrival")
    for c in cells:
        d.occ[c] = start
    d.rooms.append(start)

    # A plain run of street first. Nothing important opens off the stair.
    room, entered = chain(d, start, d.open_doors(start)[0], ["street", "street"], "Arrival")
    door = d.ahead(room, entered)
    fork = d.try_place("tee", room, door, "Fork", "Arrival") if door else None
    if fork is None:
        return d
    fork_doors = d.open_doors(fork)
    d.rng.shuffle(fork_doors)
    crystal_door = fork_doors.pop()
    forward = fork_doors.pop() if fork_doors else None
    if forward is None:
        return d

    room, entered = chain(d, fork, forward, ["street", "street"], "Arrival")
    door = d.ahead(room, entered)
    hub = d.try_place("cross", room, door, "Cross", "Arrival") if door else None
    if hub is None:
        return d

    def grow_borough(name, origin, origin_door, guild_here):
        room, entered = chain(d, origin, origin_door, ["street"] * 3, name)
        door = d.ahead(room, entered)
        if door is None:
            return
        borough_hub = d.try_place("cross", room, door, name, name)
        if borough_hub is None:
            return
        branches = d.open_doors(borough_hub)
        d.rng.shuffle(branches)
        end_door = branches.pop() if len(branches) > 1 else None
        for n in range(1, 4):
            if not branches:
                break
            bdoor = branches.pop()
            room, entered = chain(
                d, borough_hub, bdoor, ["street", "mob", "cross"], name
            )
            # The cross is where this neighbourhood opens onto its rooms.
            node = room if room.kind == "cross" else None
            if node is None:
                continue
            hang(d, node, "nboss", f"{name} {n}", name)
            if n == 1:
                hang(d, node, "tavern", f"{name} tavern", name)
            elif n == 2:
                hang(d, node, "puzzle", f"{name} puzzle", name)
                if guild_here:
                    hang(d, node, "guild", "Mordecai", name)
            else:
                hang(d, node, "den", f"{name} den", name)
                hang(d, node, "safe", "Safe", name)
        if end_door is not None:
            room, entered = chain(d, borough_hub, end_door, ["street", "mob"], name)
            hang(d, room, "bboss", f"{name} boss", name)
            hang(d, room, "safe", "Safe", name)

    hub_doors = d.open_doors(hub)
    d.rng.shuffle(hub_doors)
    city_arm = hub_doors.pop()
    for name, door in zip(("Slum", "Market"), hub_doors):
        grow_borough(name, hub, door, guild_here=(name == "Market"))
    # The third borough sits on the far side of the arrival fork.
    grow_borough("Crystal", fork, crystal_door, guild_here=False)

    room, entered = chain(d, hub, city_arm, ["street"] * 3 + ["tee"], "Road")
    sides = d.open_doors(room)
    d.rng.shuffle(sides)
    if sides:
        grow_borough("Ruins", room, sides.pop(), guild_here=False)
    if sides:
        room, entered = chain(d, room, sides[0], ["street", "street", "mob"], "Road")
        hang(d, room, "city", "City boss", "Road")
        hang(d, room, "safe", "Safe", "Road")

    # Backup: if a special room failed while the boroughs were crowded, hang it
    # on the deepest free door that still has space.
    dist = distances(d, start)
    free = []
    for placed in d.rooms:
        depth = dist.get(id(placed), 0)
        if depth < 6:
            continue
        for door in d.open_doors(placed):
            free.append((depth, placed, door))
    free.sort(key=lambda item: item[0], reverse=True)

    def missing(kind, limit):
        return sum(r.kind == kind for r in d.rooms) < limit

    for depth, placed, door in free:
        if door.connected:
            continue
        if missing("guild", 1) and depth >= 8:
            if d.try_place("guild", placed, door, "Mordecai", placed.borough or "Road"):
                continue
        if missing("safe", 6):
            near = [
                dist.get(id(other), 99)
                for other in d.rooms
                if other.kind == "safe"
            ]
            if near and min(abs(depth - n) for n in near) < 3:
                continue
            if d.try_place("safe", placed, door, "Safe", placed.borough or "Road"):
                continue
        if missing("hidden", 2) and depth >= 8:
            d.try_place("hidden", placed, door, "Hidden stair", placed.borough or "Road")
    join_facing_doors(d)
    return d


def join_facing_doors(dungeon):
    """Can Loop: doors that already face each other become passages."""
    free = []
    for room in dungeon.rooms:
        free.extend(d for d in room.doors if not d.connected)
    for i, a in enumerate(free):
        if a.connected:
            continue
        ax = a.cell[0] + VEC[a.facing][0]
        ay = a.cell[1] + VEC[a.facing][1]
        for b in free[i + 1 :]:
            if b.connected or b.kind != a.kind:
                continue
            if b.cell == (ax, ay) and b.facing == OPP[a.facing]:
                link(a, b)
                break


def distances(dungeon, start):
    dist = {id(start): 0}
    wave = [start]
    while wave:
        room = wave.pop(0)
        for door in room.doors:
            if not door.other:
                continue
            other = dungeon.occ[door.other.cell]
            if id(other) in dist:
                continue
            dist[id(other)] = dist[id(room)] + 1
            wave.append(other)
    return dist


def draw(dungeon, path):
    cells = list(dungeon.occ)
    minx = min(c[0] for c in cells)
    miny = min(c[1] for c in cells)
    maxx = max(c[0] for c in cells)
    maxy = max(c[1] for c in cells)
    cell = 26
    pad = 36
    legend_w = 460
    map_w = (maxx - minx + 1) * cell + pad * 2
    map_h = (maxy - miny + 1) * cell + pad * 2 + 70
    img = Image.new("RGB", (map_w + legend_w, max(map_h, 980)), "#140e0c")
    g = ImageDraw.Draw(img)
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 16)
    font_s = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 13)
    font_b = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)

    colors = {
        "arrival": "#f3efe4",
        "street": "#6d6458",
        "corner": "#6d6458",
        "tee": "#7a7164",
        "cross": "#8a8172",
        "mob": "#8d3b32",
        "den": "#6e2e34",
        "puzzle": "#3c6d8a",
        "tavern": "#6b4c86",
        "spur_guild": "#8a7040",
        "spur_safe": "#3d5c49",
        "spur_boss": "#7a4a32",
        "guild": "#e0b85a",
        "safe": "#3e8f62",
        "nboss": "#e07a32",
        "bboss": "#c4472f",
        "city": "#f0d15c",
        "hidden": "#3aabb4",
    }
    dark_text = {"arrival", "guild", "safe", "city", "hidden"}

    def pix(x, y):
        # North is up.
        return pad + (x - minx) * cell, pad + (maxy - y) * cell

    for room in dungeon.rooms:
        col = colors.get(room.kind, "#888")
        xs = [c[0] for c in room.cells]
        ys = [c[1] for c in room.cells]
        x0, y0 = pix(min(xs), max(ys))
        x1, y1 = pix(max(xs) + 1, min(ys) - 1)
        g.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=col, outline="#1a1210")
        label = {
            "arrival": "Stairs in",
            "guild": "Mordecai",
            "safe": "Safe",
            "tavern": room.name.replace(" tavern", ""),
            "puzzle": "Puzzle",
            "nboss": "Boss",
            "bboss": "Borough",
            "city": "City boss",
            "hidden": "Stair",
            "cross": room.name if room.name not in ("cross", "Cross") else "",
        }.get(room.kind, "")
        if room.kind == "tavern":
            label = "Tavern"
        if room.kind == "cross" and room.name in ("Slum", "Market", "Ruins", "Crystal"):
            label = room.name
        if label and (x1 - x0) > 54:
            fill = "#1a1210" if room.kind in dark_text or room.kind == "cross" else "#f4efe6"
            tw = g.textlength(label, font=font_s)
            g.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - 8), label, fill=fill, font=font_s)

    title = f"Floor 1 example    seed {dungeon.seed}"
    g.text((pad, map_h - 58), title, fill="#f4efe6", font=font_b)
    g.text((pad, map_h - 30), "One cell is 8 metres. Grey is street. You walk past fights to find the gold and green rooms.", fill="#cbbba8", font=font_s)

    lx = map_w + 24
    g.text((lx, 28), "How to read it", fill="#f4efe6", font=font_b)
    rows = [
        ("#f3efe4", "Stairs in", "Where Carl arrives"),
        ("#6d6458", "Street", "The halls between rooms"),
        ("#8d3b32", "Fight", "Goblin rooms"),
        ("#e0b85a", "Mordecai", "Guild, off a side door"),
        ("#3e8f62", "Safe room", "Rest, heal, open boxes"),
        ("#6b4c86", "Tavern", "Shared room"),
        ("#3c6d8a", "Puzzle", "One per neighbourhood"),
        ("#e07a32", "Boss", "Neighbourhood lair"),
        ("#c4472f", "Borough", "Harder boss"),
        ("#f0d15c", "City boss", "Guards the stair down"),
        ("#3aabb4", "Hidden stair", "A second way down"),
    ]
    y = 70
    for col, name, note in rows:
        g.rectangle([lx, y, lx + 22, y + 22], fill=col)
        g.text((lx + 32, y - 1), name, fill="#f4efe6", font=font)
        g.text((lx + 32, y + 18), note, fill="#b7a898", font=font_s)
        y += 48
    dist = distances(dungeon, dungeon.rooms[0])
    def kind_dist(kind):
        found = [dist[id(r)] for r in dungeon.rooms if r.kind == kind and id(r) in dist]
        return min(found) if found else None
    lines = [
        f"Rooms placed: {len(dungeon.rooms)}",
        f"Mordecai is {kind_dist('guild')} rooms in",
        f"Nearest safe room is {kind_dist('safe')} rooms in",
        f"City boss is {kind_dist('city')} rooms in",
        f"Neighbourhood bosses: {sum(r.kind == 'nboss' for r in dungeon.rooms)}",
        f"Borough bosses: {sum(r.kind == 'bboss' for r in dungeon.rooms)}",
        "Same seed builds this again.",
    ]
    y += 12
    for line in lines:
        g.text((lx, y), line, fill="#f4efe6", font=font)
        y += 26
    img.save(path)
    return dist


def summarise(dungeon, dist):
    counts = {}
    for room in dungeon.rooms:
        counts[room.kind] = counts.get(room.kind, 0) + 1
    specials = []
    for room in dungeon.rooms:
        if room.kind in ("guild", "safe", "nboss", "bboss", "city", "hidden", "tavern", "puzzle", "arrival"):
            specials.append({
                "name": room.name,
                "kind": room.kind,
                "borough": room.borough,
                "rooms_from_stair": dist.get(id(room)),
            })
    return {"seed": dungeon.seed, "rooms": len(dungeon.rooms), "counts": counts, "specials": specials}


def main():
    best = None
    for seed in range(1000, 1120):
        dungeon = build(seed)
        dist = distances(dungeon, dungeon.rooms[0])
        info = summarise(dungeon, dist)
        guild = [s for s in info["specials"] if s["kind"] == "guild"]
        safes = [s for s in info["specials"] if s["kind"] == "safe"]
        city = [s for s in info["specials"] if s["kind"] == "city"]
        score = 0
        score += min(info["counts"].get("nboss", 0), 12) * 5
        score += min(info["counts"].get("bboss", 0), 4) * 8
        score += 20 if city else 0
        score += 15 if guild else 0
        if guild and guild[0]["rooms_from_stair"] and guild[0]["rooms_from_stair"] >= 8:
            score += 15
        if safes:
            near = min(s["rooms_from_stair"] or 0 for s in safes)
            score += min(len(safes), 6) * 4
            if near >= 5:
                score += 10
        if info["counts"].get("nboss", 0) >= 8 and guild and safes and city:
            if best is None or score > best[0]:
                best = (score, seed, dungeon, dist, info)
        if info["counts"].get("nboss", 0) >= 10 and info["counts"].get("bboss", 0) >= 3 and guild and len(safes) >= 4 and city:
            if guild[0]["rooms_from_stair"] >= 7 and min(s["rooms_from_stair"] for s in safes) >= 5:
                best = (score + 100, seed, dungeon, dist, info)
                break
    if best is None:
        raise SystemExit("no seed placed a large dungeon")
    _, seed, dungeon, dist, info = best
    png = DOCS / "Floor1_layout.png"
    draw(dungeon, png)
    (DOCS / "Floor1_layout.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps({"png": str(png), "score_seed": seed, **{k: info[k] for k in ("rooms", "counts")}}, indent=2))
    for s in info["specials"]:
        if s["kind"] in ("guild", "safe", "city", "arrival"):
            print(f"{s['kind']:8} {s['rooms_from_stair']:3}  {s['name']}")


if __name__ == "__main__":
    main()
