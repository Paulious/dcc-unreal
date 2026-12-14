import bpy, json, sys
from mathutils import Vector
out={}
arm=bpy.data.objects.get('PrincessDonut_Rig'); me=bpy.data.objects.get('Mesh_0')
out['objects']=[(o.name,o.type,tuple(round(x,3) for x in o.location)) for o in bpy.data.objects]
out['actions']=[a.name for a in bpy.data.actions]
out['blender']=bpy.app.version_string
out['mesh_parent']=me.parent.name if me.parent else None
out['mods']=[(m.type,getattr(m,'object',None) and m.object.name) for m in me.modifiers]
out['bones']={}
for b in arm.data.bones:
    h=arm.matrix_world@b.head_local; t=arm.matrix_world@b.tail_local
    out['bones'][b.name]=dict(head=[round(x,3) for x in h],tail=[round(x,3) for x in t],parent=b.parent.name if b.parent else None,len=round(b.length,3),connect=b.use_connect,deform=b.use_deform)
# weight spatial analysis
mw=me.matrix_world; vg={g.index:g.name for g in me.vertex_groups}
bones=out['bones']
def seg_dist(p,a,b):
    ab=b-a; t=max(0,min(1,(p-a).dot(ab)/max(ab.length_squared,1e-9))); return (p-(a+ab*t)).length
seg={n:(Vector(d['head']),Vector(d['tail'])) for n,d in bones.items()}
far={}; tot={}
for v in me.data.vertices:
    p=mw@v.co
    for g in v.groups:
        if g.weight<0.05: continue
        n=vg[g.group]; a,b=seg[n]; d=seg_dist(p,a,b)
        tot[n]=tot.get(n,0)+1
        if d>0.25: far[n]=far.get(n,0)+1
out['far_influence_gt25cm']={n:[far.get(n,0),tot[n]] for n in tot}
# influence of each leg bone: bounding box of verts with weight>0.3
bb={}
for n in tot:
    pts=[mw@v.co for v in me.data.vertices for g in v.groups if vg[g.group]==n and g.weight>0.3]
    if pts:
        bb[n]=[[round(min(p[i] for p in pts),2) for i in range(3)],[round(max(p[i] for p in pts),2) for i in range(3)],len(pts)]
out['dominant_bbox']=bb
# L/R cross contamination: left bones weighting verts on the other side
xs={}
for n in tot:
    if '_L_' in n or '_R_' in n:
        side=-1 if '_L_' in n else 1
        c=0;w=0
        for v in me.data.vertices:
            for g in v.groups:
                if vg[g.group]==n and g.weight>0.1:
                    w+=1
                    if (mw@v.co).x*side<-0.03: c+=1
        xs[n]=[c,w]
out['wrong_side']=xs
open(sys.argv[-1],'w').write(json.dumps(out,indent=1))
