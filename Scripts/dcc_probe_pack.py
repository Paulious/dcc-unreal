import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_pack_probe.txt'
L=[]
def say(m): L.append(m); unreal.log('[DCC] '+m)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v06')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
OFF = unreal.Vector(60000, 60000, 5000)   # far from everything in the level
def spawn(name, yaw=0, scale=1.0, at=OFF):
    m = unreal.load_asset(('/Engine/BasicShapes/' + name) if name == 'Cube' else ('/Game/Dungeon/Meshes/Props/' + name))
    a = ss.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator(0,0,yaw))
    a.static_mesh_component.set_static_mesh(m); a.static_mesh_component.set_collision_profile_name('BlockAll'); a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC); a.set_actor_scale3d(unreal.Vector(scale,scale,scale)); return a
def span(a, axis, z, rng=(-400,400), step=5):
    """blocked intervals along local world axis through actor origin at height z"""
    o = a.get_actor_location(); res=[]; cur=None
    for t in range(rng[0], rng[1]+1, step):
        p = unreal.Vector(o.x + (t if axis=='x' else 0), o.y + (t if axis=='y' else 0), o.z + z)
        d = unreal.Vector(0, 300, 0) if axis=='x' else unreal.Vector(300, 0, 0)
        r = unreal.SystemLibrary.line_trace_single(w, p - d, p + d, CH, False, [], unreal.DrawDebugTrace.NONE, True)
        hit = bool(r[0]) if isinstance(r, tuple) else (r is not None)
        if hit and cur is None: cur = t
        if not hit and cur is not None: res.append((cur, t-step)); cur=None
    if cur is not None: res.append((cur, rng[1]))
    return res
SPAWNED={}
for _i,_n in enumerate(('Cube','SM_Wall_00','SM_Wall_01','SM_Arch','SM_Bars','SM_Pillar','SM_Ground')):
    SPAWNED[_n]=spawn(_n, at=OFF+unreal.Vector(0,_i*2000,0))
def run():
    for name, axis in (('Cube','x'),('SM_Wall_00','x'),('SM_Wall_01','x'),('SM_Arch','x'),('SM_Bars','x'),('SM_Pillar','x'),('SM_Ground','x')):
        a = SPAWNED[name]
        for z in (30, 150, 300, 450):
            say('%-12s blocked along X at z=%3d: %s' % (name, z, span(a, axis, z)))
    # arch vertical profile at its centre and at x=60
    a = SPAWNED['SM_Arch']; OFFA = a.get_actor_location()
    for x in (-100, -40, 0, 60, 120):
        hits=[]
        for z in range(0, 520, 10):
            p = OFF + unreal.Vector(x, 0, z - 5000 + 5000)
            r = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(OFFA.x+x, OFFA.y-300, OFFA.z+z), unreal.Vector(OFFA.x+x, OFFA.y+300, OFFA.z+z), CH, False, [], unreal.DrawDebugTrace.NONE, True)
            if (bool(r[0]) if isinstance(r, tuple) else r is not None): hits.append(z)
        say('arch x=%4d: first blocked z=%s  (blocked count %d of 52)' % (x, hits[0] if hits else None, len(hits)))
    open(REPORT,'w').write('\n'.join(L)+'\n')
    unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
state={'n':0}
def tick(dt):
    state['n']+=1
    if state['n']==60:
        unreal.unregister_slate_post_tick_callback(h)
        run()
h=unreal.register_slate_post_tick_callback(tick)
