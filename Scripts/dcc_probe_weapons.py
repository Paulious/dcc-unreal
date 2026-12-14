import unreal
L=[]
for p in unreal.EditorAssetLibrary.list_assets('/Game/Dungeon', True, False):
    n=p.split('/')[-1].split('.')[0]
    if any(k in n for k in ('Weapon','Spear','Axe','Sword','Mace','Dagger','Club','Helmet','Shield','Hammer','Flail','Halberd','Torch')):
        m=unreal.load_asset(p)
        if isinstance(m, unreal.StaticMesh):
            b=m.get_bounds()
            L.append('%s  ext=(%d,%d,%d) org=(%d,%d,%d)' % (p.split('.')[0], b.box_extent.x*2,b.box_extent.y*2,b.box_extent.z*2, b.origin.x,b.origin.y,b.origin.z))
open(unreal.Paths.project_saved_dir()+'DCC_weapons.txt','w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
