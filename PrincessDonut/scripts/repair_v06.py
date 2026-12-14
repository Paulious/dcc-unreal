# Refit skeleton to the mesh and rebuild skin weights. Opens v03, saves as v04 (never overwrites).
import bpy, sys, os, math
from mathutils import Vector
SRC=bpy.data.filepath; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v06.blend')
assert not os.path.exists(DST), 'v06 exists'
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
def smoothstep(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
for v in me.data.vertices:
    p=v.co
    for g in list(v.groups):
        n=me.vertex_groups[g.group].name
        f=1.0
        if '_L_' in n: f*=smoothstep((-p.x+0.05)/0.10)   # 1 on the left, fades to 0 across the centre line
        if '_R_' in n: f*=smoothstep((p.x+0.05)/0.10)
        pre=n.split('_')[0]
        if pre in LIM:
            d=sd(p,*seg[n]); f*=1.0-smoothstep((d-LIM[pre]*0.6)/(LIM[pre]*0.5))
        if f<0.999:
            me.vertex_groups[g.group].add([v.index],g.weight*f,'REPLACE'); removed+=1
print('removed influences:',removed)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); me.select_set(True); bpy.context.view_layer.objects.active=me
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
import bmesh
def total(v): return sum(g.weight for g in v.groups)
def propagate():
    bm=bmesh.new(); bm.from_mesh(me.data); bm.verts.ensure_lookup_table()
    todo=[v.index for v in me.data.vertices if total(v)<0.01]
    print('unweighted before propagate:',len(todo))
    it=0
    while todo and it<60:
        it+=1; nxt=[]; add={}
        for i in todo:
            acc={}; cnt=0
            for e in bm.verts[i].link_edges:
                o=e.other_vert(bm.verts[i]).index; ov=me.data.vertices[o]
                if total(ov)>=0.01 and o not in todo_set:
                    cnt+=1
                    for g in ov.groups: acc[g.group]=acc.get(g.group,0)+g.weight
            if cnt: add[i]=acc
            else: nxt.append(i)
        for i,acc in add.items():
            for gi,w in acc.items(): me.vertex_groups[gi].add([i],w/len(acc) if False else w,'REPLACE')
        todo=nxt
        globals()['todo_set']=set(todo)
    bm.free(); print('propagate iterations',it,'left',len(todo))
todo_set=set(v.index for v in me.data.vertices if total(v)<0.01)
propagate()
def smooth(iters=3,f=0.5):
    bm=bmesh.new(); bm.from_mesh(me.data); bm.verts.ensure_lookup_table()
    n=len(me.data.vertices)
    W=[{g.group:g.weight for g in v.groups} for v in me.data.vertices]
    nb=[[e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges] for i in range(n)]
    for _ in range(iters):
        N=[]
        for i in range(n):
            acc={}
            for o in nb[i]:
                for gi,w in W[o].items(): acc[gi]=acc.get(gi,0)+w/len(nb[i])
            d={}
            for gi in set(W[i])|set(acc): d[gi]=(1-f)*W[i].get(gi,0)+f*acc.get(gi,0)
            N.append(d)
        W=N
    for g in me.vertex_groups: g.remove(range(n))
    for i in range(n):
        for gi,w in W[i].items():
            if w>0.01: me.vertex_groups[gi].add([i],w,'REPLACE')
    bm.free()
smooth(iters=4)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
print('unweighted final:',sum(1 for v in me.data.vertices if total(v)<0.01))
bpy.ops.wm.save_as_mainfile(filepath=DST)
print('SAVED',DST)
