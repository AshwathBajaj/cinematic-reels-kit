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
b.ops.mesh.primitive_cube_add()
cube=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12)
sphere=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
def shape(parent,p,r,c,n='Detail',box=False):
 o=b.data.objects.new(n,cube if box else sphere);s.collection.objects.link(o);o.parent=parent;o.location=p;o.scale=r;o.color=rgb(c)
 if box:
  m=o.modifiers.new('Rounded edges','BEVEL');m.width=.18;m.segments=2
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
 vs=sweep(path[:-2],(0,1,0));fs=[list(reversed(range(16)))]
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
 skin='c87850' if dad else 'ed9e68';hair='29212a' if dad else '100f19'
 x=-.357 if dad else .316;z=.547 if dad else .381
 body=obj('Father' if dad else 'Son',(x,.368,0))
 shirt='26616a' if dad else '277c80'
 w=.293 if dad else .222
 hull(body,'Linen shirt',[(h,w*v,.163*v,0,.67) for h,v in [(-.186,.88),(.01,.91),(z-.13,1),(z-.034,.96),(z+.037,.54),(z+.05,.35)]],shirt)
 shape(body,(0,0,z+.05),(.086,.084,.154),skin)
 shape(body,(0,-.015,z+.106),(.088,.082,.052),'914137')
 shape(body,(0,-.139,z-.022),(.13,.035,.076),'154451' if dad else '185356')
 for j in (-1,1):
  line(body,[(j*.113,-.159,z+.008),(j*.081,-.183,z-.065),(0,-.183,z-.114)],.006,'dea970' if dad else '165557')
  if dad:
   line(body,[(.01*j,-.171,z-.11),(.012*j,-.168,z-.255),(.016*j,-.16,z-.414)],.002,'164253')
   for u in range(4):shape(body,(0,-.168,z-.134-u*.079),(.009,.005,.009),'e6b377')
  for m in range(3):line(body,[(j*(.14+.017*m),-.155,z-.104),(j*.13,-.161,z-.185),(j*.15,-.15,z-.277)],.002,'183942' if dad else '125259')
  hand=obj('Grip',(0,0,0),body)
  hand['carve']=False
  top=Vector((j*w*.81,-.023,z-.075))
  sleeve=rod(body,top,top+Vector((.04,-.11,-.19)),.104,shirt)

  active=(dad and j==1) or (not dad and j==-1)
  for f in [241]:
   root=top.copy()
   q=Vector((j*.32,-.061,-.19));elbow=Vector((j*.271,.011,.064))
   hand.location=q;hand.rotation_euler=(1.4,0,j*.17)
   path=[(*pt,r*(1 if dad else .84),r*.88*(1 if dad else .84)) for pt,r in [(root,.078),(root.lerp(elbow,.48),.072),(root.lerp(elbow,.85),.06),(elbow,.059),(elbow.lerp(q,.19),.055),(elbow.lerp(q,.45),.052),(elbow.lerp(q,.88),.038),(q,.031),(q,.03)]]
   vs,fs=arm_geometry(path,hand,j)

   arm=arm_object(body,vs,fs)
   arm.name='Continuous arm and fingers'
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
  shape(pupil,(-.005,-.008,.007),(.004,.001,.004),'ffffff')
  line(eye,[(-.049,-.009,.009),(0,-.014,.024),(.049,-.009,.01)],.0028)
  line(eye,[(-.037,-.009,-.017),(0,-.014,-.022),(.036,-.009,-.017)],.0016,'973f4c')
  eye.scale=(1.09,1,1.29)
  brow=line(h,[(j*.027,-.191,.061),(j*.082,-.184,.075),(j*.146,-.149,.056)],.007,hair)
  brow.name='Brow'
  for dx,dz in [(.085,-.058),(.101,-.05),(.119,-.058)]:shape(h,(j*dx,-.17+(dx-.085)*.64,dz),(.003,.002,.003),'a55238')

 line(h,[(-.009,-.188,.01),(-.019,-.187,-.061),(-.004,-.186,-.068)],.002,'884137')
 line(h,[(-.06,-.17,-.107),(-.01,-.18,-.128),(.038,-.178,-.12),(.06,-.169,-.097)],.004,'592338').name='Smile'
 line(h,[(-.022,-.178,-.14),(.01,-.178,-.141),(.025,-.177,-.137)],.0025,'c35a41')
 for i in range(3):
  a=i*.033
  line(h,[(-.087+a,-.134,.293),(-.058+a,-.178,.255),(-.019+a,-.186,.176),(.024+a,-.153,.128)], [.008,.016,.005][i],['e6a341','ffdc7b','ffc357'][i]).name='Honey fringe'
 for j in [-1,1]:
  line(h,[(j*.108,-.129,.27),(j*.16,-.183,.193),(j*.22,-.152,.114)],.009,'f7bf52')
 scarf=obj('Scarf',(0,0,z),body)
 hull(scarf,'Crimson wrap',[(-.112,.045,.09,-.109,1),(-.061,.145,.163,-.044,1),(.016,.166,.181,-.024,1),(.07,.123,.118,-.005,1)],'d7182d')
 line(scarf,[(-.15,-.111,.038),(-.06,-.207,-.011),(.025,-.212,-.018),(.14,-.153,.023)],.016,'fa3832')
 line(scarf,[(-.141,-.142,-.023),(-.024,-.214,-.068),(.121,-.177,-.034)],.008,'941127')
 knot=obj('Scarf knot',(.116,-.192,-.057),scarf)
 for j in [-1,1]:
  tail=hull(knot,'Scarf tail',[(-.177,.004,.006,0,1),(-.111,.044,.017,0,.7),(0,.026,.018,0,.8)],'ec2030' if j==1 else 'b80f2a')
  tail.rotation_euler.y=j*.42;tail.scale.z=1.15 if j==1 else .77
 shape(knot,(0,0,0),(.047,.04,.052),'ff302c')
 for j in [-1,1]:
  leg=obj('Hip',(j*.093,0,-.157),body)
  hull(leg,'Denim',[(-.414,.087,.104,0,.8),(-.24,.091,.117,0,.75),(-.03,.106,.135,0,.74),(.035,.094,.123,0,.9)],'233353')
  hull(leg,'Turnup',[(-.417,.09,.109,0,.8),(-.375,.095,.113,0,.8)],'405875')
  shin=obj('Knee',(0,0,-.40),leg)
  hull(shin,'Shin',[(-.355,.044,.05,0,1),(-.186,.06,.072,.013,1),(-.096,.06,.066,0,1),(0,.062,.066,0,1)],skin)
  hull(shin,'Sock',[(-.391,.053,.056,0,1),(-.254,.055,.059,0,1)],'fff4d8')
  foot=obj('Ankle',(0,0,-.363),shin)
  box(foot,(0,-.047,-.044),(.079,.143,.026),'ffebc8')
  shape(foot,(0,-.049,-.008),(.078,.14,.061),'b72130')
  for u in range(3):rod(foot,(-.041,-.064-u*.025,.039-u*.005),(.041,-.064-u*.025,.039-u*.005),.006,'fff3cf')
 body.name='Elias Vale';body.location=(0,0,.99)
random.seed(38)
actor(False)
cast=b.data.collections.new('Elias Vale');s.collection.children.link(cast)
for o in list(s.objects):
 o.animation_data_clear();cast.objects.link(o);s.collection.objects.unlink(o)
cast.asset_mark()
out=Path(__file__).resolve().parents[1]/'assets'
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.type='ORTHO'
s.render.resolution_x=480;s.render.resolution_y=640
s.render.film_transparent=False;s.display.shading.background_type='WORLD';s.world=b.data.worlds.new('Ivory');s.world.color=rgb('ffedce')[:3]
for i,(ang,height,size) in enumerate([(0,1.49,1.12),(42,1.49,1.12),(90,1.49,1.12),(0,.98,2.19)]):
 a=math.radians(ang);cam.location=(4*sin(a),-4*cos(a),height);cam.rotation_euler=(pi/2,0,a);cam.data.ortho_scale=size
 s.render.filepath=str(out/('Vale%d.png'%i));b.ops.render.render(write_still=True)
s.render.filepath='//renders/'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.shading.light='FLAT';v.shading.color_type='OBJECT';v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
b.ops.wm.save_as_mainfile(filepath=str(out/'Elias-Vale.blend'))
