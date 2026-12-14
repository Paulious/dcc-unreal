import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_inspect2_v07.txt'
L = []
def say(m): L.append(m); unreal.log('[DCC] ' + m)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v07')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = ss.get_all_level_actors()
ign = [a for a in acts if a.get_actor_label().startswith(('DCC_V07','DCC_V06_Vis'))]
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def floor(x,y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,600), unreal.Vector(x,y,-2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ign, unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    return (t[4].z, t[9].get_actor_label()) if t and t[0] else None
say('Floor probes (z of first surface below z=600, ignoring slice + visual-only actors)')
for name,pts in [('SAFE PLATFORM', [(x,y) for x in (-2650,-2200,-1750) for y in (-150,200,550)]),
                 ('WEST/BOSS chamber', [(x,y) for x in (-4100,-3100,-2100) for y in (-7900,-7100,-6300)]),
                 ('CENTRE/SCAVENGER chamber', [(x,y) for x in (-1500,0,1500) for y in (-7900,-7100,-6300)]),
                 ('EAST/DESCENT chamber', [(x,y) for x in (2100,3100,4100) for y in (-7900,-7100,-6300)]),
                 ('corridor', [(0,y) for y in (-3600,-4500,-5500,-6000)])]:
    say(name)
    for p in pts:
        say('   (%5d,%5d) %s' % (p[0],p[1], floor(*p) or 'NO FLOOR  <-- hole'))
open(REPORT,'w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
