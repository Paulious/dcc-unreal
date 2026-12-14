"""Derives dcc_labyrinth_v11.py from dcc_labyrinth_v09.py (v09 stays as it was)."""
import re
src = open(r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\dcc_labyrinth_v09.py').read()

s = src.replace("DST = '/Game/DCC/L_DCC_HybridWorld_v09'", "DST = '/Game/DCC/L_DCC_HybridWorld_v11'")
s = s.replace("'DCC_v09_report.txt'", "'DCC_v11_report.txt'")
s = s.replace("v09 = v07 hub", "v11 = v07 hub")
s = s.replace("DW, DH = 190.0, 300.0                  # doorway clear width / height used for collision",
              "DW, DH = 240.0, 300.0                  # doorway clear width / height used for collision\nDW_VIS = 260.0                         # visual opening between the two arch piers")
s = s.replace("v09 NOT saved", "v11 NOT saved")

# ---- doors: two mirrored half-arches like the pack's own demo
a = s.index("        # visuals: arch (pivot")
b = s.index("say('Built %d wall/door edges")
door = """        # visuals: the pack builds a doorway from TWO mirrored half-arches (pier on the pivot side, curve reaching across)
        sxa, sya, sza = 0.8, T / 155.0, H / 503.0
        p = DW_VIS / 2 + 4 * sxa
        outer = p + 96 * sxa
        for sgn in (-1, 1):
            if ax == 'x':
                yw = 180.0 if sgn > 0 else 0.0
            else:
                yw = -90.0 if sgn > 0 else 90.0
            x, y = at(mid + sgn * p, line)
            place('SM_Arch', x, y, 0.0, yw, (sxa, sya, sza), '%s_arch%d' % (lab, sgn))
        fill = U / 2 + 20.0 - outer
        for sgn in (-1, 1):
            x, y = at(mid + sgn * (outer + fill / 2), line)
            place('SM_Wall_00', x, y, 0.0, yaw, (fill / 641.0, T / 155.0, H / 503.0), '%s_fill%d' % (lab, sgn))
"""
s = s[:a] + door + s[b:]

# ---- torches: real mesh mounted on the wall face, with the pack's flame
a = s.index("tn = 0\n")
b = s.index("say('Torches: %d' % tn)")
torch = """FIRE = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Dungeon/Candles/Blueprints/BP_Fire')
say('Flame blueprint class: %s' % FIRE)
TORCH_Z = 210.0
tn = 0


def mount_torch(fx, fy, nx, ny, label):
    \"\"\"Torch whose back touches the face point (fx,fy); (nx,ny) is the axis-aligned direction into the room.\"\"\"
    yaw = {(0, 1): 0.0, (0, -1): 180.0, (1, 0): -90.0, (-1, 0): 90.0}[(int(nx), int(ny))]
    t = place('SM_Torch', fx, fy, TORCH_Z, yaw, (1.4, 1.4, 1.4), label)
    o, e = t.get_actor_bounds(False)
    near = (o.x - nx * e.x) if nx else (o.y - ny * e.y)
    delta = ((fx - near) * nx if nx else (fy - near) * ny) + 1.0
    loc = t.get_actor_location()
    t.set_actor_location(unreal.Vector(loc.x + nx * delta, loc.y + ny * delta, loc.z), False, False)
    o, e = t.get_actor_bounds(False)
    top = o.z + e.z
    if FIRE:
        f = actor_ss.spawn_actor_from_class(FIRE, unreal.Vector(o.x, o.y, top - 4.0))
        f.set_actor_label(label + '_Flame')
        created.append(f)
    light(label + '_Light', o.x + nx * 25.0, o.y + ny * 25.0, top + 25.0, (255, 140, 60), 500.0, 850.0)


for key, e in EDGES.items():
    if e['kind'] != 'wall':
        continue
    ax, line, mid = e['axis'], e['line'], e['mid']
    ca, cb = e['cells']
    inside = ca if ca in CELLS else cb
    if random.random() > 0.55:
        continue
    if ax == 'x':
        n = 1.0 if cy(inside[1]) > line else -1.0
        mount_torch(mid, line + n * T / 2, 0, n, 'DCC_V09_Torch_%02d' % tn)
    else:
        n = 1.0 if cx(inside[0]) > line else -1.0
        mount_torch(line + n * T / 2, mid, n, 0, 'DCC_V09_Torch_%02d' % tn)
    tn += 1
"""
s = s[:a] + torch + s[b:]

# ---- plaza restyle, inserted before the gameplay actors
a = s.index("# ---------------------------------------------------------------- 4. gameplay actors")
plaza = """# ---------------------------------------------------------------- 3b. plaza: swap the blockout shapes for dungeon pieces
PL = ('DCC_HYB_TownHouse', 'DCC_HYB_TownRoof', 'DCC_HYB_Crystal', 'DCC_HYB_Ruin', 'DCC_HYB_CeilingSpire', 'DCC_HYB_GuildHall',
      'DCC_HYB_GuildRoof', 'DCC_HYB_CavernColumn', 'DCC_HYB_CentralPlaza', 'DCC_HYB_Road')
n_rm = 0
for a in list(actor_ss.get_all_level_actors()):
    lab = a.get_actor_label()
    if lab.startswith(PL):
        actor_ss.destroy_actor(a)
        n_rm += 1
    elif a.get_class().get_name() == 'PointLight' and not lab.startswith('DCC_V09'):
        o, _e = a.get_actor_bounds(False)
        if o.y > -3640:
            actor_ss.destroy_actor(a)
            n_rm += 1
say('Plaza: removed %d blockout shapes and floating lights.' % n_rm)
left = [a.get_actor_label() for a in actor_ss.get_all_level_actors() if a.get_class().get_name() == 'PointLight' and not a.get_actor_label().startswith('DCC_V09')]
say('Plaza: remaining non-V09 point lights: %s' % left)
cf = find('DCC_HYB_CavernFloor')
if cf:
    cf.set_actor_hidden_in_game(True)       # collision stays; dungeon tiles are laid on top
TS = 480.0
for i in range(-9, 10):
    for j in range(-7, 8):
        place('SM_Ground', i * TS, j * TS, -20.0, 90.0 * random.randint(0, 3), (2.0, 2.0, 1.0), 'DCC_V10_PlazaTile_%d_%d' % (i, j))
cols = []
for d in (900.0, 1700.0, 2500.0, 3200.0):          # south road, towards the labyrinth
    for sx_ in (-1, 1):
        cols.append((sx_ * 330.0, -d, -sx_))
for d in (900.0, 1700.0, 2600.0):                  # north / east / west roads
    for sx_ in (-1, 1):
        cols.append((sx_ * 330.0, d, -sx_))
        cols.append((d, sx_ * 330.0, 0))
        cols.append((-d, sx_ * 330.0, 0))
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        cols.append((sx_ * 650.0, sy_ * 650.0, -sx_))
pn = 0
for (x, y, nx) in cols:
    place('SM_Pillar', x, y, 0.0, 0.0, (0.9, 0.9, 0.9), 'DCC_V10_PlazaPillar_%02d' % pn)
    cube('DCC_V10_PlazaPillarCol_%02d' % pn, x - 58, x + 58, y - 56, y + 56, -80.0, 420.0, visible=False)
    if nx == 0:                                     # east/west roads: torch faces the road (along y)
        ny = -1.0 if y > 0 else 1.0
        mount_torch(x, y + ny * 56.0, 0, ny, 'DCC_V10_PlazaTorch_%02d' % pn)
    else:
        mount_torch(x + nx * 58.0, y, nx, 0, 'DCC_V10_PlazaTorch_%02d' % pn)
    pn += 1
say('Plaza: %d torch pillars.' % pn)
gx, gy = -2350.0, 1000.0                              # guildmaster alcove from pack walls
for (px, py, yw, lab) in ((gx - 256, gy + 420, 0.0, 'BackL'), (gx + 256, gy + 420, 0.0, 'BackR'),
                          (gx - 500, gy + 164, 90.0, 'SideL'), (gx + 500, gy + 164, 90.0, 'SideR')):
    place('SM_Wall_00', px, py, 0.0, yw, (WALL_S, WALL_S, WALL_S), 'DCC_V10_Alcove_' + lab)
cube('DCC_V10_AlcoveBackCol', gx - 512, gx + 512, gy + 360, gy + 480, -80.0, H, visible=False)
cube('DCC_V10_AlcoveSideLCol', gx - 560, gx - 440, gy - 100, gy + 480, -80.0, H, visible=False)
cube('DCC_V10_AlcoveSideRCol', gx + 440, gx + 560, gy - 100, gy + 480, -80.0, H, visible=False)
mount_torch(gx - 380, gy + 358, 0, -1, 'DCC_V10_AlcoveTorchL')
mount_torch(gx + 380, gy + 358, 0, -1, 'DCC_V10_AlcoveTorchR')

"""
s = s[:a] + plaza + s[a:]

s = s.replace("BP_Fire')", "BP_Flame_00')")
s = s.replace("        f.set_actor_label(label + '_Flame')", "        f.set_actor_label(label + '_Flame')\n        f.set_actor_scale3d(unreal.Vector(1.6, 1.6, 1.6))")
# overlap floor/ceiling tiles so no void shows between them
s = s.replace("place('SM_Ground', cx(c), cy(r), -20.0, 0.0, (U / 240.0, U / 240.0, 1.0), 'DCC_V09_Floor_%d_%d' % (c, r))",
              "place('SM_Ground', cx(c), cy(r), -20.0 + 0.3 * ((c + r) % 2), 0.0, (U / 240.0 * 1.08, U / 240.0 * 1.08, 1.0), 'DCC_V09_Floor_%d_%d' % (c, r))")
s = s.replace("place('SM_Ground', cx(c), cy(r), H + 20.0, 0.0, (U / 240.0, U / 240.0, -1.0), 'DCC_V09_Ceil_%d_%d' % (c, r))",
              "place('SM_Ground', cx(c), cy(r), H + 20.0 - 0.3 * ((c + r) % 2), 0.0, (U / 240.0 * 1.08, U / 240.0 * 1.08, -1.0), 'DCC_V09_Ceil_%d_%d' % (c, r))")
s = s.replace("place('SM_Ground', i * TS, j * TS, -20.0, 90.0 * random.randint(0, 3), (2.0, 2.0, 1.0),",
              "place('SM_Ground', i * TS, j * TS, -20.0 + 0.3 * ((i + j) % 2), 90.0 * random.randint(0, 3), (2.16, 2.16, 1.0),")
# rocks poking into the entrance hall
s = s.replace("n_rm = 0\nfor a in list(actor_ss.get_all_level_actors()):\n    lab = a.get_actor_label()\n    if lab.startswith(PL):",
              "n_rm = 0\nfor a in list(actor_ss.get_all_level_actors()):\n    lab = a.get_actor_label()\n    _o, _e = a.get_actor_bounds(False)\n    if lab.startswith('DCC_ROCK') and _o.y - _e.y < -3640 and _o.y + _e.y > -4700 and _o.x + _e.x > -560 and _o.x - _e.x < 560:\n        actor_ss.destroy_actor(a)\n        n_rm += 1\n    elif lab.startswith(PL):")
open(r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\dcc_labyrinth_v11.py', 'w').write(s)
print('written', len(s))
