import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_pack_report.txt'
L=[]
def say(m): L.append(m); unreal.log('[DCC] '+m)
names = ['SM_Wall_00','SM_Wall_01','SM_Ground','SM_Ground_01','SM_Roof','SM_Arch','SM_Bars','SM_Pillar','SM_Dungeon_door','SM_Dungeon_window','SM_Torch','SM_Wooden_Beam','SM_Dungeon_beam','SM_Dungeon_halfbeam','SM_Dungeon_chest','SM_Torture_Devices_Cage','SM_Dungeon_chain_holder','SM_Skull_00','SM_Skeleton_Pile_00','SM_Charcoal_Pit','SM_Dungeon_toplock','SM_Key_00','SM_Spear','SM_Dungeon_bench']
for n in names:
    p = '/Game/Dungeon/Meshes/Props/' + n
    m = unreal.load_asset(p)
    if not isinstance(m, unreal.StaticMesh):
        say('%-28s NOT A STATIC MESH / MISSING (%s)' % (n, m)); continue
    b = m.get_bounds()
    e = b.box_extent; o = b.origin
    cc = m.get_editor_property('body_setup').get_editor_property('collision_trace_flag').name if m.get_editor_property('body_setup') else 'no body'
    nshape = -1
    try:
        g = m.get_editor_property('body_setup').get_editor_property('agg_geom')
        nshape = sum(len(g.get_editor_property(k)) for k in ('convex_elems','box_elems','sphere_elems','sphyl_elems'))
    except Exception as ex:
        nshape = -2
    say('%-28s size=(%.0f x %.0f x %.0f) origin=(%.0f,%.0f,%.0f) verts=%d mats=%d collision=%s simple_shapes=%d nanite=%s' % (
        n, e.x*2, e.y*2, e.z*2, o.x, o.y, o.z, unreal.EditorStaticMeshLibrary.get_number_verts(m,0), len(m.static_materials), cc, nshape, m.get_editor_property('nanite_settings').get_editor_property('enabled')))
for folder in ('/Game/Dungeon/Levels','/Game/Dungeon/Candles/Blueprints','/Game/Dungeon/Fire'):
    for a in unreal.EditorAssetLibrary.list_assets(folder, recursive=False, include_folder=False)[:25]:
        say('  asset: ' + a)
from collections import Counter
for lvl in ('Dungeon_Layout_00','Dungeon_Demo_00'):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Dungeon/Levels/'+lvl)
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    say('== LEVEL %s: %d actors' % (lvl, len(acts)))
    cnt = Counter()
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        cnt[(a.get_class().get_name(), c.static_mesh.get_name() if c and c.static_mesh else '-')] += 1
    for k,v in cnt.most_common(30): say('   %4d %s %s' % (v,k[0],k[1]))
    shown = 0
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh and c.static_mesh.get_name() in ('SM_Wall_00','SM_Wall_01','SM_Ground','SM_Ground_01','SM_Roof','SM_Arch','SM_Pillar') and shown < 24:
            l=a.get_actor_location(); r=a.get_actor_rotation(); sc=a.get_actor_scale3d()
            say('     %-12s (%7.0f,%7.0f,%7.0f) yaw=%4.0f scale=(%.2f,%.2f,%.2f)' % (c.static_mesh.get_name(), l.x,l.y,l.z, r.yaw, sc.x,sc.y,sc.z)); shown += 1
open(REPORT,'w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
