import bpy, numpy as np, json, sys
me=bpy.data.objects['Mesh_0']; names=[g.name for g in me.vertex_groups]
W=np.zeros((len(me.data.vertices),len(names)))
for v in me.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
out=sys.argv[-1]; np.save(out+'.npy',W); json.dump(names,open(out+'.json','w')); print('EXPORTED',W.shape)
