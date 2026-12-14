import unreal, traceback
L=[]
exec(open(r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\goblin_variants.py').read())
MAP={'scav':'scav','barracks':'barracks','armoury':'armoury','descent':'gate','vault':'vault','corrC':'lurk','Sergeant':'sergeant'}
V16='/Game/DCC/L_DCC_HybridWorld_v16'; V17='/Game/DCC/L_DCC_HybridWorld_v17'
JUNK=('Gob_','StaticMeshActor','DirectionalLight2','SkyLight2','CineCameraActor')
try:
    lvl=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    lvl.load_level(V16)
    d=0
    for a in eas.get_all_level_actors():
        lab=a.get_actor_label()
        if lab.startswith('Gob_') or lab in JUNK[1:]:
            a.destroy_actor(); d+=1
    L.append('removed %d junk from v16'%d)
    lvl.save_current_level()
    if unreal.EditorAssetLibrary.does_asset_exist(V17): raise Exception('v17 exists')
    L.append('dup=%s'%unreal.EditorAssetLibrary.duplicate_asset(V16,V17))
    unreal.EditorAssetLibrary.save_asset(V17, False)
    lvl.load_level(V17)
    n=0
    for a in eas.get_all_level_actors():
        if a.get_class().get_name()!='DCCEnemy': continue
        lab=a.get_actor_label().replace('DCC_V09_','')
        for p,k in MAP.items():
            if lab.startswith(p): apply(a,k); n+=1; break
        else: L.append('unmapped '+lab)
    lvl.save_current_level()
    L.append('applied %d'%n)
except Exception: L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir()+'DCC_applyvar.txt','w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
