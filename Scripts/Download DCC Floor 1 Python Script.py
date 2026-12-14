"""Unreal Editor Python: original Floor 1-inspired dungeon blockout.
Run in L_DCC_TestChamber_v02 (not Play). Adds only DCC_F1_ actors.
Does not save, delete, or change existing actors. Unreal units: cm.
"""
import unreal
import random
random.seed(11)
P='DCC_F1_'
all_actors=unreal.EditorLevelLibrary.get_all_level_actors()
labels={a.get_actor_label() for a in all_actors}
if any(x.startswith(P) for x in labels):
    raise RuntimeError('DCC_F1_ actors already exist; refusing duplicate run.')
if 'DCC_POC_Floor' not in labels:
    raise RuntimeError('Open the saved DCC chamber level first.')
cube=unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
cone=unreal.load_asset('/Engine/BasicShapes/Cone.Cone')
if not cube or not cone: raise RuntimeError('Engine shapes missing')
def block(name,xyz,scale,shape=cube):
    a=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*xyz))
    a.set_actor_label(P+name)
    a.static_mesh_component.set_static_mesh(shape)
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a
def glow(name,xyz,color,power=2600,radius=650):
    a=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*xyz))
    a.set_actor_label(P+name)
    c=a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property('intensity',float(power))
    c.set_editor_property('attenuation_radius',float(radius))
    c.set_editor_property('light_color',unreal.Color(*color,255))
# Central chamber is existing 20m room. Add a safe guild corner, with desk, seats and noticeboard.
block('GuildDesk',(610,500,75),(3.6,1.1,1.5))
block('GuildNoticeboard',(945,450,310),(.3,4.0,2.8))
for i,(x,y) in enumerate([(450,250),(650,250),(850,250)]):
    block('GuildSeat'+str(i),(x,y,40),(.9,.9,.8))
glow('GuildWarmLight',(650,450,450),(255,175,100),3800,900)
# Distinct safe room marker: four blue-lit pylons around a rest platform.
block('SafePlatform',(-590,540,12),(5.5,5.5,.25))
for i,(x,y) in enumerate([(-850,300),(-330,300),(-850,790),(-330,790)]):
    block('SafePylon'+str(i),(x,y,140),(.5,.5,2.8))
    glow('SafeBeacon'+str(i),(x,y,280),(55,155,255),1200,350)
# Exploratory corridor beyond front door: connected geometry only, no gameplay trigger.
block('CorridorFloor',(0,-1550,-25),(5,12,.5))
block('CorridorRoof',(0,-1550,625),(5,12,.5))
for side,x in [('L',-275),('R',275)]:
    block('CorridorWall'+side,(x,-1550,300),(.5,12,6))
for i,y in enumerate([-1220,-1600,-1980]):
    glow('CorridorLight'+str(i),(0,y,480),(80,135,235),1800,500)
# Hazard demonstration: a conspicuous pedestal and pressure-plate-like floor tile.
block('HazardPedestal',(0,-1750,65),(1.4,1.4,1.3))
block('HazardPlate',(0,-1980,5),(2.5,2.5,.1))
# Decorative crystal clusters and uneven stonework: intentionally simple placeholders.
for i,(x,y) in enumerate([(-850,-550),(-720,-660),(790,-520),(860,-650)]):
    block('Crystal'+str(i),(x,y,90),(0.9,0.9,1.8),cone)
    glow('CrystalLight'+str(i),(x,y,180),(65,120,255),1700,440)
# Exit gateway symbolized by an arch, no teleport or level transition yet.
for side,x in [('L',-210),('R',210)]:
    block('ExitArch'+side,(x,-2150,220),(.7,.8,4.4))
block('ExitArchTop',(0,-2150,470),(5,.8,.7))
glow('ExitBeacon',(0,-2100,430),(255,165,75),3500,650)
unreal.log('DCC Floor 1-inspired blockout added. Save manually; no gameplay logic is installed.')
