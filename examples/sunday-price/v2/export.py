import numpy as np
s.frame_set(1)
dg=b.context.evaluated_depsgraph_get()
groups={};moving=[];mouths=[]
for o in list(s.objects):
 if o.type not in ('MESH','FONT','CURVE'):continue
 root=o
 while root.parent:root=root.parent
 group=9 if root==town else int(round(root.location.x/10)) if root in [home,door,shop,night,kitchen,booth,board] else 8
 dynamic=group==8 or group==9 and any(p.name.startswith('Pedestrian') for p in [o.parent,o.parent.parent if o.parent else None] if p)
 if o.data==cube and not o.modifiers:
  m=o.modifiers.new('Soft seam','BEVEL');m.width=.036;m.segments=2
 if o.type=='MESH' and o.data==sphere:
  for face in sphere.polygons:face.use_smooth=True
 groups.setdefault(group,[]).append((o,dynamic))
b.context.view_layer.update()
for group,objects in groups.items():
 verts=[]
 for o,dyn in objects:
  e=o.evaluated_get(dg);mesh=e.to_mesh();mesh.calc_loop_triangles()
  if not len(mesh.loop_triangles):e.to_mesh_clear();continue
  idx=-1
  if dyn:
   idx=len(moving);moving.append(o)
   if o in [r[5] for r in [N,H,E,C,Y,F]]:mouths.append((idx,o))
  else:mesh.transform(o.matrix_world)
  n=len(mesh.vertices);p=np.empty(n*3,'f');mesh.vertices.foreach_get('co',p)
  ix=np.empty(len(mesh.loop_triangles)*3,'i');mesh.loop_triangles.foreach_get('vertices',ix)
  pos=p.reshape(-1,3)[ix]
  if o.data==sphere:
   no=np.empty_like(p);mesh.vertices.foreach_get('normal',no);nor=no.reshape(-1,3)[ix]
  else:
   v=pos.reshape(-1,3,3);nor=np.repeat(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),3,axis=0)
  ar=np.empty((len(ix),10),'f');ar[:,:3]=pos;ar[:,3:6]=nor;ar[:,6:9]=o.color[:3];ar[:,9]=idx
  verts.append(ar);e.to_mesh_clear()
 np.save(base/f'g{group}',np.vstack(verts))
print('GEOMETRY',len(moving),flush=True)
M=np.zeros((2040,len(moving),4,4),'f');cams=[]
for f in range(1,2041):
 s.frame_set(f)
 cams.append([*cam.location,cam.data.lens,*cam.rotation_euler])
 for i,o in enumerate(moving):
  if f>97 and o.parent and (o.parent.name.startswith(('Stride','Pedestrian'))):continue
  M[f-1,i]=o.matrix_world
 for i,o in mouths:
  M[f-1,i,3,0]=o.data.splines[0].points[0].co.z+.137
 if f%240==0:print('CACHE',f,flush=True)
np.savez(base/'anim',m=M,c=cams)
