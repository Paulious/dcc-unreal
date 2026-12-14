"""Read-only: list Soul: Cave static meshes with bounds (cm) to Saved/DCC_soulcave_meshes.txt, then quit."""
import unreal
out = []
for folder in ('Bricks', 'Building', 'Building_Slum', 'Rocks', 'Unified', 'Merged', 'Nature'):
    root = '/Game/SoulCave/Environment/Meshes/' + folder
    for p in sorted(unreal.EditorAssetLibrary.list_assets(root, recursive=True, include_folder=False)):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            b = a.get_bounds()
            s = b.box_extent * 2
            out.append('%s | %s | %.0f x %.0f x %.0f | mats=%d | collision=%s' % (
                folder, p.split('.')[0].rsplit('/', 1)[-1], s.x, s.y, s.z, len(a.static_materials),
                a.get_editor_property('body_setup').get_editor_property('collision_trace_flag').name if a.get_editor_property('body_setup') else 'none'))
with open(unreal.Paths.project_saved_dir() + 'DCC_soulcave_meshes.txt', 'w') as f:
    f.write('\n'.join(out))
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
