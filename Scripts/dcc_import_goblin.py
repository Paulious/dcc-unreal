import unreal, os
SRC = r'C:\Users\Paul.Clephan\AppData\Local\com.epicgames.eglv2\FabLibrary\Stylized Goblin Minion - Free-8dc99bbb\free_stylized_goblin\Stylized Goblin'
DEST = '/Game/DCC/Goblin'
L = []
if unreal.EditorAssetLibrary.does_directory_exist(DEST):
    L.append('ABORT: %s already exists' % DEST)
else:
    tasks = []
    for f in sorted(os.listdir(SRC + r'\Textures')):
        t = unreal.AssetImportTask(); t.filename = SRC + '\\Textures\\' + f
        t.destination_path = DEST + '/Textures'; t.automated = True; t.save = True; t.replace_existing = False
        tasks.append(t)
    t = unreal.AssetImportTask(); t.filename = SRC + r'\SK_Goblin.fbx'; t.destination_path = DEST + '/Mesh'
    t.automated = True; t.save = True; t.replace_existing = False
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_animations', False)
    ui.set_editor_property('import_materials', True)
    ui.set_editor_property('import_textures', False)
    ui.set_editor_property('automated_import_should_detect_type', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    t.options = ui
    tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for p in unreal.EditorAssetLibrary.list_assets(DEST, True, False):
        L.append('imported ' + p)
    sk = unreal.load_asset(DEST + '/Mesh/SK_Goblin')
    if sk:
        skel = sk.get_editor_property('skeleton')
        L.append('skeleton: %s' % skel.get_path_name())
        bones = [str(b) for b in unreal.SkeletalMeshEditorSubsystem.get_bone_names(sk)] if hasattr(unreal, 'SkeletalMeshEditorSubsystem') and hasattr(unreal.SkeletalMeshEditorSubsystem, 'get_bone_names') else []
        if not bones:
            try:
                bones = [str(skel.get_reference_pose_bone_name(i)) for i in range(200)]
            except Exception:
                bones = []
        L.append('bones(%d): %s' % (len(bones), ', '.join(bones[:90])))
        b = sk.get_bounds()
        L.append('bounds origin=%s extent=%s' % (b.origin, b.box_extent))
        L.append('materials: %s' % [m.material_slot_name for m in sk.materials] if hasattr(sk, 'materials') else 'materials n/a')
open(unreal.Paths.project_saved_dir() + 'DCC_goblin_import.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
