import bpy, numpy as np, math, os
src=open(r'D:/Projects/DCC-Unreal/DCC_Unreal_poc/PrincessDonut/scripts/build_anims_v17.py').read().split("NF=48")[0]
src=src.replace("assert not os.path.exists(DST)","")
exec(src)
def worst():
    em=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); pos=np.array([v.co[:] for v in em.vertices])
    ab=np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-rl); k=ab.argmax(); return ab.max()*100,rest_mesh[ed[k,0]]
# idle, one component at a time
def comp(name,fn):
    best=(0,None)
    for f in range(0,90,6):
        reset(); fn(f/90); bpy.context.view_layer.update(); w=worst()
        if w[0]>best[0]: best=w
    print('IDLE-COMP %-12s max %.2f cm at %s'%(name,best[0],np.round(best[1],2)))
TAU=2*math.pi
comp('breath',lambda c:(setrel('Spine_01',RX(d2r(0.5)*math.sin(TAU*c))),setrel('Spine_02',RX(d2r(0.7)*math.sin(TAU*c))),setrel('Chest',RX(d2r(-0.9)*math.sin(TAU*c)))))
comp('neck+head',lambda c:(setrel('Neck_01',RZ(d2r(2.5)*math.sin(TAU*c))@RX(d2r(-2.0))),setrel('Neck_02',RZ(d2r(3.0)*math.sin(TAU*c-0.2))@RX(d2r(-3.0))),setrel('Head',RZ(d2r(4.0)*math.sin(TAU*c-0.4))@RX(d2r(-4.0)))))
comp('chin-up only',lambda c:(setrel('Neck_01',RX(d2r(-2))),setrel('Neck_02',RX(d2r(-3))),setrel('Head',RX(d2r(-4)))))
comp('tail',lambda c:[setrel('Tail_0%d'%i,RZ(d2r(A)*math.sin(TAU*(c-o)))) for i,(A,o) in enumerate([(3,0),(4,.05),(5,.1),(6,.15),(7,.2),(8,.25)],1)])
comp('legs at rest',lambda c:[pose_leg(s,k,0,0,walking=False) for s,k,o in GAIT])
# walk: location of worst edge per frame
for f in range(0,48,4):
    reset(); walk(f/48); bpy.context.view_layer.update(); w=worst(); print('WALKWORST f%02d %.2f cm at %s'%(f,w[0],np.round(w[1],2)))
