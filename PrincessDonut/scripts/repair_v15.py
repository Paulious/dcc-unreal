# Refit skeleton to the mesh and rebuild skin weights. Opens v03, saves as v04 (never overwrites).
import bpy, sys, os, math
from mathutils import Vector
SRC=bpy.data.filepath; VAR=sys.argv[sys.argv.index('--')+1]; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v15%s.blend'%VAR)
assert not os.path.exists(DST), 'exists'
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
import numpy as np
def build_mask():
    """Smooth n x G 'allowed influence' mask: side of body + distance from the bone, per bone."""
    n=len(me.data.vertices); names=[g.name for g in me.vertex_groups]
    P=np.array([v.co[:] for v in me.data.vertices])
    M=np.ones((n,len(names)))
    LIMS={'Front_Shoulder':0.13,'Front_Upper':0.14,'Rear_Hip':0.15,'Rear_Upper':0.13,'Tail':0.22,'Front_Lower':0.15,'Front_Paw':0.15,'Rear_Lower':0.15,'Rear_Paw':0.15,'Head':0.26,'Neck_02':0.20,'Neck_01':0.18}
    def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
    for gi,nm in enumerate(names):
        h,t=seg[nm]; h=np.array(h); t=np.array(t); ab=t-h
        tt=np.clip(((P-h)@ab)/max(ab@ab,1e-9),0,1); d=np.linalg.norm(P-(h+tt[:,None]*ab),axis=1)
        key=nm.replace('_L_','_').replace('_R_','_'); key='Tail' if nm.startswith('Tail') else key
        if key in LIMS:
            L_=LIMS[key]; M[:,gi]*=1-ss((d-0.7*L_)/(0.5*L_))
        if nm not in ('Head','Neck_02','Neck_01'):   # head zone belongs to Head/Neck only
            dh=np.linalg.norm(P-np.array([0,-0.45,0.33]),axis=1); prot=np.maximum(1-ss((dh-0.14)/0.08),ss((P[:,2]-0.18)/0.06)*ss((-0.26-P[:,1])/0.06)); M[:,gi]*=1-prot
        if nm=='Head': M[:,gi]*=ss((P[:,2]-0.02)/0.10)
        if nm in ('Neck_01','Neck_02'): M[:,gi]*=ss((P[:,2]+0.02)/0.10)
        if nm in ('Pelvis','Spine_01','Spine_02','Chest'): M[:,gi]*=ss((P[:,2]+0.34)/0.10)   # spine never reaches the lower legs
        if '_L_' in nm: M[:,gi]*=(ss((-P[:,0]-0.02)/0.06) if VAR!='b' else ss((-P[:,0]+0.06)/0.14))     # full by x=-0.08, zero at x>-0.02
        if '_R_' in nm: M[:,gi]*=(ss((P[:,0]-0.02)/0.06) if VAR!='b' else ss((P[:,0]+0.06)/0.14))
    return M
def smooth(iters=60,f=0.5,extra=200,zlo=-0.30,zhi=-0.08,final=6):
    n=len(me.data.vertices); G=len(me.vertex_groups)
    W=np.zeros((n,G),dtype=np.float64)
    for v in me.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    M=build_mask()
    ed=np.array([e.vertices[:] for e in me.data.edges]); a_=np.concatenate([ed[:,0],ed[:,1]]); b_=np.concatenate([ed[:,1],ed[:,0]])
    deg=np.bincount(a_,minlength=n).astype(np.float64); deg[deg==0]=1
    z=np.array([v.co.z for v in me.data.vertices])
    t=np.clip((z-zlo)/(zhi-zlo),0,1); ramp=(t*t*(3-2*t))[:,None]
    def norm(W):
        s_=W.sum(1,keepdims=True); return np.where(s_>1e-9,W/np.where(s_>1e-9,s_,1),W)
    def step(W,fv):
        acc=np.zeros_like(W); np.add.at(acc,a_,W[b_]); acc/=deg[:,None]
        return norm(((1-fv)*W+fv*acc)*M)
    def trunc(W,k=4):
        idx=np.argpartition(-W,k,axis=1)[:,k:]; W=W.copy(); np.put_along_axis(W,idx,0,axis=1); return norm(W)
    W=norm(W*M)
    for _ in range(iters): W=step(W,f)
    for _ in range(extra): W=step(W,f*ramp)
    W=trunc(W)
    for _ in range(final): W=trunc(step(W,0.5))
    W[W<0.005]=0
    for g in me.vertex_groups: g.remove(range(n))
    for gi in range(G):
        idx=np.nonzero(W[:,gi])[0]
        for i in idx: me.vertex_groups[gi].add([int(i)],float(W[i,gi]),'REPLACE')
smooth(**({'a':dict(extra=0,iters=0,final=2),'b':dict(extra=500),'c':dict(extra=500,iters=100)}[VAR]))
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
print('unweighted final:',sum(1 for v in me.data.vertices if total(v)<0.01))
bpy.ops.wm.save_as_mainfile(filepath=DST)
print('SAVED',DST)
