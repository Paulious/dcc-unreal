import bpy, math, sys, json
from mathutils import Vector
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
sc=bpy.context.scene
# pose state
print('POSE nonzero:',[(b.name,tuple(round(x,3) for x in b.rotation_quaternion)) for b in arm.pose.bones if abs(b.rotation_quaternion.w-1)>1e-3 or b.location.length>1e-4])
# slices of the mesh: for y buckets give z range
mw=me.matrix_world
import collections
bk=collections.defaultdict(lambda:[9,-9])
for v in me.data.vertices:
    p=mw@v.co; k=round(p.y/0.05)*0.05
    bk[k][0]=min(bk[k][0],p.z); bk[k][1]=max(bk[k][1],p.z)
print('PROFILE y: zmin..zmax')
for k in sorted(bk): print(round(k,2),round(bk[k][0],2),round(bk[k][1],2))
sc.render.engine='BLENDER_WORKBENCH'
sc.render.resolution_x=1400; sc.render.resolution_y=900
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.75,0.75,0.78)
arm.show_in_front=True; arm.data.display_type='OCTAHEDRAL'
bpy.context.view_layer.objects.active=arm
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'
co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(name,loc,rot,scale):
    co.location=loc; co.rotation_euler=[math.radians(a) for a in rot]; cam.ortho_scale=scale
    sc.render.filepath=sys.argv[-1]+name; bpy.ops.render.render(write_still=True)
shot('side.png',(6,0,0),(90,0,90),1.5)    # looking along -X
shot('front.png',(0,-6,0),(90,0,0),1.5)   # looking along +Y toward tail
shot('top.png',(0,0,6),(0,0,0),1.5)
