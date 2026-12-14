import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_inspect3_v07.txt'
L=[]
def say(m): L.append(m); unreal.log('[DCC] '+m)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v07')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in ss.get_all_level_actors():
    n = a.get_actor_label()
    if n in ('DCC_HYB_SafeRoomPlatform','DCC_HYB_CentralPlaza','DCC_HYB_BossFloor','DCC_HYB_RoadWest') :
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        say('%s profile=%s mobility=%s' % (n, c.get_collision_profile_name(), c.mobility.name))
        for ch in (unreal.CollisionChannel.ECC_PAWN, unreal.CollisionChannel.ECC_WORLD_STATIC, unreal.CollisionChannel.ECC_WORLD_DYNAMIC, unreal.CollisionChannel.ECC_VISIBILITY):
            say('    %s -> %s' % (ch.name, c.get_collision_response_to_channel(ch).name))
        mat = c.get_material(0)
        say('    material=%s' % (mat.get_name() if mat else None))
    if n == 'DCC_V07_SafeRoom':
        z = a.get_editor_property('zone')
        say('SafeRoom zone profile=%s extent=%s loc=%s' % (z.get_collision_profile_name(), z.get_scaled_box_extent(), z.get_world_location()))
open(REPORT,'w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
