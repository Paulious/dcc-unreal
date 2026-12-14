# Refit skeleton to the mesh and rebuild skin weights. Opens v03, saves as v04 (never overwrites).
import bpy, sys, os, math
from mathutils import Vector
SRC=bpy.data.filepath; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v04.blend')
assert not os.path.exists(DST), 'v04 exists'
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
for pb in arm.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0); pb.rotation_mode='QUATERNION'
# --- new joint layout (head, tail); L side given, R mirrored (x -> -x) ---
C={ # centre-line bones
 'Root':((0,0.0,-0.30),(0,0.0,-0.18)),
 'Pelvis':((0,0.31,0.05),(0,0.19,0.08)),
 'Spine_01':((0,0.19,0.08),(0,0.03,0.09)),
 'Spine_02':((0,0.03,0.09),(0,-0.12,0.10)),
 'Chest':((0,-0.12,0.10),(0,-0.26,0.12)),
 'Neck_01':((0,-0.26,0.12),(0,-0.35,0.22)),
 'Neck_02':((0,-0.35,0.22),(0,-0.40,0.30)),
 'Head':((0,-0.40,0.30),(0,-0.55,0.33)),
 'Tail_01':((0.00,0.31,0.05),(0.02,0.37,0.10)),
 'Tail_02':((0.02,0.37,0.10),(0.04,0.44,0.17)),
 'Tail_03':((0.04,0.44,0.17),(0.05,0.45,0.27)),
 'Tail_04':((0.05,0.45,0.27),(0.05,0.43,0.36)),
 'Tail_05':((0.05,0.43,0.36),(0.05,0.41,0.45)),
 'Tail_06':((0.05,0.41,0.45),(0.05,0.39,0.53)),
}
L={ # left-side bones (x negative)
 'Front_L_Shoulder':((-0.06,-0.22,0.14),(-0.14,-0.31,0.00)),
 'Front_L_Upper':((-0.14,-0.31,0.00),(-0.135,-0.26,-0.22)),
 'Front_L_Lower':((-0.135,-0.26,-0.22),(-0.13,-0.27,-0.40)),
 'Front_L_Paw':((-0.13,-0.27,-0.40),(-0.133,-0.38,-0.505)),
 'Rear_L_Hip':((-0.15,0.27,0.05),(-0.155,0.23,-0.15)),
 'Rear_L_Upper':((-0.155,0.23,-0.15),(-0.145,0.37,-0.35)),
 'Rear_L_Lower':((-0.145,0.37,-0.35),(-0.152,0.31,-0.46)),
 'Rear_L_Paw':((-0.152,0.31,-0.46),(-0.155,0.22,-0.51)),
}
bpy.context.view_layer.objects.active=arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb=arm.data.edit_bones
def setb(n,h,t):
    b=eb[n]; b.use_connect=False; b.head=Vector(h); b.tail=Vector(t); b.roll=0
for n,(h,t) in C.items(): setb(n,h,t)
for n,(h,t) in L.items():
    setb(n,h,t); r=n.replace('_L_','_R_'); setb(r,(-h[0],h[1],h[2]),(-t[0],t[1],t[2]))
bpy.ops.armature.select_all(action='SELECT')
bpy.ops.armature.calculate_roll(type='GLOBAL_POS_X')
bpy.ops.object.mode_set(mode='OBJECT')
arm.data.bones['Root'].use_deform=False
# --- rebuild weights: clear groups, automatic (heat) weights on the fitted bones ---
for m in list(me.modifiers): me.modifiers.remove(m)
me.vertex_groups.clear()
bpy.ops.object.select_all(action='DESELECT')
me.parent=None; me.matrix_world.identity()
me.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('groups after auto:',len(me.vertex_groups))
# --- cleanup ---
mw=me.matrix_world; vg={g.name:g for g in me.vertex_groups}
seg={b.name:(Vector(b.head_local),Vector(b.tail_local)) for b in arm.data.bones}
def sd(p,a,b):
    ab=b-a; t=max(0,min(1,(p-a).dot(ab)/max(ab.length_squared,1e-9))); return (p-(a+ab*t)).length
LIM={'Front':0.16,'Rear':0.2,'Tail':0.22,'Neck':0.2}
removed=0
for v in me.data.vertices:
    p=v.co
    for g in list(v.groups):
        n=me.vertex_groups[g.group].name
        kill=False
        if '_L_' in n and p.x>0.03: kill=True
        if '_R_' in n and p.x<-0.03: kill=True
        pre=n.split('_')[0]
        if not kill and pre in LIM and sd(p,*seg[n])>LIM[pre]: kill=True
        if kill: me.vertex_groups[g.group].remove([v.index]); removed+=1
print('removed influences:',removed)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); me.select_set(True); bpy.context.view_layer.objects.active=me
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
unw=sum(1 for v in me.data.vertices if sum(g.weight for g in v.groups)<0.01)
print('unweighted after cleanup:',unw)
bpy.ops.wm.save_as_mainfile(filepath=DST)
print('SAVED',DST)
