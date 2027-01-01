import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))

import bpy as b, math,random
from math import sin,cos,pi
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='FLAT';sh.color_type='OBJECT';sh.show_object_outline=True;sh.object_outline_color=(.004,.002,.009)
s.display.render_aa='FXAA'
s.view_settings.view_transform='Standard'
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.render.film_transparent=True
s.frame_start=1;s.frame_end=240;s.render.fps=24
ink='151930';skin='ed999e';hair='19131c';yellow='e6e633';white='ffefdb'
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def obj(n,p,parent=None):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=p;return o
def shape(parent,p,r,c,n='Detail',box=False):
 if box:b.ops.mesh.primitive_cube_add()
 else:b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12)
 o=b.context.object;o.name=n;o.parent=parent;o.location=p;o.scale=r;o.color=rgb(c)
 if box:
  b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  m=o.modifiers.new('Rounded edges','BEVEL');m.width=min(r)*.85;m.segments=4
 return o
def rod(a,p,q,r,c):
 v=Vector(q)-Vector(p);o=shape(a,(Vector(p)+Vector(q))/2,(r,r,v.length*.5+r*.55),c);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def key(o,f,*props):
 for k in props:o.keyframe_insert(data_path=k,frame=f)
import json
def line(a,pts,r,col=ink):
 d=b.data.curves.new('Ink','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1
 sp=d.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for k,p in zip(sp.bezier_points,pts):
  k.co=p;k.handle_left_type=k.handle_right_type='AUTO'
 sp.bezier_points[0].radius=.25;sp.bezier_points[-1].radius=.25
 o=b.data.objects.new('Stroke',d);s.collection.objects.link(o);o.parent=a;o.color=rgb(col);return o
def hull(a,name,rings,col):
 vs=[];fs=[];N=56
 for i,(z,w,l,y,n) in enumerate(rings):
  for j in range(N):
   t=2*pi*j/N
   u=lambda x:math.copysign(abs(x)**n,x)
   vs.append((w*u(cos(t)),y+l*u(sin(t)),z))
   if i:
    h=i*N+j;k=i*N+(j+1)%N;fs.append((h-N,k-N,k,h))
 fs.extend([list(reversed(range(N))),list(range(len(vs)-N,len(vs)))])
 me=b.data.meshes.new(name);me.from_pydata(vs,[],fs);o=b.data.objects.new(name,me);s.collection.objects.link(o);o.parent=a;o.color=rgb(col);return o
def sweep(path,axis):
 out=[]
 for i,(*p,w,h) in enumerate(path):
  t=(Vector(path[min(len(path)-1,i+1)][:3])-Vector(path[max(i-1,0)][:3])).normalized()
  a=t.cross(Vector(axis)).normalized();v=t.cross(a)
  for j in range(16):
   u=j*pi/8;out.append(Vector(p)+a*(w*cos(u))+v*(h*sin(u)))
 return out
def limb(parent,name,path,col=skin,axis=(0,0,1)):
 vs=sweep(path,axis);fs=[]
 for i in range(len(vs)-16):
  j=i+1 if i%16!=15 else i-15
  fs.append((i,j,j+16,i+16))
 fs.extend([list(reversed(range(16))),list(range(len(vs)-16,len(vs)))])
 m=b.data.meshes.new(name);m.from_pydata(vs,[],fs);o=b.data.objects.new(name,m);s.collection.objects.link(o);o.parent=parent;o.color=rgb(col)
 mod=o.modifiers.new('Contour','SUBSURF');mod.levels=1;mod.render_levels=1
 return o
def arm_geometry(path,hand,j):
 # Palm and all five digits are extrusions of the same closed arm surface.
 vs=sweep(path[:-2],(0,0,1));fs=[list(reversed(range(16)))]
 def bridge(ring,nxt,skip=-1):
  for m in range(len(ring)):
   if m!=skip:fs.append((ring[m-1],ring[m],nxt[m],nxt[m-1]))
 def add(points):
  start=len(vs)
  vs.extend(hand.location+hand.rotation_euler.to_matrix()@Vector(p) for p in points)
  return list(range(start,len(vs)))
 for r in range(16,len(vs),16):bridge(list(range(r-16,r)),list(range(r,r+16)))
 ring=list(range(len(vs)-16,len(vs)))
 for i,(y,w,z) in enumerate([(.014,.037,.028),(-.009,.044,.024),(-.047,.062,.022),(-.076,.063,.018)]):
  xx=[-1,-.548,-.512,-.034,.003,.47,.514,1]
  nxt=add([(v*w,y,side*z*(1-.18*v*v)) for side in [-1,1] for v in (xx if side<0 else xx[::-1])])
  if not i:
   # Align the elbow loop to avoid twisting a bent wrist.
   ix=min(range(16),key=lambda a:sum((vs[ring[(a+m)%16]]-vs[nxt[m]]).length_squared for m in range(16)))
   if 'seam' not in hand:hand['seam']=ix
   ix=hand['seam'];ring=ring[ix:]+ring[:ix]
  side=0 if j==1 else 8
  bridge(ring,nxt,side if i==2 else -1)
  if i==2:thumb=[ring[side-1],ring[side],nxt[side],nxt[side-1]]
  ring=nxt
 for m in range(7):
  base=[ring[m],ring[m+1],ring[14-m],ring[15-m]]
  if m%2:fs.append(base);continue
  d=m//2;length=[.079,.09,.083,.065][d if j>0 else 3-d]
  for t,r in [(.17,.016),(.47,.0145),(.7,.014),(.93,.012),(1,.007)]:
   x=(d-1.5)*(.031+.006*t);z=-.013*t*t
   reach=t*length
   if hand.get('carve'):
    theta=t*2.32;reach=.036*sin(theta);z=-.036*(1-cos(theta))
   nxt=add([(x+sx*r,-.076-reach,z+sz*r) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
   bridge(base,nxt);base=nxt
  fs.append(base)
 for t,r in [(.25,.019),(.63,.016),(.92,.014),(1,.008)]:
  nxt=add([(-j*(.052+.038*t),-.027-.066*t+sy*r,-.009*t+sz*r) for sy,sz in [(1,j),(1,-j),(-1,-j),(-1,j)]])
  bridge(thumb,nxt);thumb=nxt
 fs.append(thumb)
 return vs,fs
def arm_object(body,vs,fs):
 import bmesh
 mesh=b.data.meshes.new('Continuous arm')
 mesh.from_pydata(vs,[],fs);mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 assert all(e.is_manifold for e in bm.edges)
 seen=set();todo= [next(iter(bm.verts))]
 while todo:
  v=todo.pop()
  if v not in seen:
   seen.add(v);todo.extend(e.other_vert(v) for e in v.link_edges)
 assert len(seen)==len(bm.verts)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=b.data.objects.new('Arm with palm and five digits',mesh);s.collection.objects.link(o);o.parent=body;o.color=rgb(skin)
 mod=o.modifiers.new('Soft anatomy','SUBSURF');mod.levels=2;mod.render_levels=2
 return o
def pose(o,f,vs):
 if not o.data.shape_keys:o.shape_key_add(name='Rest')
 k=o.shape_key_add(name='Pose %03d'%f)
 for a,v in zip(k.data,vs):a.co=v
 for time,value in [(f-2,0),(f,1),(f+2,0)]:
  k.value=value;k.keyframe_insert(data_path='value',frame=time)
  for fc in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[-1:]:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'

random.seed(23)
def box(a,p,r,c):
 o=shape(a,p,r,c,'Joinery',True);o.modifiers[0].width=min(.009,min(r)*.6);return o
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def stroke(f):
 v=(f+4)%32
 return ease(v/19)*(1-ease((v-21)/11))
def tip(f):
 u=stroke(f)
 return Vector((-.108+.14*u,-.242+.063*sin(u*1.9),.103+.026*sin(pi*max(0,((f+4)%32-21)/11))))
axis=Vector((0,.56,.82849)).normalized()
forward=Vector((0,-axis.z,axis.y))
lateral=Vector((1,0,0))
def stroke_tip(f):
 if f<=1 or f%2:return tip(f)
 return (tip(f-1)+tip(f+1))*.5
def grasp(dad,f,body):
 side=-1 if dad else 1
 C=tip(f)+axis*(.303 if dad else .17)-body.location
 release=ease((f-155)/16) if dad else 0
 free=ease((f-166)/19) if dad else 0
 tremor=Vector((.01*sin(.86*f),.005*cos(.73*f),.009*sin(.89*f)))
 # Tangent to the back of the handle, with the opening moving away from the barrel.
 def place(x,ang,r,extension=0):
  start=.53 if ang>.53 else ang
  a=ang-(ang-start)*release
  r+=.00205 if dad else -.00145
  loc=C+axis*(x*side)+lateral*(side*(r*cos(a)+.071*release))+forward*(r*sin(a))
  loc+=release*extension*(forward*.83-lateral*side*.3)
  target=Vector((-.238,-.082,.28))-body.location+tremor
  return loc.lerp(target+Vector((x,-extension*.59-.032*(ang+.87),r-.055-.014*(ang+.87))),free)
 return place
def wrapped(vs,hand,dad,f,body):
 place=grasp(dad,f,body)
 size=1.04 if dad else .89
 # Reshape continuous wrist, metacarpals, and digit loops in the handle frame.
 for n in range(112,len(vs)):
  x,y,z=vs[n]-hand.location
  if n<176:
   m=(n-112)//16
   v=place(x*size,[-.94,-.56,.06,.53][m],[.081,.059,.053,.051][m]+z*size)
  elif n<256:
   m=((n-176)%20)//4
   theta=[.78,1.28,1.88,2.46,2.78][m]
   t=[.17,.47,.7,.93,1][m]
   v=place(x*size,theta,.049+z+.013*t*t,(theta-.53)*.037)
  else:
   m=(n-256)//4
   v=place(-.071*size+(.013 if n%4 in [0,1] else -.013),[-.62,-1.08,-1.64,-1.94][m],.055+z+.006)
  if dad:
   free=ease((f-166)/19)
   local=Vector((x,y,z))
   from mathutils import Euler
   vs[n]=v.lerp(hand.location+Euler((.67,-.13,-.68)).to_matrix()@local,free)
  else:vs[n]=v
def hinge(root,q,j,dad,f):
 a,b=((.26,.258) if j==1 else (.298,.289)) if dad else ((.25,.244) if j==-1 else (.266,.258))
 ray=q-root;dist=ray.length
 assert abs(a-b)<dist<a+b,(dad,j,dist)
 direction=ray.normalized()
 pole=Vector((((-.46+1.28*ease((f-156)/25)) if dad and j==1 else (-.55 if not dad and j==-1 else .51))*j,-.43,-1))
 bend=(pole-direction*direction.dot(pole)).normalized()
 reach=(dist*dist+a*a-b*b)/(2*dist)
 return root+direction*reach+bend*math.sqrt(max(0,a*a-reach*reach))
def actor(dad):
 global skin,hair
 k=3 if dad else 1
 skin='c87850' if dad else 'ed9e68';hair='29212a' if dad else '35202a'
 x=-.357 if dad else .316;z=.547 if dad else .381
 body=obj('Father' if dad else 'Son',(x,.368,0))
 shirt='26616a' if dad else 'd14c2e'
 w=.293 if dad else .222
 hull(body,'Linen shirt',[(h,w*v,.163*v,0,.67) for h,v in [(-.45,.82),(.01,.91),(z-.13,1),(z-.034,.96),(z+.037,.54),(z+.05,.35)]],shirt)
 shape(body,(0,0,z+.05),(.086,.084,.154),skin)
 shape(body,(0,-.015,z+.106),(.088,.082,.052),'914137')
 shape(body,(0,-.139,z-.022),(.13,.035,.076),'154451' if dad else '902f27')
 for j in (-1,1):
  line(body,[(j*.113,-.159,z+.008),(j*.081,-.183,z-.065),(0,-.183,z-.114)],.006,'dea970' if dad else 'ff9750')
  if dad:
   line(body,[(.01*j,-.171,z-.11),(.012*j,-.168,z-.255),(.016*j,-.16,z-.414)],.002,'164253')
   for u in range(4):shape(body,(0,-.168,z-.134-u*.079),(.009,.005,.009),'e6b377')
  for m in range(3):line(body,[(j*(.14+.017*m),-.155,z-.104),(j*.13,-.161,z-.185),(j*.15,-.15,z-.277)],.002,'183942' if dad else 'ad3226')
  hand=obj('Grip',(0,0,0),body)
  hand['carve']=False
  top=Vector((j*w*.81,-.023,z-.075))
  sleeve=rod(body,top,top+Vector((.04,-.11,-.19)),.104,shirt)
  for f in range(1,242,2):
   active=(dad and j==1) or (not dad and j==-1)
   root=top.copy()
   if active:
    q=grasp(dad,f,body)(0,-.94,.081)
    hand.rotation_euler=(0,0,0)
   else:
    q=Vector((-.688,-.013,.036) if dad else (.327,-.098,.132))-body.location
    hand.rotation_euler=(.03,0,-.19*j)
   elbow=hinge(root,q,j,dad,f)
   hand.location=q;key(hand,f,'location','rotation_euler')
   path=[(*pt,r*(1 if dad else .84),r*.88*(1 if dad else .84)) for pt,r in [(root,.078),(root.lerp(elbow,.48),.072),(root.lerp(elbow,.85),.06),(elbow,.059),(elbow.lerp(q,.19),.055),(elbow.lerp(q,.45),.052),(elbow.lerp(q,.88),.038),(q,.031),(q,.03)]]
   vs,fs=arm_geometry(path,hand,j)
   if active:wrapped(vs,hand,dad,f,body)
   if f==1:
    arm=arm_object(body,vs,fs)
   pose(arm,f,vs)
   sleeve.location=root.lerp(elbow,.235);sleeve.scale.z=(elbow-root).length*.48;sleeve.rotation_euler=(elbow-root).to_track_quat('Z','Y').to_euler();key(sleeve,f,'location','rotation_euler','scale')
 neck=obj('Neck pivot',(0,-.019,z+.104),body);h=obj('Face',(0,-.036,z+.261-(z+.104)),neck);h.scale=(.84,.86,.98) if dad else (.735,.77,.821)
 hull(h,'Jaw and temples',[(zz,w,l,y,.86) for zz,w,l,y in [(-.25,.06,.06,-.086),(-.219,.113,.112,-.052),(-.179,.16,.13,-.035),(-.063,.188,.176,0),(.076,.186,.18,0),(.157,.179,.165,0),(.23,.124,.118,0),(.255,.046,.05,0)]],skin)
 shape(h,(0,-.098,.237),(.067,.067,.041),hair)
 shape(h,(0,.079,.035),(.217,.229,.267),hair)
 for j in [-1,1]:
  shape(h,(j*.194,-.071,-.041),(.043,.041,.066),skin)
  line(h,[(j*.175,-.116,-.059),(j*.21,-.116,-.014),(j*.217,-.115,-.055)],.003)
  if False:
   shape(h,(j*.212,.026,-.111),(.075,.134,.096),hair)
   shape(h,(j*.132,-.071,.158),(.071,.123,.134),hair).rotation_euler.y=-j*.68;
   for u in range(10):
    v=u*.006
    line(h,[(j*.003,-.123,.257),(j*(.086+v),-.152+v,.193),(j*(.18+v),-.115+v,.056),(j*(.222+v),-.045+v,-.098),(j*(.164+v),-.048,-.178)],.026,hair)
  else:
   for u in range(7):
    shape(h,(j*(.02+u*.033),-.087,.211-u*.012),(.055,.093,.057+random.random()*.035 if dad else .075+random.random()*.057),hair).rotation_euler.y=j*.7
  if dad:
   for n in range(7):
    d=n*.005
    line(h,[(j*(.152+d),-.136,.154),(j*(.166+d),-.112,.095),(j*(.171+d),-.08,.037)],.003,'ada09b')
  for m in range(5):
   dx=.048+m*.013
   line(h,[(j*dx,-.19,-.028),(j*(dx+.005),-.19,-.036)],.0013,'642d37')
  eye=obj('Blink',(j*.076,-.175,-.009),h);eye.rotation_euler.z=j*.29
  shape(eye,(0,0,0),(.039,.009,.019),'fff1e6')
  pupil=obj('Focus',(0,-.012,0),eye)
  shape(pupil,(0,0,0),(.016,.004,.016),'473230')
  shape(pupil,(0,-.004,0),(.008,.003,.009),'1d1420')
  shape(pupil,(-.005,-.008,.007),(.0025,.001,.0025),'ffffff')
  line(eye,[(-.049,-.009,.009),(0,-.014,.024),(.049,-.009,.01)],.0028)
  line(eye,[(-.037,-.009,-.017),(0,-.014,-.022),(.036,-.009,-.017)],.0016,'973f4c')
  for f,dx in [(1,0),(8,0),(12,-.013),(94,-.012),(112,.012),(183,.005),(208,0),(209,-.016),(240,-.018)]:
   pupil.location.z=-.008 if f<205 else .003;pupil.location.x=(.008 if dad else -.009)+(.01*sin(f*.11));key(pupil,f,'location')
  for f in [17+k*4,114+k*5,208+k*3]:
   for dt,v in [(-2,1),(0,.07),(2,1)]:eye.scale.z=v;key(eye,f+dt,'scale')
  brow=line(h,[(j*.018,-.187,.108),(j*.033,-.186,.084),(j*.101,-.164,.08),(j*.147,-.132,.06)],.0014,hair)
  for m in range(14):
   d=m*.007
   line(brow,[(j*(.038+d),-.189+d*.35,.083-d*.14),(j*(.043+d),-.189+d*.35,.094-d*.14)],.0015,'512932')
  for f,v in [(1,0),(108,-.01),(184,0),(203,-.029),(221,-.016),(240,-.019)]:
   brow.location.z=v;key(brow,f,'location')
  for m in range(5):
   dx=.076+m*.012;dy=-.169+m*.004
   line(h,[(j*dx,dy,-.077),(j*(dx+.018),dy+.005,-.044)],.0012,'b85951')
 line(h,[(-.014,-.19,.039),(-.011,-.19,.003),(-.026,-.19,-.066),(-.016,-.19,-.076)],.002,'723539')
 line(h,[(.012,-.19,-.076),(.024,-.19,-.074)],.002)
 mouth=obj('Breath',(0,-.173,-.128),h)
 shape(mouth,(0,0,0),(.046,.007,.015),'d57661')
 line(mouth,[(-.054,-.008,-.003),(0,-.01,.004),(.054,-.008,-.003)],.0018)
 line(h,[(-.017,-.17,-.159),(.003,-.17,-.16),(.016,-.17,-.158)],.0018,'782f39')
 for f,v in [(1,.9),(14,1.4),(99,1),(117,.65),(196,1.2),(215,.46),(240,.6)]:
  mouth.scale.z=v;key(mouth,f,'scale')

 if dad:
  for j in (-1,1):
   rod(h,(j*.019,-.191,-.094),(j*.096,-.164,-.128),.023,hair)
   rod(h,(j*.022,-.193,.079),(j*.135,-.147,.063),.012,hair)
   for m in range(7):
    d=m*.007
    line(h,[(j*(.139+d),-.15+d,.092),(j*(.166+d),-.103+d,.159),(j*(.148+d),-.075,.21)],.005,'887277')
   for m in range(10):
    d=m*.011
    line(h,[(j*(.029+d),-.155+d*.1,-.205+d*.48),(j*(.022+d),-.151+d*.11,-.223+d*.53)],.0027,'63353a')
   line(h,[(j*.043,-.186,-.058),(j*.085,-.17,-.098),(j*.108,-.148,-.16)],.002,'7b3632')
  for m in range(2):line(h,[(-.086,-.164,.113+m*.021),(0,-.178,.124+m*.015),(.095,-.161,.108+m*.02)],.0016,'8e4631')
 else:
  for j in (-1,1):
   for m in range(3):shape(h,(j*(.102+.013*m),-.157,-.061+.006*(m%2)),(.003,.003,.003),'a3492a')
 # Anchored neck. The eyes lead the turn at the end.
 for f in range(1,241):
  study=ease((f-34)/12)-ease((f-51)/11)
  release=ease((f-160)/17)
  notice=ease((f-212)/19)
  if dad:
   neck.rotation_euler=(.30+.065*release-.048*study,.015,.33+.126*study-.143*release)
  else:
   neck.rotation_euler=(.34-.295*notice,.016-.055*notice,-.36-.395*notice)
  key(neck,f,'rotation_euler')
actor(True);actor(False)
# Timber bench and carved relief
for i in range(5):
 yy=-.735+.19*i
 box(None,(0,yy,-.056),(2.4,.094,.055),['895034','a35a37','8c4a31','9b5836','814533'][i])
 for m in range(16):
  x=random.uniform(-1.5,.92);y=yy+random.uniform(-.08,.08)
  line(None,[(x,y,0),(x+.235,y+.005,0),(x+.5,y-.004,0),(x+.68,y,0)],random.uniform(.0008,.003),'673525' if m%3 else 'c57a45')
box(None,(0,-.242,.05),(.415,.21,.05),'d38b4b')
for m in range(35):
 x=random.uniform(-.41,.19);y=random.uniform(-.435,-.05)
 line(None,[(x,y,.101),(x+.08,y+.009,.101),(x+.166,y-.004,.101),(x+.21,y,.101)],.0013,'ad6337')
for j in [-1,1]:
 for v in range(3):
  line(None,[(.184*cos(i*pi/16),-.254+j*(.085+.008*v)*sin(i*pi/16),.104) for i in range(17)],.005 if not v else .002,['69301c','f9c478','904326'][v])
for r,z,c in [(.076,.105,'61331e'),(.067,.109,'eda250'),(.048,.113,'9f4f24'),(.031,.116,'4a261c')]:shape(None,(0,-.254,z),(r,r,.004),c)
for m in range(23):
 a=m*2*pi/23;line(None,[(.039*cos(a),-.254+.039*sin(a),.118),(.065*cos(a),-.254+.065*sin(a),.114)],.0016,'864720')
for m in range(33):
 x=random.choice([-1,1])*random.uniform(.438,.77);y=random.uniform(-.56,-.19)
 line(None,[(x,y,.007),(x+.023,y,.023),(x+.041,y,.014),(x+.038,y,.006)],.005,'efaf65')
tool=obj('Gouge',(0,0,0))
box(tool,(0,0,.055),(.016,.006,.055),'cad6df')
hull(tool,'Ash handle',[(z,r,r,0,1) for z,r in [(.087,.016),(.098,.027),(.11,.031),(.365,.031),(.379,.034),(.391,.029),(.395,.016)]],'77402b')
for z in [.102,.375]:
 hull(tool,'Brass ferrule',[(z-.006,.032,.032,0,1),(z+.006,.032,.032,0,1)],'f7b644')
for f in range(1,241):
 tool.location=stroke_tip(f);tool.rotation_euler=axis.to_track_quat('Z','Y').to_euler();key(tool,f,'location','rotation_euler')
for m in range(8):
 start=11+m*32;chip=shape(None,(0,0,0),(.018,.008,.004),'ffcf84')
 for dt in [-1,0,4,11,14]:
  chip.location=tip(start)+Vector((-.009*dt,-.011*dt,max(0,.034*dt-.0031*dt*dt)))
  chip.rotation_euler.y=dt*.64;chip.scale=(.019,.007,.004) if 0<=dt<=11 else (0,0,0);key(chip,start+dt,'location','rotation_euler','scale')
for n in range(7):
 box(None,(-1.65+.55*n,.374,-.533),(.271,1.25,.031),'61372c' if n%2 else '714035')
for j in [-1,1]:
 box(None,(j*1.01,.69,.56),(.066,.078,1.55),'603526')
 rod(None,(j*1,.68,.82),(j*.54,.68,1.36),.052,'78402b')
box(None,(0,.73,1.39),(2,.1,.073),'5b3022')
box(None,(0,.74,-.088),(2,.08,.069),'6f422d')
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.lens=46
shots=[
(1,24,(.24,-.95,1.18),(-.04,-.24,.13),(.08,-.88,1.01),(-.02,-.22,.127)),
(25,62,(-.34,-2.55,1.21),(-.02,.11,.5),(.18,-2.19,1.07),(-.02,.1,.49)),
(63,95,(.62,-1.28,1.34),(.01,-.09,.26),(.24,-.87,1.29),(.0,-.2,.168)),
(96,132,(-.48,-3.46,.73),(-.02,.09,.62),(-.08,-3.15,.77),(-.02,.12,.58)),
(133,169,(-.08,-3.15,.77),(-.02,.12,.58),(.52,-2.31,1.09),(-.03,.08,.5)),
(170,197,(-.71,-1.48,.94),(-.302,.206,.69),(-.47,-.91,.85),(-.313,.191,.71)),
(198,221,(.01,-1.34,.61),(-.211,-.09,.207),(-.16,-.876,.49),(-.21,-.109,.198)),
(222,240,(.03,-1.06,.83),(.31,.21,.626),(.02,-.794,.78),(.311,.21,.631))]
for a,bf,p,h,r,g in shots:
 s.timeline_markers.new('Shot '+str(a),frame=a)
 for f in range(a,bf+1):
  t=(f-a)/(bf-a);cam.location=Vector(p).lerp(Vector(r),t);cam.rotation_euler=(Vector(h).lerp(Vector(g),t)-cam.location).to_track_quat('-Z','Y').to_euler();key(cam,f,'location','rotation_euler')
s.frame_set(1);s.render.filepath='//finalframes/';s.render.image_settings.compression=4
b.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('Lesson-v2.blend')))



