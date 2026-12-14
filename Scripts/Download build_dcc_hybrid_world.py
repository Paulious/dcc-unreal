"""DCC Unreal POC: hybrid cavern and branching labyrinth blockout.
Run from Unreal Editor Python in a NEW empty saved level. No external assets.
Creates actors prefixed DCC_HYB_; does not save automatically.
"""
import unreal, math, random
random.seed(23)
P='DCC_HYB_'
lib=unreal.EditorLevelLibrary
if any(a.get_actor_label().startswith(P) for a in lib.get_all_level_actors()):
    raise RuntimeError('Hybrid actors already present; stopped to prevent duplicates')
cube=unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
cone=unreal.load_asset('/Engine/BasicShapes/Cone.Cone')
cylinder=unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
if not all((cube,cone,cylinder)): raise RuntimeError('Built-in shapes unavailable')

def spawn(name,xyz,scale,shape=cube):
    a=lib.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*xyz))
    a.set_actor_label(P+name)
    a.static_mesh_component.set_static_mesh(shape)
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a

def light(name,xyz,rgb,power=2600,radius=1100):
    a=lib.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*xyz))
    a.set_actor_label(P+name)
    c=a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property('intensity',float(power))
    c.set_editor_property('attenuation_radius',float(radius))
    c.set_editor_property('light_color',unreal.Color(*rgb,255))
    return a

# Main cavern: 90m by 70m, with 12m ceiling and connected districts.
spawn('CavernFloor',(0,0,-40),(90,70,.8))
spawn('CavernCeiling',(0,0,1260),(90,70,1.2))
for name,pos,scale in [
 ('NorthWall',(0,3550,600),(92,1.5,13)),
 ('SouthWall',(0,-3550,600),(92,1.5,13)),
 ('WestWall',(-4550,0,600),(1.5,72,13)),
 ('EastWall',(4550,0,600),(1.5,72,13))]:spawn(name,pos,scale)

# Central plaza and broad navigable roads.
spawn('CentralPlaza',(0,0,8),(15,15,.16),cylinder)
for name,xyz,scale in [
 ('RoadEast',(2250,0,5),(45,5,.1)),('RoadWest',(-2250,0,5),(45,5,.1)),
 ('RoadNorth',(0,1700,5),(5,34,.1)),('RoadSouth',(0,-1700,5),(5,34,.1))]:spawn(name,xyz,scale)

# Four neighborhoods: town, safe guild, ruins, descent approach.
# Buildings are intentionally simple, with generous walking space.
for i,(x,y) in enumerate([(1500,1300),(2400,1300),(1500,2300),(2600,2300),(3500,1800)]):
    spawn('TownHouse'+str(i),(x,y,180),(5.0,4.0,3.6))
    spawn('TownRoof'+str(i),(x,y,400),(6,5,.8))
    light('TownWindow'+str(i),(x,y-280,230),(255,168,78),1500,600)
spawn('GuildHall',(-2350,1550,280),(12,8,5.6))
spawn('GuildRoof',(-2350,1550,600),(13,9,1.0))
light('GuildBeacon',(-2350,1000,480),(255,180,95),5000,1300)
# Safe-room marker with perimeter pylons. No protection logic yet.
spawn('SafeRoomPlatform',(-2200,200,15),(10,8,.3))
for i,(x,y) in enumerate([(-2650,-150),(-1750,-150),(-2650,550),(-1750,550)]):
    spawn('SafePylon'+str(i),(x,y,180),(.8,.8,3.6))
    light('SafeGlow'+str(i),(x,y,380),(65,145,255),1900,650)
# Ruins and hazard zone on eastern side.
for i,(x,y) in enumerate([(1900,-1300),(2600,-1800),(3400,-1400)]):
    spawn('RuinColumn'+str(i),(x,y,360),(1.7,1.7,7.2))
    spawn('RuinSlab'+str(i),(x+180,y+100,50),(4,2,1))
light('RuinWarning',(2600,-1500,550),(255,85,65),4300,1300)

# Giant stalactites and columns establish enclosed cavern scale.
for i,(x,y) in enumerate([(-3500,-2400),(-3000,2500),(0,2600),(3400,2600),(3000,-2600)]):
    spawn('CavernColumn'+str(i),(x,y,630),(3.5,3.5,12.6),cylinder)
for i,(x,y) in enumerate([(-1200,2500),(700,2100),(1600,-2600),(-2500,-2500)]):
    spawn('CeilingSpire'+str(i),(x,y,1040),(2.4,2.4,4.2),cone)
for i,(x,y) in enumerate([(-700,-800),(700,900),(3600,100),(-3600,600)]):
    spawn('Crystal'+str(i),(x,y,210),(1.8,1.8,4.2),cone)
    light('CrystalGlow'+str(i),(x,y,380),(55,125,255),3800,1150)

# Labyrinth tunnels branching from south side, with three connected rooms.
# Tunnel is 7m wide, 6m tall, enclosed with solid walls and roof.
def tunnel(name,x0,y0,x1,y1,width=700,height=650):
    if x0!=x1 and y0!=y1: raise ValueError('Only axis-aligned tunnels')
    cx=(x0+x1)/2;cy=(y0+y1)/2
    length=abs(x1-x0) or abs(y1-y0)
    if x0==x1:
        spawn(name+'Floor',(cx,cy,-35),(width/100,length/100,.7))
        spawn(name+'Roof',(cx,cy,height+35),(width/100,length/100,.7))
        for s in (-1,1):spawn(name+'Wall'+str(s),(cx+s*(width/2+35),cy,height/2),(.7,length/100,height/100))
    else:
        spawn(name+'Floor',(cx,cy,-35),(length/100,width/100,.7))
        spawn(name+'Roof',(cx,cy,height+35),(length/100,width/100,.7))
        for s in (-1,1):spawn(name+'Wall'+str(s),(cx,cy+s*(width/2+35),height/2),(length/100,.7,height/100))
# Tunnel openings in the cavern boundary are represented by tunnel starting inside the cavern.
# These tunnels are traversable but the cavern's solid south wall remains a blocker.
# A portal opening is made by omitting the relevant wall segment in a future iteration.
tunnel('SouthPassage',0,-2900,0,-6500)
# Side chambers at southern end; each connects through the main passage footprint.
for name,x,y in [('Scavenger',0,-7100),('Boss',-2400,-7100),('Descent',2400,-7100)]:
    spawn(name+'Floor',(x,y,-40),(38,20,.8))
    spawn(name+'Roof',(x,y,710),(38,20,.8))
    # Open-sided chamber blockout, to preserve navigability until doorway meshes exist.
    light(name+'Light',(x,y,560),(100,135,235) if name!='Descent' else (255,165,75),4200,1600)
# Connector floor strips across room footprints.
spawn('BossConnector',(-1200,-7100,-30),(24,6,.6))
spawn('DescentConnector',(1200,-7100,-30),(24,6,.6))
spawn('DescentGateLeft',(2200,-7600,260),(1.2,1.2,5.2))
spawn('DescentGateRight',(2800,-7600,260),(1.2,1.2,5.2))
spawn('DescentGateTop',(2500,-7600,560),(7,1.2,1.2))
light('DescentBeacon',(2500,-7400,520),(255,155,65),6200,1500)
# Spawn in the main plaza. GameMode must use ThirdPerson character for play.
a=lib.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,170))
a.set_actor_label(P+'PlayerStart')
unreal.log('DCC hybrid world blockout generated. Save manually; no NPC AI, teleports or gameplay yet.')
unreal.log_warning('South cavern wall currently blocks passage: tunnel is visual-only until doorway opening is cut.')
