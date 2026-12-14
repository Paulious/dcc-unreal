import bpy, bmesh
me=bpy.data.objects['Mesh_0']; bm=bmesh.new(); bm.from_mesh(me.data); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); c=[]
    while st:
        x=st.pop(); c.append(x)
        for e in x.link_edges:
            o=e.other_vert(x)
            if o.index not in seen: seen.add(o.index); st.append(o)
    isl.append(c)
isl.sort(key=len,reverse=True)
print('ISLANDS',len(isl),[len(i) for i in isl[:15]])
for i in isl[:8]:
    xs=[v.co for v in i]; print('ISL',len(i),[round(min(p[k] for p in xs),2) for k in range(3)],[round(max(p[k] for p in xs),2) for k in range(3)])
nm=sum(1 for e in bm.edges if len(e.link_faces)!=2); print('NONMANIFOLD edges',nm)
