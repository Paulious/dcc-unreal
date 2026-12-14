import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v10')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for n in ('BP_Fire','BP_Flame_00','BP_Flame_01'):
    cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Dungeon/Candles/Blueprints/'+n)
    a = ss.spawn_actor_from_class(cls, unreal.Vector(0,0,5000))
    o,e = a.get_actor_bounds(False)
    L.append('%s bounds origin=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f)' % (n,o.x,o.y,o.z,e.x,e.y,e.z))
    for c in a.get_components_by_class(unreal.SceneComponent):
        extra=''
        if isinstance(c, unreal.StaticMeshComponent): extra=' mesh=%s' % (c.static_mesh.get_name() if c.static_mesh else None)
        L.append('   %s %s rel=%s scale=%s hidden=%s%s' % (c.get_class().get_name(), c.get_name(), c.relative_location, c.relative_scale3d, c.hidden_in_game, extra))
    for c in a.get_components_by_class(unreal.ActorComponent):
        if 'Niagara' in c.get_class().get_name() or 'Particle' in c.get_class().get_name():
            try: L.append('   FX %s asset=%s autoactivate=%s' % (c.get_name(), getattr(c,'asset',None) or getattr(c,'template',None), c.auto_activate))
            except Exception as ex: L.append('   FX err %s' % ex)
    ss.destroy_actor(a)
open(unreal.Paths.project_saved_dir()+'DCC_fire.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
