"""The Half. Opening pilot. Blender 5.2.2."""
from pathlib import Path
import os,sys,json,random,math
here=Path(__file__).resolve().parent
root=here.parents[1]

exec((here.parent/'one-shoe/base.py').read_text('utf8').split('def stroke(')[0])
cfg=json.loads((root/'config/reel.config.json').read_text())
s.render.resolution_x=cfg['render']['width'];s.render.resolution_y=cfg['render']['height']
fps=s.render.fps=cfg['render']['fps'];s.frame_end=fps*13
s.render.filepath='//frames/';s.render.image_settings.compression=8
random.seed(912)
U=random.uniform;pick=random.choice;V=Vector
from mathutils import Matrix
from collections import defaultdict
surfaces=defaultdict(lambda:([],[]))
def facet(a,col,*pts):
 vs,fs=surfaces[a,col];i=len(vs);vs.extend(pts);fs.append(tuple(range(i,i+len(pts))))
def batch():
 for (a,col),(vs,fs) in surfaces.items():
  me=b.data.meshes.new('Hand painted');me.from_pydata(vs,[],fs);me.update()
  ob=b.data.objects.new('Paint '+col,me);ob.parent=a;ob.color=rgb(col);s.collection.objects.link(ob)
 surfaces.clear()
def flat(a,p,r,c,name='Board'):
 o=shape(a,p,r,c,name,True);o.modifiers.clear();return o
def P(a,x,y,z,w,d,c):
 facet(a,c,(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z))
def oval(a,x,y,z,w,d,c):
 facet(a,c,*[(x+w*cos(i*pi/15),y+d*sin(i*pi/15),z) for i in range(30)])
def loop(a,x,y,z,r,c,th=.006):
 line(a,[(x+r*cos(i*pi/12),y+r*sin(i*pi/12),z) for i in range(26)],th,c)
wood='633537';tan='ba7346';rope='c68a50';ivory='ffedbb'
# Sand and water are keyed independently in the compositor.
flat(None,(0,-11,-.055),(80,12.65,.05),'e4ac69','Shore')
flat(None,(0,40,-.078),(140,40,.055),'00feea','Water')
for i in range(3500):
 x=U(-9,9);y=U(-5,1.5);w=U(.007,.114)
 facet(None,pick(['d5995f','f4c584','eab674','db9e60']),(x,y,0),(x+w,y+.006,0),(x+w*.6,y+.013,0))
for i in range(122):
 x=U(-6,7);y=U(-4,1.2)
 if abs(y)>.65:oval(None,x,y,.003,U(.01,.041),U(.009,.019),pick(['ffdb98','b5734d','d98653']))
# Twin ridges of displaced sand and the darker keel scratch
for j in [-1,1]:
 for k in range(3):
  line(None,[(-3.1+i*.405,-.03-.87*(1-i/12)**2+j*(.185+.025*k)+.022*sin(i*.72),.003) for i in range(13)],.014,['bb7444','ffd18a','d8954d'][k])
line(None,[(-3+i*.38,-.036-.87*(1-i/13)**2+.02*sin(i*.8),.005) for i in range(14)],.026,'a95d3a')
def post(x,y,h):
 a=obj('Driftwood post',(x,y,0));o=hull(a,'Split wood',[(0,.093,.074,0,.76),(.52*h,.064,.067,.016,.68),(.91*h,.078,.049,0,.76),(h,.051,.047,0,.68)],'845039')
 o.rotation_euler.y=-.102
 for j in range(6):
  c=U(-.045,.04);line(a,[(c,-.064,.03),(c-.036,-.056,.44*h),(c-.102,-.046,.91*h)],.005,pick(['573032','c58c55']))
 rod(a,(-.053,0,h*.74),(.09,.01,h*.94),.024,wood)
 for j in range(4):loop(a,-.068,0,.64*h+.022*j,.089,rope,.012)
 oval(None,x-.24,y-.051,.004,.372,.081,'b9794d')
 return a
post(3.18,.69,1.18)
def skiff(x,y,angle,size,col,hero=False):
 a=obj('The Half' if hero else 'Moored boat',(x,y,.008));a.scale=(size,)*3;a.rotation_euler.z=angle
 def q(k,side,v):
  return (k*(1.45+.29*v),side*(.016+(.218+.294*v)*(1-abs(k)**2)),.007+.49*v+(.24+.09*k)*k**4)
 for side in (-1,1):
  for r,(l,h,c) in enumerate([(0,.19,'182d46'),(.19,.59,col),(.59,.695,ivory),(.695,.93,col),(.93,1,wood)]):
   for i in range(40):
    u=-1+i/20;v=u+.05
    facet(a,c,q(u,side,l),q(v,side,l),q(v,side,h),q(u,side,h))
  for v in [.22,.48,.916,1]:
   line(a,[q(i/12,side,v) for i in range(-12,13)],.007 if v!=1 else .019,wood if v!=1 else 'cc7648')
  for i in range(53):
   k=U(-.89,.85);z=pick([U(.3,.55),U(.73,.875)]);t0=U(.012,.086)
   line(a,[q(k,side,z),q(k+t0*.45,side,z+.009),q(k+t0,side,z)],.004,'5796a2' if hero else 'cf9668')
 for i in range(-20,20):
  v=i/20;w=v+.05
  facet(a,'623c32',q(v,1,.06),q(v,-1,.06),q(w,-1,.06),q(w,1,.06))
 for k in [-.69,-.28,.31,.69]:
  flat(a,(1.6*k,0,.446+.23*k**4),(.071,.455*(1-k*k),.034),'ac653e')
 if hero:
  # Paint follows the bend at the bow.
  for w,h,depth,col0 in [(.122,.204,.009,'ffdf94'),(.103,.173,.013,'d93528'),(.041,.103,.018,'341e2b'),(.013,.034,.023,ivory)]:
   pts=[]
   for i in range(42):
    th=i*2*pi/42;k=.743+w*cos(th);v=.545+h*sin(th)
    px,py,pz=q(k,-1,v);pts.append((px,py-depth,pz))
   facet(a,col0,*pts)
  for i in range(9):
   loop(a,-.16+.015*sin(i),0,.249+i*.018,.271+.034*sin(i*1.7),'da9958',.015)
  for j in range(14):
   line(a,[(-.82+.27*sin(k*.44+j*.35),-.38+k*.068,.513-.106*sin(k*.32)+.007*j) for k in range(12)],.006,'477a72')
  for i in range(9):
   shape(a,(-.77+.23*sin(i),-.324+.08*i,.59),(.035,.042,.032),'eaa44e')
  rod(a,(-1.15,.09,.53),(.9,.23,.55),.027,'d9a564')
  for d in [-1,1]:rod(a,(1.61,.017*d,.668),(1.594,.017*d,.842),.025,wood)
 oval(a,-.13,-.04,-.003,1.56,.42,'965136')
 return a
boat=skiff(1.12,-.035,0,1,'1661a1',True)
for i,(x,y,ang,sz,c) in enumerate([(-3.72,-2.16,.44,.88,'803d30'),(-3.27,-.83,.41,.89,'39776b'),(-3.26,.48,.36,.84,'bb5940'),(-3.44,1.26,.29,.81,'3f655f')]):
 skiff(x,y,ang,sz,c)
 X=x+1.7*sz*cos(ang);Y=y+1.7*sz*sin(ang)
 post(X+.22,Y-.16,.83)
 line(None,[(X-.14,Y-.041,.61),(X+.01,Y-.08,.489),(X+.19,Y-.155,.552)],.015,'773d2a')
# Buildings and palms on the receding headland
oval(None,-8,4.61,-.006,7.33,3.76,'d39757')
def palm(x,y,h):
 bend=U(-.67,.7);top=V((x+bend,y,h))
 for i in range(14):
  v=i/14;w=(i+1)/14
  rod(None,(x+bend*v*v,y,h*v),(x+bend*w*w,y,h*w),(.032+.063*(1-v))*h/3.2,'603933' if i%3 else '805038')
 for i in range(14):
  a=i*2.4;L=h*U(.27,.5);vec=V((cos(a),sin(a),0));cross=V((-sin(a),cos(a),0));tilt=U(-.33,.31)
  def point(t):return top+L*(t*vec+V((0,0,.216*sin(pi*t)+tilt*t-.215*t*t)))
  col0=pick(['315147','496046','254845','6e7535'])
  for k in range(18):
   t=k/18;v=(k+1)/18
   for j in (-1,1):
    tip=point(v)+L*(.074*vec+(.03+.067*sin(t*pi))*j*cross+V((0,0,-.108*sin(t*pi))))
    facet(None,col0,point(t),point(v),tip)
for i in range(9):
 x=-2.06-i*.997;y=4.77-i*.284+U(-.4,.31);h=U(.91,1.25)
 flat(None,(x,y,h/2),(.56,.71,h/2),pick(['cd834e','fed598','dfac6c']))
 for j in [-1,1]:
  o=flat(None,(x+.336*j,y,h+.156),(.42,.81,.061),'ad4e34');o.rotation_euler.y=.499*j
  for k in range(10):rod(None,(x,y-.81+k*.158,h+.421),(x+.68*j,y-.81+k*.158,h+.05),.021,'7e402f')
 flat(None,(x-.16,y-.72,.381),(.146,.014,.382),'57372e')
 flat(None,(x+.266,y-.72,.591),(.146,.019,.141),'425248')
 if i%2==0:palm(x-.29,y-.93,U(2.56,4.25))
for x,y,h in [(-1.47,5.3,2.69),(-3.22,2.19,3.72),(-4.75,1.11,4.3),(-6,2.5,3.5)]:palm(x,y,h)
for i in range(94):
 x=U(-5,-1.28);y=U(2.16,3.05)
 if x> -2.1:y+=.71
 shape(None,(x,y,.14),(.35,.25,U(.15,.34)),pick(['60713b','876e38','364f38']))
batch()
man=obj('Mohan',(0,0,0))
body=obj('Effort',(0,0,0),man)
brown='a45736';dark='48272a';shirt='bc4721'
def form(a,n,c,rows):
 return hull(a,n,[(z,w,d,0,.88) for z,w,d in rows],c)
cloth=obj('Lungi',(0,0,0),body)
form(cloth,'Linen','fff0cc',[(.495,.181,.201),(.61,.163,.18),(.9,.131,.185),(.961,.123,.16)])
for z0 in [.52,.536,.62,.71,.8,.89]:
 w=.182-(z0-.5)*.13
 form(cloth,'Warp','6f8179',[(z0,w+.004,.205-(z0-.5)*.05),(z0+.008,w+.004,.205-(z0-.5)*.05)])
for i in range(16):
 a=i*pi/8
 u=lambda x:math.copysign(abs(x)**.88,x)
 line(cloth,[(w*u(cos(a)),d*u(sin(a)),z) for z,w,d in [(.496,.185,.206),(.61,.168,.185),(.937,.137,.185)]],.005,'62747a')
chest=obj('Cotton',(0,0,.9),body);chest.rotation_euler.y=.205
form(chest,'Rust',shirt,[(0,.156,.192),(.127,.13,.169),(.35,.151,.211),(.515,.126,.234),(.57,.085,.12)])
for i in range(3):line(chest,[(-.102,-.111,.04+i*.029),(.033,-.17,.116+i*.023),(.089,-.138,.128+i*.044)],.009,'873426')
rod(chest,(0,0,.51),(.037,0,.724),.089,brown)
head=obj('Face Mohan',(.05,0,.728),chest)
form(head,'Mohan skin',brown,[(-.126,.046,.081),(-.087,.094,.113),(.019,.122,.128),(.119,.11,.117),(.161,.06,.08)])
form(head,'Hair','29202a',[(.081,.125,.135),(.148,.128,.126),(.188,.084,.094),(.204,.023,.038)])
shape(head,(0,.079,.042),(.118,.074,.121),'302431')
for j in [-1,1]:
 shape(head,(j*.118,.002,-.011),(.024,.027,.045),brown)
 shape(head,(j*.113,-.038,.044),(.015,.036,.055),'766663')
 for i in range(4):line(head,[(j*.099,-.081,.076+i*.008),(j*.133,-.012,.096+i*.009),(j*.106,.072,.14)],.004,'ba9c81')
 shape(head,(j*.05,-.118,.012),(.028,.011,.013),ivory)
 shape(head,(j*.05+.008,-.128,.011),(.011,.006,.012),ink)
 line(head,[(j*.015,-.132,.03),(j*.064,-.119,.048),(j*.096,-.084,.04)],.009,ink)
 line(head,[(0,-.142,-.05),(j*.044,-.129,-.058),(j*.063,-.106,-.081)],.014,'3d2928')
 for i in range(46):
  a=U(.05,1.5);z=U(-.121,-.065)
  x=j*(.106+.61*(z+.081))*sin(a);y=-(.116+.55*(z+.081))*cos(a)
  rod(head,(x,y,z),(x,y,z+.009),.0027,pick(['dfbb92','503132']))
shape(head,(0,-.137,-.017),(.022,.031,.037),brown)
line(head,[(-.044,-.117,-.079),(0,-.122,-.071),(.04,-.119,-.078)],.005,dark)
for j in [-1,1]:
 p=(.085,.202*j,1.397);e=(-.132,.24*j,1.153);g=(-.414,.15*j,.969) if j<0 else (-.314,-.094,.973)
 rod(body,p,e,.081,brown);rod(body,p,V(p).lerp(V(e),.68),.103,shirt)
 shape(body,e,(.064,.063,.065),brown)
 rod(body,e,g,.063,brown)
 shape(body,g,(.074,.051,.058),brown)
 for i in range(4):
  shape(body,(g[0]-.042+i*.027,g[1]-.031,g[2]-.011),(.017,.028,.04),brown)
line(body,[(-1.27,.095,.78),(-.43,-.15,.97),(-.314,-.094,.973),(-.246,-.141,.9),(-.3,-.21,.68)],.019,rope)
legs=[]
for j in [-1,1]:
 ft=obj('Foot',(0,0,0),man)
 shape(ft,(.042,0,.043),(.114,.051,.042),brown)
 for i in range(5):shape(ft,(.158-i*.006,j*(i-2)*.018,.023),(.033,.013,.021),brown)
 legs.append((ft,shape(man,(0,0,0),(1,1,1),brown),shape(man,(0,0,0),(1,1,1),brown),shape(man,(0,0,0),(.061,.06,.068),brown),shape(man,(0,0,0),(.142,.06,.002),'995436')))
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
tracks=[]
for f in range(1,313):
 t=(f-1)/24;d=max(0,t-9);ph=d*.78;bx=-1.16+d*.57 if f>216 else 1.12
 boat.location.x=bx;key(boat,f,'location')
 man.location=(bx+2.88,-.13,0 if f>216 else -80);key(man,f,'location')
 body.location.z=-.014*cos(4*pi*ph);key(body,f,'location')
 head.rotation_euler=(.1,0,1.06+.12*sin(ph*2*pi));key(head,f,'rotation_euler')
 cloth.rotation_euler.y=.088*sin(2*pi*ph);key(cloth,f,'rotation_euler')
 for i,(ft,shin,thigh,knee,shadow) in enumerate(legs):
  u=(ph+i*.5)%1;v=max(0,(u-.56)/.44);x=(.28-u+v*v*(3-2*v))*.57/.78;y=.104*(2*i-1)
  ft.location=(x,y,.099*sin(pi*v));key(ft,f,'location')
  shadow.location=(x+.035,y,.001);key(shadow,f,'location')
  k=V((x*.48+.059+.125*sin(pi*v),y,.451+.05*sin(pi*v)));knee.location=k;key(knee,f,'location')
  for o,p,r in [(shin,ft.location+V((0,0,.031)),.055),(thigh,V((0,y,.826)),.077)]:
   o.location=(p+k)/2;o.scale=(r,r,(k-p).length*.5+.047);o.rotation_euler=(k-p).to_track_quat('Z','Y').to_euler();key(o,f,'location','scale','rotation_euler')
 if t<5:p=(0,-10.3,5.25);aim=(0,0,1.28);lens=24
 elif t<9:p=(.39,-7.09,2.58);aim=(-.57+1.86*ease((t-5)/4),0,.91);lens=35
 else:p=(bx+1.99,-5.28,1.55);aim=(p[0],0,.915);lens=35
 cam.location=p;cam.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 key(cam,f,'location','rotation_euler');key(cam.data,f,'lens')
 tracks.append([.5-(p[2]-aim[2])/math.hypot(p[0]-aim[0],p[1])*lens/36,aim[0]])
(here/'tracks.json').write_text(json.dumps(tracks))
for start,name in [(1,'Village'),(121,'Sand'),(217,'Mohan')]:s.timeline_markers.new(name,frame=start)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(here/'The-Half.blend'))
