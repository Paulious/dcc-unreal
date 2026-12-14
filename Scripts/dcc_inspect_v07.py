import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_inspect_v07.txt'
L = []
def say(m): L.append(m); unreal.log('[DCC] ' + m)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/DCC/L_DCC_HybridWorld_v07')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = ss.get_all_level_actors()
say('total actors %d' % len(acts))
from collections import Counter
c = Counter(a.get_actor_label().rsplit('_',1)[0] if a.get_actor_label() else a.get_class().get_name() for a in acts)
for k,v in c.most_common(40): say('  %4d %s' % (v,k))
def near(x,y,r):
    for a in acts:
        l = a.get_actor_location()
        if abs(l.x-x)<r and abs(l.y-y)<r:
            comp = a.get_component_by_class(unreal.StaticMeshComponent)
            col = comp.get_collision_enabled().name if comp else '-'
            mesh = comp.static_mesh.get_name() if comp and comp.static_mesh else '-'
            say('  %-40s %-22s (%.0f,%.0f,%.0f) scale %s col=%s mesh=%s' % (a.get_actor_label(), a.get_class().get_name(), l.x,l.y,l.z, a.get_actor_scale3d(), col, mesh))
say('--- near safe room (-2200,200)'); near(-2200,200,700)
say('--- near boss room (-3100,-7100)'); near(-3100,-7100,300)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for (x,y) in [(-2200,200),(-2000,0),(-2400,400),(-3100,-7100),(-2800,-6800),(0,0)]:
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,3000), unreal.Vector(x,y,-3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    say('down-trace at (%d,%d): %s' % (x,y, ('hit z=%.0f by %s' % (t[4].z, t[9].get_actor_label())) if t and t[0] else 'NO HIT'))
open(REPORT,'w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
