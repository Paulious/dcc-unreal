import bpy, math, sys
from mathutils import Vector
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
for pb in arm.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=1400; sc.render.resolution_y=900
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_xray=True; sh.xray_alpha=0.35
me.color=(0.8,0.8,0.8,1); me.show_in_front=False
arm.hide_render=True
def mk(color):
    m=bpy.data.materials.new('m'); m.diffuse_color=color; return m
cols={'spine':(1,0.2,0.2,1),'front':(0.1,0.9,0.1,1),'rear':(0.2,0.4,1,1),'tail':(1,0.8,0,1),'head':(1,0.2,1,1)}
def kind(n):
    if n.startswith('Front'): return 'front'
    if n.startswith('Rear'): return 'rear'
    if n.startswith('Tail'): return 'tail'
    if n in('Neck_01','Neck_02','Head'): return 'head'
    return 'spine'
for b in arm.data.bones:
    k=kind(b.name); h=Vector(b.head_local); t=Vector(b.tail_local)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012,location=h)
    o=bpy.context.object; o.data.materials.append(mk(cols[k])); o.color=cols[k]; o.show_in_front=True
    d=t-h
    bpy.ops.mesh.primitive_cylinder_add(radius=0.004,depth=d.length,location=(h+t)/2)
    c=bpy.context.object; c.rotation_mode='QUATERNION'; c.rotation_quaternion=Vector((0,0,1)).rotation_difference(d); c.color=cols[k]; c.show_in_front=True
sh.color_type='OBJECT'
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(name,loc,rot,scale):
    co.location=loc; co.rotation_euler=[math.radians(a) for a in rot]; cam.ortho_scale=scale
    sc.render.filepath=sys.argv[-1]+name; bpy.ops.render.render(write_still=True)
shot('fit_side.png',(6,0,0),(90,0,90),1.5)
shot('fit_front.png',(0,-6,0),(90,0,0),1.3)
