import unreal
SW = '/Game/Dungeon/Swords/Meshes/SM_Medieval_Weapons_'
# variant -> look. scale is the goblin model scale (1.15 = original look). Weapon rotation/offset are tuned in the lineup.
VARIANTS = {
    'scav':     dict(name='Goblin Scavenger', hp=50,  dmg=8,  spd=340, xp=15,  cd=1.4, rng=150, scale=1.00, color=(1.00, 0.95, 0.45), tint=0.50, weapon=SW + 'Sai',        wscale=1.0),
    'lurk':     dict(name='Lurking Goblin',   hp=60,  dmg=11, spd=390, xp=22,  cd=1.2, rng=150, scale=1.05, color=(0.55, 0.85, 0.60), tint=0.60, weapon=SW + 'Cinquedea',  wscale=1.0),
    'barracks': dict(name='Barracks Goblin',  hp=80,  dmg=12, spd=340, xp=25,  cd=1.3, rng=155, scale=1.22, color=(0.55, 0.70, 1.00), tint=0.55, weapon=SW + 'Falchion',   wscale=1.0),
    'armoury':  dict(name='Armoury Goblin',   hp=115, dmg=11, spd=300, xp=30,  cd=1.5, rng=160, scale=1.30, color=(0.50, 0.50, 0.55), tint=0.80, weapon=SW + 'Messer',     wscale=1.0),
    'gate':     dict(name='Gate Spearman',    hp=85,  dmg=13, spd=340, xp=28,  cd=1.4, rng=210, scale=1.20, color=(1.00, 0.70, 0.40), tint=0.55, weapon='/Game/Dungeon/Meshes/Props/SM_Spear', wscale=0.75),
    'vault':    dict(name='Vault Guard',      hp=150, dmg=16, spd=360, xp=45,  cd=1.2, rng=165, scale=1.40, color=(1.00, 0.82, 0.25), tint=0.65, weapon=SW + 'Claybeg',    wscale=1.0),
    'sergeant': dict(name='Goblin Sergeant',  hp=280, dmg=20, spd=330, xp=100, cd=1.1, rng=185, scale=1.70, color=(1.00, 0.18, 0.10), tint=0.75, weapon=SW + 'Claymore',   wscale=1.0),
}
# right-hand grip, tuned against the lineup render
GRIP_ROT = (0.0, -90.0, 0.0)
GRIP_OFF = (0.0, 0.0, 0.0)

def apply(actor, key, rot=None, off=None):
    v = VARIANTS[key]
    actor.set_editor_property('display_name', v['name'])
    actor.set_editor_property('max_health', float(v['hp']))
    actor.set_editor_property('attack_damage', float(v['dmg']))
    actor.set_editor_property('move_speed', float(v['spd']))
    actor.set_editor_property('xpreward', int(v['xp']))
    actor.set_editor_property('attack_cooldown', float(v['cd']))
    actor.set_editor_property('attack_range', float(v['rng']))
    actor.set_editor_property('mesh_scale', v['scale'])
    actor.set_editor_property('body_color', unreal.LinearColor(v['color'][0], v['color'][1], v['color'][2], 1.0))
    actor.set_editor_property('tint_strength', v['tint'])
    actor.set_editor_property('weapon_mesh', unreal.load_asset(v['weapon']))
    actor.set_editor_property('weapon_scale', v['wscale'])
    r = rot or GRIP_ROT; o = off or GRIP_OFF
    actor.set_editor_property('weapon_rotation', unreal.Rotator(roll=r[0], pitch=r[1], yaw=r[2]))
    actor.set_editor_property('weapon_offset', unreal.Vector(*o))
