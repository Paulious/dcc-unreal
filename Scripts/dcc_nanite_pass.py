"""Unreal Editor Python: enable Nanite on the heavy static Soul: Cave meshes where it helps, and nowhere else.

Rules (a mesh is enabled only if ALL hold):
  * lives under /Game/SoulCave/Environment/Meshes
  * at least MIN_VERTS vertices in LOD0 (small props gain nothing)
  * not foliage/cards/FX by name, and every material is OPAQUE (translucent/additive/modulate/masked disqualify)
  * not already Nanite
Set APPLY = True for a dry run (reports only, saves nothing).
Report: <project>/Saved/DCC_nanite_report.txt
"""
import unreal

APPLY = True
MIN_VERTS = 3000
ROOT = '/Game/SoulCave/Environment/Meshes'
SKIP_WORDS = ('leaf', 'leaves', 'grass', 'fog', 'godray', 'cards', 'fern', 'foliage', 'bush', 'glow', 'water', 'splash', 'plane_100', 'tree', 'aspen', 'roots')
REPORT = unreal.Paths.project_saved_dir() + 'DCC_nanite_report.txt'
LINES = []


def say(m):
    LINES.append(m)
    unreal.log('[DCC] ' + m)


esl = unreal.EditorStaticMeshLibrary
sm_ss = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
enable, skip_small, skip_name, skip_blend, already, errors = [], [], [], [], [], []

for path in sorted(unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)):
    asset = unreal.load_asset(path)
    if not isinstance(asset, unreal.StaticMesh):
        continue
    name = path.split('.')[0].rsplit('/', 1)[-1]
    try:
        ns = asset.get_editor_property('nanite_settings')
        if ns.get_editor_property('enabled'):
            already.append(name)
            continue
        verts = esl.get_number_verts(asset, 0)
        if any(w in name.lower() for w in SKIP_WORDS):
            skip_name.append(name)
            continue
        if verts < MIN_VERTS:
            skip_small.append('%s (%d)' % (name, verts))
            continue
        bad = None
        for sm in asset.static_materials:
            mi = sm.get_editor_property('material_interface')
            base = mi.get_base_material() if isinstance(mi, unreal.MaterialInstance) else mi
            if base and base.get_editor_property('blend_mode') in (unreal.BlendMode.BLEND_TRANSLUCENT, unreal.BlendMode.BLEND_ADDITIVE, unreal.BlendMode.BLEND_MODULATE, unreal.BlendMode.BLEND_ALPHA_COMPOSITE, unreal.BlendMode.BLEND_MASKED):
                bad = base.get_name()
        if bad:
            skip_blend.append('%s (material %s is not opaque)' % (name, bad))
            continue
        enable.append((path, name, verts))
    except Exception as ex:
        errors.append('%s: %s' % (name, ex))

say('Mode: %s' % ('APPLY' if APPLY else 'DRY RUN (nothing saved)'))
say('Already Nanite: %d | Would enable: %d | Skipped small: %d | Skipped by name: %d | Skipped non-opaque: %d | Errors: %d' % (
    len(already), len(enable), len(skip_small), len(skip_name), len(skip_blend), len(errors)))
for p, n, v in enable:
    say('  ENABLE  %-55s %7d verts' % (n, v))
for s in skip_blend:
    say('  SKIP    %s' % s)
for e in errors:
    say('  ERROR   %s' % e)

done = 0
if APPLY:
    for p, n, v in enable:
        try:
            asset = unreal.load_asset(p)
            ns = asset.get_editor_property('nanite_settings')
            ns.set_editor_property('enabled', True)
            asset.set_editor_property('nanite_settings', ns)
            if unreal.EditorAssetLibrary.save_loaded_asset(asset, False):
                done += 1
            else:
                say('  SAVE FAILED %s' % n)
        except Exception as ex:
            say('  APPLY ERROR %s: %s' % (n, ex))
    say('Applied and saved: %d of %d' % (done, len(enable)))

with open(REPORT, 'w') as f:
    f.write('\n'.join(LINES) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
