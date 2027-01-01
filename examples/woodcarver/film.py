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
 a,b=((.285,.286) if j==1 else (.298,.289)) if dad else ((.261,.259) if j==-1 else (.266,.258))
 ray=q-root;dist=ray.length
 assert abs(a-b)<dist<a+b,(dad,j,dist,f)
 direction=ray.normalized()
 pole=Vector((((-.54) if dad and j==1 else (-.55 if not dad and j==-1 else .51))*j,-.43,-1))
 bend=(pole-direction*direction.dot(pole)).normalized()
 reach=(dist*dist+a*a-b*b)/(2*dist)
 return root+direction*reach+bend*math.sqrt(max(0,a*a-reach*reach))
def mixmarks(t,marks):
 for (a,p),(b0,q) in zip(marks,marks[1:]):
  if t<=b0:return Vector(p).lerp(Vector(q),ease((t-a)/(b0-a)))
 return Vector(marks[-1][1])
def action(dad,t):
 if dad:
  idle=(-.196,.008,.18);show=(-.159,-.087,.153);grip=(-.282,.004,.128)
  p=mixmarks(t,[(10,idle),(12,idle),(13.75,show),(15.7,show),(16.7,idle),(18.2,idle),(19.7,show),(20.3,idle),(31,idle),(32.7,grip),(33.4,(-.27,-.013,.094)),(34.15,(-.276,.005,.154)),(35.5,(-.273,.027,.099)),(36.4,idle),(37.4,(-.185,.039,.066)),(38.4,(-.171,.03,.046)),(40.04,(.016,.018,.043)),(40.75,(-.116,.059,.123)),(42,idle),(53,idle),(55.1,(-.081,-.035,.19)),(57.3,(-.072,-.035,.179)),(61,(-.071,-.035,.179))])
  strength=(ease((t-31)/.5)*(1-ease((t-36)/.7))+ease((t-53)/1.4)*(1-ease((t-55.7)/.8)))
  p+=Vector((sin(t*21)*.012,sin(t*17)*.006,sin(t*19)*.008))*strength
  return p,(.1+.21*strength,0,.05 if t<37 else .27)
 idle=(.21,-.094,.13)
 p=mixmarks(t,[(10,idle),(18,idle),(19.8,(.12,-.081,.135)),(20.77,idle),(32,idle),(35,(.165,-.04,.161)),(38,idle),(40.3,(.17,.04,.13)),(41.3,(.071,.044,.064)),(42,idle),(53,idle),(54.85,(.103,.018,.284)),(55.98,(-.008,-.024,.237)),(57.3,(-.007,-.028,.23)),(61,(-.007,-.028,.23))])
 return p,(.06,-.02,-.32-.46*ease((t-54)/2))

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

  active=(dad and j==1) or (not dad and j==-1)
  for f in range(241,1444,3):
   t=f/24
   root=top.copy()
   if active:
    point,angles=action(dad,t)
    q=point-body.location
    hand.rotation_euler=angles
   else:
    q=Vector((-.688,-.013,.036) if dad else (.327,-.098,.132))-body.location
    hand.rotation_euler=(.03,0,-.19*j)
   elbow=hinge(root,q,j,dad,f)
   hand.location=q;key(hand,f,'location','rotation_euler')
   path=[(*pt,r*(1 if dad else .84),r*.88*(1 if dad else .84)) for pt,r in [(root,.078),(root.lerp(elbow,.48),.072),(root.lerp(elbow,.85),.06),(elbow,.059),(elbow.lerp(q,.19),.055),(elbow.lerp(q,.45),.052),(elbow.lerp(q,.88),.038),(q,.031),(q,.03)]]
   vs,fs=arm_geometry(path,hand,j)

   if f==241:
    arm=arm_object(body,vs,fs)
   if f==241:
    arm.shape_key_add(name='Rest')
    arm.data.shape_keys.use_relative=False
    arm.data.shape_keys.key_blocks[0].interpolation='KEY_LINEAR'
   else:
    sk=arm.shape_key_add(name='Pose %04d'%f)
    sk.interpolation='KEY_LINEAR'
    sk.data.foreach_set('co',[v for p in vs for v in p])
   keys=arm.data.shape_keys
   if f in (241,1441):
    keys.eval_time=(f-241)/3*10;keys.keyframe_insert(data_path='eval_time',frame=f)
    for fc in keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
     for pt in fc.keyframe_points:pt.interpolation='LINEAR'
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
 for f in range(241,1442,3):
  t=f/24
  if dad:
   gaze=mixmarks(t,[(10,(.35,0,.2)),(12,(.49,-.06,.31)),(15.9,(.4,0,.28)),(17,(.22,.04,.66)),(18,(.33,0,.59)),(18.4,(.23,0,.65)),(23,(.26,0,.48)),(26.9,(.2,0,.55)),(28.35,(.05,0,-.82)),(31,(.08,0,-.91)),(32,(.4,0,.14)),(36,(.47,0,.05)),(37.3,(.15,0,.61)),(39,(.41,0,.33)),(41,(.18,0,.67)),(50,(.16,0,.51)),(54,(.4,0,.25)),(56.4,(.36,0,.23)),(57.4,(.18,0,.76)),(59.3,(.26,0,.73)),(60,(.18,0,.72))])
  else:
   gaze=mixmarks(t,[(10,(.06,0,-.69)),(11,(.32,0,-.31)),(16,(.3,0,-.33)),(17.6,(.12,0,-.68)),(20,(.35,0,-.28)),(24,(.25,0,-.27)),(25.9,(-.11,-.04,-.8)),(28,(-.11,0,-.78)),(30,(.01,0,-.97)),(32,(.26,0,-.44)),(37,(.24,0,-.39)),(38,(-.07,0,-.76)),(40,(.33,0,-.38)),(45,(.06,0,-.46)),(48,(-.02,-.053,-.48)),(50.5,(.14,0,-.42)),(54,(.29,0,-.46)),(56,(.31,0,-.47)),(57.4,(-.13,-.04,-.84)),(61,(-.11,0,-.79))])
  neck.rotation_euler=(gaze.x+.014*sin(t*2.7+k),gaze.y,gaze.z);key(neck,f,'rotation_euler')
  for eyes in h.children:
   if eyes.name.startswith('Blink'):
    for pupil in eyes.children:
     pupil.location.x=.009*sin(gaze.z*2);pupil.location.z=-.007 if gaze.x>.2 else .004;key(pupil,f,'location')
 for eyes in h.children:
  if eyes.name.startswith('Blink'):
   for frame in ([294,410,666,791,890,1297,1412] if dad else [269,439,620,932,1140,1191,1341]):
    for step,val in [(-2,1),(0,.065),(3,1)]:eyes.scale.z=val;key(eyes,frame+step,'scale')
 for frame in ([404,416,455,471] if dad else [594,610,632,1388,1395,1405,1411,1422]):
  for step,val in [(-3,.66),(0,1.67),(3,.67)]:mouth.scale.z=val;key(mouth,frame+step,'scale')
 if not dad:
  tear=shape(h,(-.095,-.175,-.043),(.009,.007,.016),'c9edfc')
  for f,v,y0,z0 in [(1140,0,-.18,-.033),(1177,1,-.179,-.038),(1197,1,-.163,-.11),(1215,0,-.158,-.156)]:
   tear.scale=(.009*v,.007*v,.016*v);tear.location=(-.095,y0,z0);key(tear,f,'scale','location')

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
tool.rotation_euler=(pi/2,0,.12)
tool.location=(-.27,.028,.038)
for n in range(7):
 box(None,(-1.65+.55*n,.374,-.533),(.271,1.25,.031),'61372c' if n%2 else '714035')
for j in [-1,1]:
 box(None,(j*1.01,.69,.56),(.066,.078,1.55),'603526')
 rod(None,(j*1,.68,.82),(j*.54,.68,1.36),.052,'78402b')
box(None,(0,.73,1.39),(2,.1,.073),'5b3022')
box(None,(0,.74,-.088),(2,.08,.069),'6f422d')
# Key, practice marks and the eye archive
line(None,[(-.169,-.255,.108),(-.195,-.233,.108),(-.227,-.231,.108)],.0048,'72371d')
line(None,[(-.185,-.26,.108),(-.214,-.272,.108),(-.226,-.292,.108)],.003,'8b4727')
def loop(a,p,r,w,col):
 line(a,[(p[0]+r*cos(k*pi/16),p[1],p[2]+r*sin(k*pi/16)) for k in range(34)],w,col)
gold='f7b948'
brass=obj('The key',(-.154,-.105,.014))
loop(brass,(0,0,0),.034,.009,gold);box(brass,(.078,0,0),(.051,.009,.008),gold)
for x in [.102,.124]:box(brass,(x,0,-.014),(.006,.009,.014),gold)
brass.rotation_euler=(pi/2,0,-.21)
for f,x,z in [(1,-.16,-.12),(887,-.16,-.12),(888,-.17,.013),(921,-.17,.013),(962,.032,.013),(990,.032,.013)]:
 brass.location=(x,-.109,z);key(brass,f,'location')
archive=obj('The practice wall',(-6,0,0))
box(archive,(0,.082,.7),(2.8,.035,2.8),'503229')
for j in range(17):
 for i in range(9):
  a=obj('Study',((i-4)*.361,0,.75+(j-8)*.198),archive)
  a.rotation_euler.y=random.uniform(-.032,.032)
  box(a,(0,0,0),(.172,.022,.092),random.choice(['bf7546','da9154','ad6433','e7a963','cb8242']))
  for side in [-1,1]:line(a,[(-.113,-.026,0),(-.016,-.026,side*.049),(.113,-.026,0)],.004,'602d20')
  shape(a,(0,-.026,0),(.036,.005,.036),'734020')
  shape(a,(0,-.031,0),(.017,.005,.017),'43261e')
  line(a,[(.102,-.03,.008),(.123,-.03,.031),(.14,-.03,.028)],.003,'854028')
# Cabinet
cup=obj('Walnut cupboard',(6,0,0))
box(cup,(0,.45,.72),(.73,.052,1.12),'392030')
for j in [-1,1]:
 box(cup,(j*.66,.032,.72),(.065,.48,1.12),'64322a')
 box(cup,(0,0,.72+j*1.08),(.775,.515,.066),'8a4930')
box(cup,(0,0,.191),(.65,.44,.046),'99532e')
for j in [-1,1]:
 door=obj('Hinge',(j*.65,-.444,.73),cup)
 box(door,(-j*.323,0,0),(.321,.036,1.029),'824129')
 for x in [.064,.594]:box(door,(-j*x,-.047,0),(.027,.017,.994),'af6442')
 for z in [-.969,0,.969]:box(door,(-j*.32,-.052,z),(.264,.016,.024),'b16843')
 for m in range(18):
  x=-j*random.uniform(.092,.564)
  line(door,[(x+.009*sin(k*1.73+m),-.038,-.96+k*.19) for k in range(11)],.0028,'5a2d26')
 box(door,(-j*.55,-.065,.021),(.045,.015,.116),'472328')
 shape(door,(-j*.55,-.119,.08),(.04,.048,.04),gold)
 if j==1:
  box(door,(-j*.551,-.084,-.033),(.034,.009,.053),gold)
  shape(door,(-j*.55,-.096,-.018),(.014,.006,.014),ink)
  box(door,(-j*.55,-.096,-.043),(.007,.006,.017),ink)
 for f,v in [(1,0),(985,0),(1022+j*4,j*1.84)]:
  door.rotation_euler.z=v;key(door,f,'rotation_euler')
# Portrait carved from layered cherry wood
bust=obj('Mother | cherry wood',(0,-.012,.956),cup)
for zz,ww,hh,col in [(-.665,.392,.057,'673223'),(-.605,.35,.034,'d68a46')]:box(bust,(0,0,zz),(ww,.234,hh),col)
hull(bust,'Shoulder mantle',[(z,w,l,0,.86) for z,w,l in [(-.58,.346,.198),(-.48,.427,.213),(-.41,.389,.189),(-.346,.222,.149),(-.295,.137,.126),(-.16,.124,.107)]],'b66832')
shape(bust,(0,.052,.065),(.338,.264,.421),'754025')
shape(bust,(.207,.094,.322),(.184,.188,.18),'7d4526')
hull(bust,'Carved portrait',[(z,w,d,off,.86) for z,w,d,off in [(-.338,.068,.091,-.144),(-.302,.137,.137,-.098),(-.215,.208,.197,-.047),(-.067,.269,.247,-.01),(.136,.278,.248,0),(.269,.194,.163,-.028),(.334,.111,.098,-.03),(.354,.055,.06,-.01)]],'df9856')
for j in (-1,1):
 shape(bust,(j*.266,-.015,-.061),(.055,.052,.089),'cd8042')
 loop(bust,(j*.292,-.079,-.164),.045,.009,'fbc775')
 for m in range(11):
  d=m*.008
  line(bust,[(j*.013,-.124,.365),(j*(.112+d),-.216,.255),(j*(.245+d),-.132,.085),(j*(.238+d),-.062,-.183)],.025,'834226' if m%3 else 'a65a2d')
 line(bust,[(j*.039,-.259,.08),(j*.119,-.248,.114),(j*.22,-.183,.081)],.014,'7e391f')
 eye=obj('Carved eye',(j*.117,-.244,.012),bust);eye.rotation_euler.z=j*.36
 shape(eye,(0,-.002,0),(.076,.013,.039),'ffca82')
 shape(eye,(0,-.014,0),(.034,.009,.035),'9f5024')
 shape(eye,(0,-.022,0),(.018,.004,.021),'582a19')
 shape(eye,(-.007,-.027,.01),(.005,.003,.006),'ffdb8d')
 for side in [-1,1]:line(eye,[(-.085,-.01,0),(0,-.019,side*.039),(.086,-.01,.004)],.005 if side<0 else .009,'713419')
 for m in range(2):line(eye,[(j*.077,-.01,0),(j*.096,-.002,.014-.023*m),(j*.114,.006,.015-.031*m)],.004,'883817')
 for m in range(6):
  line(bust,[(j*(.156+m*.009),-.221+m*.006,-.061),(j*(.137+m*.01),-.226+m*.006,-.104)],.0016,'bd6632')
 for m in range(9):line(bust,[(j*(.056+m*.014),-.19,-.569),(j*(.15+m*.016),-.185,-.46),(j*(.166+m*.009),-.127,-.34)],.003,'844321')
line(bust,[(-.022,-.258,.082),(-.028,-.286,-.042),(-.042,-.297,-.088),(.011,-.293,-.103)],.008,'a45a31')
shape(bust,(0,-.262,-.069),(.048,.032,.042),'eda85e')
line(bust,[(-.116,-.247,-.147),(-.049,-.263,-.176),(0,-.263,-.18),(.076,-.255,-.163),(.119,-.241,-.135)],.012,'77321f')
line(bust,[(-.065,-.251,-.191),(0,-.26,-.202),(.067,-.249,-.18)],.008,'faba76')
for m in range(14):
 z=-.282+m*.041
 line(bust,[(-.059,-.246,z),(.003,-.248,z+.008),(.06,-.246,z+.003)],.0014,'c78249')
# Pleated cloth slides down the bust
cloth=obj('Dust sheet',(0,0,0),cup)
vs=[];fs=[]
for r in range(27):
 for j in range(49):
  u=j/48*2*pi;w=.54*.5*(1+math.tanh((r-2)*.8))
  vs.append(((w+.021*cos(12*u))*cos(u),(.73*w+.016*cos(12*u))*sin(u),1.56-r*.052+.036*sin(5*u)))
  k=len(vs)-1
  if r and j:fs.append((k-50,k-49,k,k-1))
me=b.data.meshes.new('Muslin');me.from_pydata(vs,[],fs);o=b.data.objects.new('Cloth',me);s.collection.objects.link(o);o.parent=cloth
for color in ['e5c9aa','bda88f','fff0d1']:
 mat=b.data.materials.new(color);mat.diffuse_color=rgb(color);me.materials.append(mat)
for p in me.polygons:p.material_index=[0,1,0,2][p.index%4]
o.color=rgb('d9c6b7')
for m in range(13):
 x=(m-6)*.076;y=-.398*math.sqrt(max(.01,1-(x/.54)**2))
 line(cloth,[(x,y-.012,.22),(x+.017,y-.018,.87),(x*.94,y-.014,1.33),(x*.65,y*.67,1.456)],.003,'9c827b')
for f,v in [(1,0),(1041,0),(1089,1)]:
 cloth.location=(.59*v,-.41*v,-1.68*v);cloth.rotation_euler.y=.52*v;key(cloth,f,'location','rotation_euler')
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.lens=46
# end time, start camera, end camera, start and end aim
shots=[
(11.7,(-.32,-2.72,1.12),(.05,-2.23,1.13),(-.04,.13,.51),(-.058,.13,.49)),
(13.3,(-.03,-1.26,1.05),(-.23,-.95,.93),(-.34,.25,.772),(-.343,.192,.759)),
(16.6,(-.07,-.63,1.31),(-.147,-.393,.763),(-.033,-.23,.102),(-.148,-.228,.115)),
(18.6,(-.85,-1.04,.94),(-.43,-1.12,.813),(-.353,.158,.772),(-.34,.181,.762)),
(20.6,(.09,-1.1,.71),(.31,-.944,.744),(.302,.163,.636),(.314,.178,.63)),
(24.2,(-6.16,-.859,.86),(-5.54,-5.73,1.55),(-6,0,.75),(-6,0,.76)),
(26.85,(.56,-1.35,.74),(.201,-.891,.725),(.33,.184,.641),(.29,.19,.641)),
(28.74,(-.241,-1.12,.859),(-.59,-1.04,.89),(-.344,.19,.76),(-.4,.193,.755)),
(30.6,(5.35,-3.82,1.12),(6.158,-1.56,.8),(6,0,.768),(6.088,-.53,.75)),
(32.67,(-.74,-3.75,.96),(-.19,-2.78,.765),(-.045,0,.555),(-.04,.12,.49)),
(36.42,(-.702,-.791,.655),(-.217,-.586,.528),(-.267,-.086,.128),(-.257,-.067,.098)),
(38.13,(-.68,-1.15,.938),(-.467,-1.04,.923),(-.34,.193,.73),(-.333,.189,.767)),
(41.04,(-.076,-.598,.982),(.064,-.516,.675),(-.132,-.1,.065),(.073,-.113,.052)),
(43.9,(6.09,-2.3,.776),(6,-2.98,1.24),(6.04,-.299,.721),(6,0,.834)),
(46.58,(6.21,-2.32,1.01),(6,-2.274,1.02),(6,0,.88),(6,-.141,.866)),
(48.5,(6,-2.68,.898),(5.65,-2.071,1.096),(6,-.04,.848),(6,-.132,.952)),
(50.82,(.18,-.983,.722),(.346,-.793,.71),(.305,.182,.634),(.29,.167,.63)),
(54.36,(6.325,-.89,1.026),(6.041,-1.411,.903),(6.16,-.22,.955),(6,-.193,.911)),
(57.25,(-.372,-1.075,.691),(-.036,-.97,.63),(-.008,-.124,.202),(-.046,-.103,.204)),
(59.22,(.024,-2.42,.894),(-.063,-2.178,.97),(-.012,.15,.532),(-.028,.139,.509)),
(60,(6.02,-2.187,.923),(6,-2.133,.928),(6,-.13,.901),(6,-.13,.905))]
a=241
for end,p,r,h,g in shots:
 bf=round(end*24);s.timeline_markers.new('Shot '+str(a),frame=a)
 for f in range(a,bf+1):
  t=(f-a)/(bf-a);t=.56*t+.44*ease(t)
  cam.location=Vector(p).lerp(Vector(r),t);cam.rotation_euler=(Vector(h).lerp(Vector(g),t)-cam.location).to_track_quat('-Z','Y').to_euler();key(cam,f,'location','rotation_euler')
 a=bf+1
s.frame_start=241;s.frame_end=1440;s.frame_set(241);s.render.filepath='//filmframes/';s.render.image_settings.compression=4
b.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('The-Lesson.blend')))

