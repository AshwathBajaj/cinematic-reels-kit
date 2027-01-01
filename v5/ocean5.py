import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from swell import buoyancy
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
board=obj('Paddleboard',(0,0,0));boat=obj('Kayak',(0,0,0))
for a,w,l,c in [(board,1.94,.46,'de6239'),(boat,1.43,.39,'3886c6')]:
 hull(a,'Hull',[(z,w*q,l*q,0,.61 if a==board else 1.22) for z,q in [(-.065,.87),(.018,1),(.123,1),(.16,.965)]],c)
 shape(a,(0,0,.161),(w*.92,.064,.003),'f2c8d5' if a==board else '295689')
 for j in [-1,1]:
  line(a,[(-w*.83,j*l*.71,.145),(-w*.6,j*l*.91,.158),(0,j*l*.98,.151),(w*.68,j*l*.88,.156)],.006,'ffe8cd')
shape(board,(1.42,0,.165),(.33,.303,.012),'211e2e','Traction',True)
for x in [-.12,.12]:shape(board,(x,0,.171),(.028,.045,.012),ink)
line(board,[(-.12,0,.18),(0,0,.193),(.12,0,.18)],.017)
random.seed(30)
for i in range(22):
 x=random.uniform(-1.62,1.62);z=random.uniform(.02,.121);y=-.46*(1-(abs(x)/1.94)**3.28)**.305-.002
 line(board,[(x,y,z),(x+.015,y,z+.002),(x+.027,y,z-.002)],.0025,'ffcaac' if i%3 else '9e4036')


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
   ring=ring[ix:]+ring[:ix]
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
   nxt=add([(x+sx*r,-.076-t*length,z+sz*r) for sx,sz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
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
 for time,value in [(f-6,0),(f,1),(f+6,0)]:
  k.value=value;k.keyframe_insert(data_path='value',frame=time)
  for fc in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[-1:]:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'

def human(a,x,scale,k):
 swim=k<2
 body=obj(['Mother','Younger brother','Sister','Paddler'][k],(x,.635 if swim else 0,.163),a);body.scale=(scale,)*3
 if k==2:body.rotation_euler.z=-.85
 if k==3:body.rotation_euler.z=-1.57
 z=.057 if swim else .502
 shape(body,(0,.02,z-.078),(.231,.158,.196 if swim else .343),skin if swim else '242846')
 for j in [-1,1]:
  shape(body,(j*.182,0,z),(.176,.183,.145 if swim else .289),yellow,'Flotation collar').rotation_euler.y=j*.33
  shape(body,(j*.249,-.117,z+.095),(.034,.027,.039),'7782a6','Reflector',True).rotation_euler.y=j*.57
  for m in range(3):
   line(body,[(j*(.14+.019*m),-.174,z+.045),(j*(.13+.019*m),-.195,z+.008)],.002,'77722a')

  for m in range(2):
   d=.028*m
   line(body,[(j*(.117+d),-.191,z+.047),(j*(.113+d),-.197,z+.023),(j*(.127+d),-.194,z+.007)],.0016,'a3a033')
  if not swim:
   h0=.414 if k==2 else .219
   limb(body,'Thigh knee calf ankle',[(j*.116,0,.114,.091,.084),(j*.126,-.14,h0*.61,.102,.094),(j*.14,-.263,h0,.078,.08),(j*.145,-.323,h0+.012,.071,.068),(j*.147,-.351,h0-.041,.061,.061),(j*.146,-.391,h0*.56,.066,.057),(j*.143,-.471,.107,.038,.041),(j*.14,-.495,.054,.037,.04)],axis=(1,0,0))
   limb(body,'Heel arch forefoot',[(j*.14,-.446,.044,.026,.031),(j*.14,-.496,.05,.044,.053),(j*.138,-.547,.043,.043,.036),(j*.134,-.601,.029,.061,.027),(j*.134,-.634,.024,.058,.021)])
   for d in range(5):
    xx=j*(.087+.024*d);yy=-.663+.008*d
    limb(body,'Toe',[(xx,-.607,.024,.014,.014),(xx,yy,.021,.015-d*.001,.014),(xx,yy-.013,.021,.007,.009)])
   line(body,[(j*.104,-.359,h0+.018),(j*.142,-.378,h0+.021),(j*.171,-.362,h0+.015)],.002,'a04b54')
   shape(body,(j*.115,-.065,.131),(.112,.154,.12),'2c3154','Shorts')
  hand=obj('Wrist and fingers',(0,0,0),body)
  for d in range(4):
   L=[.079,.09,.083,.065][d if j>0 else 3-d]
   def mark(v,offset,dz):
    return ((d-1.5)*(.031+.006*v)+offset,-.076-v*L,dz)
   line(hand,[mark(.82,-.007,.005),mark(.73,0,.008),mark(.82,.007,.005)],.001,'9e4951')
   line(hand,[mark(.4,-.008,.012),mark(.37,-.002,.014),mark(.4,.006,.012)],.00094,'aa5860')
  line(hand,[(-j*.03,-.02,.022),(-j*.038,-.037,.022),(-j*.05,-.051,.019)],.0013,'a7505c')
  for f in range(1,246,6):
   t=f/24;breath=.014*sin(3*t+k);g=max(0,min(1,(f-177-j*4)/21)) if k==0 else 0
   g=g*g*(3-2*g)
   if swim:
    q=Vector((j*(.342-.119*g),-.188-.339*g,.023+.024*sin(pi*g)))
    e=Vector((j*(.463-.018*g),-.11-.227*g,.013+.017*sin(3*t+j)+.058*g+.043*sin(pi*g)))
    root=Vector((j*.236,-.008,z+.025+breath))
    hand.rotation_euler=(0,0,-j*(.035+.196*g))
   else:
    q=Vector((j*.105,-.403,.438 if k==2 else .363))
    if k==3:q.x=j*.276
    e=Vector((j*.322,-.246,z-.031+breath))
    root=Vector((j*.239,0,z+.091+breath))
    hand.rotation_euler=(.8 if k==2 else 1.4,0,-j*.55)
   hand.scale=(1,1,1)
   hand.location=q;key(hand,f,'location','rotation_euler')
   path=[(*pt,r,r*.91) for pt,r in [(root,.068),(root.lerp(e,.4),.074),(root.lerp(e,.8),.052),(e,.056),(e.lerp(q,.16),.055),(e.lerp(q,.41),.052),(e.lerp(q,.82),.034),(q,.034),(q.lerp(e,-.045),.031)]]
   vs,fs=arm_geometry(path,hand,j)
   if f==1:arm=arm_object(body,vs,fs)
   pose(arm,f,vs)
 if k==3:
  rod(body,(-1,-.38,.36),(1,-.38,.36),.021,ink)
  for j in [-1,1]:shape(body,(j*.92,-.38,.36),(.266,.042,.088),ink)
 shape(body,(0,0,z+.095),(.089,.09,.168),skin)
 shape(body,(0,-.019,z+.17),(.092,.092,.051),'993f59')
 h=obj('Face rig',(0,-.088,z+.302),body)
 h.scale=(.907,.93,1.013) if not k else ((.735,.77,.806) if k!=3 else (.66,.71,.76))
 hull(h,'Jaw and temples',[(zz,w,l,y,.86) for zz,w,l,y in [(-.25,.06,.06,-.086),(-.219,.113,.112,-.052),(-.179,.16,.13,-.035),(-.063,.188,.176,0),(.076,.186,.18,0),(.157,.179,.165,0),(.23,.124,.118,0),(.255,.046,.05,0)]],skin)
 shape(h,(0,-.098,.237),(.055,.064,.036),hair)
 shape(h,(0,.079,.035),(.216,.225,.254),hair)
 for j in [-1,1]:
  shape(h,(j*.194,-.071,-.041),(.043,.041,.066),skin)
  line(h,[(j*.175,-.116,-.059),(j*.21,-.116,-.014),(j*.217,-.115,-.055)],.003)
  if k in [0,2]:
   shape(h,(j*.212,.026,-.111),(.075,.134,.096),hair)
   shape(h,(j*.132,-.071,.158),(.071,.123,.134),hair).rotation_euler.y=-j*.68;
   for u in range(10):
    v=u*.006
    line(h,[(j*.003,-.123,.257),(j*(.086+v),-.152+v,.193),(j*(.18+v),-.115+v,.056),(j*(.222+v),-.045+v,-.098),(j*(.164+v),-.048,-.178)],.026,hair)
  else:
   for u in range(7):
    shape(h,(j*(.02+u*.033),-.087,.211-u*.012),(.055,.093,.073+random.random()*.061),hair).rotation_euler.y=j*.7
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
   pupil.location.x=dx*(-1 if k==1 else 1);key(pupil,f,'location')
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
 for f,ang,nod in [(1,.04,.05),(10,-.05,.02),(20,-.32,.03),(55,-.54,.07),(89,.04,.1),(111,.35,.02),(126,.16,-.03),(162,-.53,.05),(185,.05,.085),(197,.03,-.08),(205,0,-.028),(211,-.06,.025),(218,-.47,.064),(224,-.53,.048),(240,-.46,.05)]:
  h.rotation_euler=(nod+.05*sin(f*.17+k),.037*sin(f*.2),ang if not k else .3*sin(f*.053+k));key(h,f,'rotation_euler')
 for f in range(1,246,4):
  t=f/24;pull=max(0,min(1,(f-180)/20)) if k==0 else 0
  h.location=(.013*sin(2*t+k)-.044*pull if k==0 else .014*sin(t*1.7+k),-.086-.118*pull+.011*sin(2*t+k),z+(.287 if swim else .308)+.016*sin(t*3+k)+.029*pull)
  key(h,f,'location')
 for o in body.children:
  if o.name.startswith(('Flotation','Reflector')):
   base=o.location.copy()
   for f in range(1,246,6):
    o.location.z=base.z+.009*sin(f/8+k);key(o,f,'location')
 if not swim:
  for o in body.children:
   if o.name.startswith(('Thigh','Heel','Toe')):o.scale.y=1.14
 # Move the upper body independently of planted palms and feet.
 for o in body.children:
  if o.name.startswith(('Arm with','Wrist','Face','Thigh','Heel','Toe','Shorts','Flotation','Reflector')):continue
  if o.location.z<.04:continue
  base=o.location.copy()
  for f in range(1,246,6):
   g=min(1,max(0,(f-182)/22)) if k==0 else 0
   o.location=base+Vector((-.018*g,-.044*g,.012*sin(f/8+k)+.019*g))
   key(o,f,'location')
human(board,0,1,0);human(board,-.918,.78,1);human(board,.95,.815,2);human(boat,0,.91,3)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.lens=46
import numpy as np
stops=np.array([
[1,6,1.48,5,.476,0,0],[10,6,1.58,5,.476,0,0],[17,11,2.54,7,.47,0,0],[24,21,3.96,6,.36,0,0],[30,40,6.2,11,.28,.105,0],[38,74,9.7,14,.2,.23,.08],[45,108,13,13,.2,.206,.167],[55,147,15,8,.22,.14,.18],[68,179,16,6,.18,0,.18],[80,209,15,6,.18,-.086,.18],[89,237,12,9,.16,-.159,.157],[96,267,8.1,14,.25,-.055,.087],[104,305,6.1,8,.25,-.024,.055],[112,342,5.4,3,.24,0,.042],[119,360,5.45,2,.23,0,.043],[126,368,6.4,4,.23,0,.042],[135,370,10.7,11,.19,0,.044],[144,369,16,15,.14,0,.027],[158,367,23,17,.15,0,.02],[173,366,26,17,.15,0,.018],[179,366,23,17,.15,0,.02],[185,365,14,20,.15,0,.013],[192,363,7,23,.21,0,.01],[201,361,3.79,25,.28,0,.013],[210,360,3.31,23,.31,0,.014],[216,359,3.15,16,.38,0,.026],[226,357,2.55,7,.42,0,.042],[240,357,2.55,6,.42,0,.044]])
def smooth(t,col):
 idx=max(0,min(len(col)-2,int(np.searchsorted(stops[:,0],t))-1))
 times=stops[:,0];m=np.gradient(col,times)
 for j in range(1,len(col)-1):
  if (col[j]-col[j-1])*(col[j+1]-col[j])<=0:m[j]=0
 dt=times[idx+1]-times[idx];v=(t-times[idx])/dt
 return float(col[idx]+(col[idx+1]-col[idx])*v*v*(3-2*v)+dt*v*(1-v)*((1-v)*m[idx]-v*m[idx+1]))
params=[]
for f in range(1,241):
 t=f/24
 ang,dist,pitch,h,sx,sy=[smooth(f,col) for col in stops.T[1:]]
 u=math.radians(ang);p=math.radians(pitch)
 for vessel,x,y,yaw,radius in [(board,.15*t,0,.032*sin(t*1.4),1.36),(boat,.15*t-1.78,-3.44-.26*sin(t),-1.03+.08*sin(t*2),.96)]:
  heave,roll,pitch0=buoyancy(x,y,t,yaw,radius)
  vessel.location=(x,y,heave)
  vessel.rotation_euler=(roll*.76,pitch0,yaw)
 for o in (board,boat):key(o,f,'location','rotation_euler')
 cam.location=Vector((.15*t,0,h))+Vector((sin(u)*cos(p),-cos(u)*cos(p),sin(p)))*dist
 cam.rotation_euler=(pi/2-p,0,u);cam.data.shift_x=-sx;cam.data.shift_y=sy
 key(cam,f,'location','rotation_euler');key(cam.data,f,'shift_x','shift_y')
 params.append([*cam.location,u,p,sx,sy])
for parent in (board,boat):
 parent.asset_mark()
for name in ['Mother','Younger brother','Sister','Paddler']:
 o=b.data.objects[name]
 group=b.data.collections.new('Cast - '+name)
 for part in [o,*o.children_recursive]:group.objects.link(part)
 group.asset_mark()
 group.use_fake_user=True
root=__import__('pathlib').Path(__file__).parent
(root/'camera5.json').write_text(json.dumps(params))
s.render.image_settings.compression=4;s.render.filepath='//v5/'
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(root/'Ocean5.blend'))

