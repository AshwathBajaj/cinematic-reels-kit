"""Sunday Price. Render the director's R6 cast with the Blender block adapter."""
import bpy as b, math,random,json
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
base=Path(__file__).resolve().parent
cast=json.loads((base/'cast.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='FXAA'
sh=s.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_specular_highlight=False;sh.show_object_outline=True;sh.object_outline_color=(.03,.017,.045)
s.view_settings.view_transform='Standard';s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.frame_start=1;s.frame_end=2040;s.render.fps=24;s.render.filepath='//frames/';s.render.image_settings.compression=5
random.seed(43);pick=random.choice
def rgb(h):
 if isinstance(h,str):h=bytes.fromhex(h)
 return tuple((v/255)**2.2 for v in h)+(1,)
def obj(name,p,a=None,data=None):
 o=b.data.objects.new(name,data);s.collection.objects.link(o);o.location=p;o.parent=a;return o
b.ops.mesh.primitive_cube_add();cube=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
b.ops.mesh.primitive_cylinder_add(vertices=32);cylinder=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12);sphere=b.context.object.data;b.data.objects.remove(b.context.object,do_unlink=True)
def shape(a,p,r,c,mesh=cube,bev=0):
 o=obj('Block',p,a,mesh);o.scale=r;o.color=rgb(c)
 if bev:
  m=o.modifiers.new('Corners','BEVEL');m.width=bev;m.segments=3
 return o
def box(a,p,r,c,v=0):return shape(a,p,r,c,cube,v)
def disk(a,p,r,h,c):return shape(a,p,(r,r,h),c,cylinder)
def orb(a,p,r,c):return shape(a,p,r,c,sphere)
def ink(a,pts,c,w=.009):
 d=b.data.curves.new('Ink','CURVE');d.dimensions='3D';d.bevel_depth=w;d.bevel_resolution=1
 sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,q in zip(sp.points,pts):p.co=(*q,1)
 o=obj('Line',(0,0,0),a,d);o.color=rgb(c);return o
def label(a,p,txt,size,c):
 d=b.data.curves.new('Lettering','FONT');d.body=txt;d.size=size;d.align_x='CENTER';d.align_y='CENTER'
 o=obj('Sign',p,a,d);o.rotation_euler.x=pi/2;o.color=rgb(c);return o
iv='fff0cd';gold='ffbd48';violet='ba8aee';plum='653e72';dark='28203b';oak='91523f';teal='54f7fa';pink='ff7099';hair='45293d'
def table(a,x,y,h,w=1.45):
 box(a,(x,y,h-.052),(w,.403,.052),oak,.064);box(a,(x,y-.394,h-.051),(w,.014,.013),'e89f62')
 for j in [-1,1]:
  for i in [-1,1]:box(a,(x+j*(w-.14),y+.282*i,(h-.1)/2),(.057,.057,(h-.1)/2),'5c3843')
def vial(a,p,c):
 o=obj('Memory',p,a)
 disk(o,(0,0,.115),.078,.108,c);disk(o,(0,0,.244),.045,.036,iv);disk(o,(0,0,.284),.056,.016,gold)
 box(o,(-.043,-.066,.172),(.008,.007,.039),'ffffee')
 disk(o,(0,0,.097),.081,.038,iv)
 return o
def cup(a,p):
 o=obj('Tea',p,a);disk(o,(0,0,.108),.108,.108,iv);disk(o,(0,0,.217),.091,.004,'8a462b')
 disk(o,(0,0,.037),.11,.012,'48b8b0');disk(o,(0,0,.191),.11,.009,gold)
 ink(o,[(.107+.061*cos(k*pi/12),0,.117+.052*sin(k*pi/12)) for k in range(-6,7)],iv,.014)
 orb(o,(0,-.11,.112),(.029,.004,.029),pink)
 return o
def plant(a,x,y,z):
 disk(a,(x,y,z+.103),.142,.103,'cc6245')
 for i in range(7):
  orb(a,(x+.123*cos(i),y+.079*sin(i),z+.35+.119*cos(4*i)),(.075,.051,.197),pick(['3c8475','549b78','86ad63'])).rotation_euler.y=.84*cos(i)
def room(x,style):
 a=obj(style,(x,0,0));cold=style in ['shop','door','night','booth','board'];wood='53384b' if cold else 'ab664e'
 wall={'board':'202344','shop':'21416a','door':'173453','night':'182944','booth':'4e3156','home':'a5d2c9','gold':'ffbf75'}[style]
 box(a,(0,1.64,1.55),(5,.1,5.55),wall)
 for i in range(21):box(a,((i-10)*.396,0,-.06),(.196,5,.057),pick(['364669','354161','2c3c5a'] if cold else ['cb9870','e5af7a','d7a276']))
 for z in [.105,.23,2.77]:box(a,(0,1.45,z),(4,.074,.051),wood)
 if style in ['shop','night','door']:
  for j in (-1,0,1):
   x0=j*1.65
   box(a,(x0,1.43,1.39),(.771,.081,1.145),'142640',.07)
   for i in range(5):
    h=.33+.437*i
    box(a,(x0,1.24,h),(.784,.177,.037),'482e45');box(a,(x0,1.063,h),(.758,.007,.009),teal)
    for k in range(5):
     o=vial(a,(x0-.596+k*.29,1.225,h+.037),pick([teal,'83a0ff',pink,'f3ca72','85ecde']));o.scale.z=random.uniform(.7,1.15)
  for i in [-1,1]:box(a,(i*.8,1.16,1.45),(.019,.032,1.3),teal)
 if style=='door':
  box(a,(0,.977,1.38),(.91,.112,1.375),wood);box(a,(0,.85,1.35),(.784,.038,1.267),'ffe4a4')
  for j in (-1,1):box(a,(.719*j,.789,1.344),(.038,.075,1.296),gold)
  label(a,(0,.757,2.405),'S U N D A Y',.178,oak)
 if style=='booth':
  box(a,(0,1.11,1.34),(1.255,.255,1.354),'38224c',.2)
  for j in [-1,1]:
   for i in range(8):disk(a,(j*(1.037+i*.168),-.4,1.589),.121,1.721,['77335f','9d4268'][i%2])
  label(a,(0,.741,2.29),'R E P L A Y',.165,pink)
 if style in ('gold','home'):
  box(a,(0,1.41,1.724),(1.03,.077,.974),wood);box(a,(0,1.304,1.73),(.922,.05,.879),'ffe6a4' if style=='gold' else 'e2fbff')
  for i in range(20):
   xx=random.uniform(-.86,.86);h=random.uniform(.9,1.56);box(a,(xx,1.232,h/2),(.081,.023,h/2),pick(['91c8c2','74b7c5','bedaca'] if style=='home' else ['dc8a6a','f9b868']))
  for j in [-1,0,1]:
   box(a,(.917*j,1.181,1.69),(.028,.056,.94),wood);box(a,(0,1.184,1.696+.876*j),(.96,.052,.023),wood)
  for j in (-1,1):
   for i in range(4):disk(a,(j*(.95+i*.102),1.034,1.7),.072,1.14,'db714a' if style=='gold' else '638888')
   plant(a,1.38*j,.614,0)
  if style=='home':label(a,(0,1.128,2.823),'W I L L O W   H O U S E',.142,dark)
 return a
shop=room(0,'shop');door=room(10,'door');booth=room(20,'booth');night=room(30,'night');kitchen=room(40,'gold');home=room(50,'home');board=room(60,'board')
for a in [shop,night]:
 table(a,0,-.32,.91,1.844);box(a,(0,-.571,.4),(1.753,.048,.422),'2b4157')
 box(a,(0,-.625,.429),(1.658,.019,.275),'193043');label(a,(0,-.655,.425),'M E M O R Y    E X C H A N G E',.14,teal)
 for i in range(8):disk(a,(.996+.057*(i%3),-.44+.088*(i%2),.923+.022*i),.061,.012,gold)
for a in [booth,kitchen,home]:
 table(a,0,-.452,.79,1.17)
 for j in [-1,1]:
  box(a,(j*.68,.471,.73),(.458,.097,.675),'895552',.14)
  box(a,(j*.68,.243,.395),(.473,.33,.08),'ba8363',.11)
for i in range(3):
 disk(kitchen,(.02,-.598,.804),.236,.009,iv)
 box(kitchen,(.018,-.586,.832+i*.032),(.138,.141,.017),'532d2b',.24).rotation_euler.z=i*.37
for i in range(4):
 box(board,(0,.1,1.6),(1.244-i*.055,.137+i*.011,1.301-i*.053),[oak,gold,'29445c','173249'][i],.035)
for j in [-1,1]:box(board,(j*1.238,-.131,1.602),(.012,.01,1.275),teal)
for z,msg,sz,c in [(2.43,'MEMORY SHOP',.218,teal),(2.18,'W E   B U Y   M E M O R I E S',.089,iv),(1.856,'Breakup     $50',.17,iv),(1.53,'Loss of a loved one',.143,iv),(1.307,'$1,000 +',.182,gold)]:label(board,(0,-.089,z),msg,sz,c)
for z in [2.023,1.103]:box(board,(0,-.112,z),(.899,.012,.007),teal)
newsign=label(board,(0,-.104,.976),'Sundays: pay what you can',.135,pink)

def actor(id,young=False):
 c=cast[id];pal=c['pal'];n=id=='nora';h=id=='hale';e=id=='edith'
 a=obj(id,(0,0,-22));bust=obj('Jacket',(0,0,.7),a)
 shirt=pal['top'] if id!='crane' else '51576d';skin='ffbf92' if n else 'ffce9b' if h else 'ffdbac';locks=hair if n or young else 'f7ebd7' if e else 'cbc8c5' if h else '32253e'
 box(bust,(0,0,.323),(.34,.176,.33),shirt,.12)
 box(bust,(0,-.181,.389),(.094,.012,.251),iv,.05)
 for j in [-1,1]:
  box(bust,(.112*j,-.203,.557),(.061,.012,.102),iv,.08).rotation_euler.y=.684*j
  if h:box(bust,(j*.225,-.178,.197),(.078,.013,.07),'9f571c',.16)
 for l in range(3):orb(bust,(0,-.198,.255+.099*l),(.015,.012,.015),gold)
 if n:
  box(bust,(-.211,-.181,.445),(.082,.013,.039),iv)
  label(bust,(-.211,-.199,.445),'NORA',.042,dark)
  for i in range(2):
   ink(bust,[(.209+i*.055+.029*cos(q*pi/9),-.201,.201+.029*sin(q*pi/9)) for q in range(20)],gold,.009)
   box(bust,(.209+i*.055,-.198,.122),(.009,.011,.051),gold)
 if e:
  for j in [-1,1]:
   box(bust,(j*.244,-.19,.409),(.114,.038,.263),violet,.14).rotation_euler.y=.22*j
   box(bust,(j*.241,-.237,.208),(.102,.008,.021),plum)
 head=obj('Face '+id,(0,0,.937),bust)
 shape(head,(0,0,0),(.302,.274,.286),skin,cylinder,.31)
 for ch in c['hair']:
  x,y,z=ch['px'],ch['py'],ch['pz']
  if h and z>.09:continue
  o=box(head,(x*1.39,-z*1.28,y*1.39),(ch['sx']*1.4,ch['sz']*1.32,ch['sy']*1.47),locks,.32)
  rx,ry,rz=ch['rot'];o.rotation_euler=(rx,-rz,ry)
 if n:
  for i in range(6):box(head,(-.301-.021*cos(i*pi),-.021*i,.064-i*.113),(.077,.084,.071),locks,.33).rotation_euler.y=.44*(-1)**i
  box(head,(-.321,-.128,-.537),(.077,.081,.031),pink,.18)
 if e:orb(head,(0,.151,.293),(.187,.166,.17),locks)
 eyes=[];brows=[]
 for j in [-1,1]:
  eye=obj('Gaze',(.108*j,-.26,.042),head);eyes.append(eye)
  orb(eye,(0,0,0),(.026,.021,.047),dark);orb(eye,(-.006,-.021,.018),(.008,.005,.008),iv)
  br=box(head,(.108*j,-.266,.142),(.047,.011,.01),hair,.39);brows.append(br)
  orb(head,(.168*j,-.236,-.062),(.051,.008,.026),'f29978')
  if h and not young:
   ink(head,[(j*.114+.099*cos(k*pi/20),-.289,.049+.092*sin(k*pi/20)) for k in range(42)],dark,.012)
   box(head,(j*.251,-.142,.053),(.011,.144,.009),dark)
   box(head,(0,-.291,.052),(.021,.011,.009),dark)
  if e:orb(head,(j*.294,0,-.131),(.022,.022,.034),gold)
 mouth=ink(head,[(i*.016,-.277,-.117+.0016*i*i) for i in range(-5,6)],dark,.009)
 lip=orb(head,(0,-.279,-.13),(.046,.01,.02),dark)
 arms=[];legs=[]
 for j in [-1,1]:
  sleeve=obj('Sleeve',(.455*j,0,.551),bust);arms.append(sleeve)
  box(sleeve,(0,0,-.154),(.129,.151,.274),iv if n else shirt,.114)
  box(sleeve,(0,0,-.428),(.13,.152,.036),iv if h else violet if e else teal,.09)
  box(sleeve,(0,0,-.526),(.122,.137,.085),skin,.215)
  if h and j==1:box(sleeve,(0,0,-.514),(.125,.139,.011),gold,.1)
  leg=obj('Step',(j*.166,0,.686),a);legs.append(leg)
  box(leg,(0,0,-.307),(.16,.166,.306),iv if e else pal['pants'],.05)
  box(leg,(0,-.034,-.625),(.16,.204,.061),dark,.16)
  if e:box(leg,(0,0,-.286),(.166,.186,.174),iv,.18)
 orb(a,(0,.004,.001),(.557,.342,.004),'503546')
 return a,bust,head,eyes,brows,mouth,lip,arms,legs,id
N,H,E,C,Y,F=actor('nora'),actor('hale'),actor('edith'),actor('crane'),actor('hale',True),actor('edith',True)
mugs=[cup(None,(0,0,-24)) for i in range(3)]
shawl=obj('Lilac shawl',(0,0,-21));box(shawl,(0,0,0),(.166,.125,.217),violet,.16)
for i in [-1,1]:box(shawl,(0,-.128,.149*i),(.161,.008,.018),plum)
money=obj('Pension',(0,0,0));box(money,(0,0,0),(.189,.017,.116),iv,.031)
label(money,(0,-.019,-.031),'PENSION',.056,oak);ink(money,[(-.179,-.021,.096),(0,-.022,.021),(.179,-.021,.096)],oak,.004)
glow=vial(None,(0,0,-23),teal);label(glow,(0,-.086,.098),'4471',.048,dark)
pen=box(None,(0,0,0),(.014,.027,.148),pink,.1)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
def key(o):
 for k in ('location','rotation_euler','scale'):o.keyframe_insert(data_path=k,frame=f)
def move(o,p,ang=0):
 o.location=p;o.rotation_euler.z=ang;key(o)
def smooth(t):
 v=min(1,max(0,t));return v*v*(3-2*v)
def play(r,x,y,angle=0,walk=0,sit=False,l=0,rgt=0,happy=.4,talk=False,look=0,size=1):
 a,tor,h,eyes,brows,m,lip,arms,legs,id=r
 v=cast[id]['samples'];g=v[(f-1)%len(v)] if v else [0]*5
 wave=sin(t*4.4);step=sin(t*5.12)*walk
 a.scale=(size,)*3;move(a,(x,y,-.189 if sit else 0),angle)
 tor.location.z=.694+.012*wave+.027*abs(step);tor.rotation_euler=(.066 if id=='hale' else .018,.026*sin(t*2)+.04*g[2],.048*step);key(tor)
 h.rotation_euler=(.053*sin(2.9*t)+g[1]*.154,.053*cos(t*1.93),look+.055*sin(t*2.13)+g[0]*.136);key(h)
 for j in range(2):
  e=eyes[j];e.scale.z=max(.045,min(1,abs((t+x*.179)%3.67-1.91)*10));key(e)
  brows[j].rotation_euler.y=(j*2-1)*(.24-.32*happy+.12*wave);key(brows[j])
  legs[j].rotation_euler.x=-1.48 if sit else (j*2-1)*.55*step;key(legs[j])
  arms[j].rotation_euler.x=-(l,rgt)[j]+(-1)**j*.31*step*(1 if (l,rgt)[j]==0 else .083)+.037*wave+max(-.025,min(.025,g[3+j]*.04));key(arms[j])
 lip.scale.z=(.009+.033*abs(sin(t*13))) if talk else .0001;key(lip)
 m.location.z=.024*(1-happy);key(m)
 for j,bp in enumerate(m.data.splines[0].points):
  bp.co.z=-.137+.0014*(j-5)**2*happy;bp.keyframe_insert(data_path='co',frame=f)
def hand(r,j):
 from mathutils import Matrix
 M=Matrix.Identity(4)
 for o in (r[0],r[1],r[7][j]):M=M@Matrix.Translation(o.location)@o.rotation_euler.to_matrix().to_4x4()@Matrix.Diagonal((*o.scale,1))
 return M@Vector((0,0,-.541))
def hold(o,r,j,z=0,dx=0):
 p=hand(r,j);move(o,(p.x+dx,p.y-.142,p.z+z))
def lerp(a,b,v):return Vector(a).lerp(Vector(b),smooth(v))
cuts=[0,4,7,9.55,13,15.47,18.2,20.52,23.95,26,28.33,31,33.6,38,41.8,46,49,51,53.5,57,60.4,63.38,65.64,68.18,72.2,75.98,78.87,81,83,85]
for i,x in enumerate(cuts[:-1]):s.timeline_markers.new('Sunday %02d'%(i+1),frame=round(x*24)+1)
def camera(x,y,z,w,offset=0,up=.19,lens=43):
 d=w*lens/20.25
 p=(x+offset,y-d,z+up);cam.location=p;cam.rotation_euler=(Vector((x,y,z))-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;key(cam);cam.data.keyframe_insert(data_path='lens',frame=f)
for f in range(1,2041):
 t=(f-1)/24;k=sum(t>=a for a in cuts)-1;u=smooth((t-cuts[k])/(cuts[k+1]-cuts[k]))
 # Stage only visible performers.
 for o in [N[0],H[0],E[0],C[0],Y[0],F[0],*mugs,shawl,glow,money,pen]:
  o.location.z=-18;key(o)
 newsign.data.body='Sundays: pay what you can'
 newsign.scale.x=smooth((t-68.51)/1.18);key(newsign)
 if k in (0,23):
  camera(60,0,1.751 if not k else 1.201,2.91-.297*u if not k else 2.29-.219*u,up=.02)
  if k:move(pen,(59.12+1.88*smooth((t-68.4)/1.66),-.191,.908+.026*sin(29*t)))
 elif k in (1,2,6,7,8,24):
  play(N,-.611,.009,.36 if k>=6 else .1,rgt=1.266 if k>=6 else .53,happy=.81 if k<6 or k==24 else -.31,talk=k==7)
  if k<=2:
   play(C,.822 if k==1 else 2.42,.32,-.4,l=1+.256*sin(8*t),rgt=.79,size=1.06)
   move(glow,(.061,-.39,.911))
   camera(0,-.04,1.142,3.89-.64*u,.212) if k==1 else camera(-.527,-.158,1.51,1.82-.38*u)
  else:
   play(H,.623,.027,-.36,l=1.149,happy=.36,talk=k==8)
   if k!=24:hold(glow,N,1,-.038)
   move(money,lerp((.531,-.624,1.05),(-.246,-.65,1.055),(t-18.27)/1.19 if k!=24 else 1-(t-72.28)/1.69))
   camera(.006,-.225,1.39,2.986-.449*u) if k in (6,24) else camera(-.585 if k==7 else .663,-.189,1.522,1.44-.368*u)
 elif k in (3,4,5,25):
  waiting=k==25;d=smooth((t-9.55)/3.662)
  play(H,10,.55-.86*d,.04,walk=sin(pi*d),l=1.282,rgt=1.244,happy=.92 if waiting else .15)
  hold(mugs[0],H,0,-.092,-.085);hold(mugs[1],H,0,-.092,.143);hold(shawl,H,1,.224,.018)
  if waiting:hold(mugs[2],H,1,-.097);move(shawl,(0,0,-20))
  else:hold(money,H,1,-.078)
  if k==3:camera(10,0,1.169,2.402-.556*u)
  elif k==4:camera(9.85,-.795,1.157,1.947-.218*u,up=.318)
  else:camera(10,-.61,1.379,1.951-.273*u)
 elif k in (9,10):
  play(H,20,.082,sit=True,l=1.29,rgt=1.18,happy=.125+1.24*smooth((t-27)/2))
  hold(mugs[0],H,0,-.081);move(mugs[1],lerp(hand(H,1)+Vector((0,-.119,-.071)),(20.538,-.622,.795),(t-26.16)/1.62))
  move(glow,(20,-.487,.793))
  camera(20,-.249,1.206,2.385-.393*u) if k==9 else camera(20,-.131,1.465,1.385-.427*u)
 elif k in (11,12):
  play(N,30,0,.088,rgt=1.09+.56*smooth((t-31.4)/1.4),happy=-.54,look=.229)
  hold(glow,N,1,-.074)
  camera(30.08,-.205,1.364,2.54-.97*u) if k==11 else camera(30.02,-.2,1.617,1.34-.352*u,lens=47+28*u)
 elif k in (13,14):
  play(Y,39.39,.101,.54,sit=True,rgt=1.172,happy=1)
  play(F,40.615,.066,-.493,sit=True,l=1.195,happy=1.33,talk=t>42.12)
  move(mugs[0],(39.338,-.521,.795));move(mugs[1],lerp((39.796,-.43,.795),(40.489,-.49,.795),(t-39.56)/1.78))
  camera(40,-.137,1.121,3.006-.475*u,up=.591) if k==13 else camera(40.624,-.05,1.395,1.459-.547*u,-.183)
 else:
  end=k>=26
  if end:play(N,50,.52,.001,sit=True,l=1.246,happy=1.09)
  play(E,50.708,.115,-.401,sit=True,l=1.106,happy=.26 if k<22 else .942,talk=60.5<t<61.94 or 66.2<t<67.86)
  play(H,49.258,.12,.47,sit=True,rgt=1.224,happy=.66,talk=63.46<t<64.72 or t>81)
  move(mugs[0],(49.409,-.598,.793));move(mugs[1],(50.607,-.597,.793))
  if end:move(mugs[2],lerp((49.791,-.599,.793),(50.027,-.431,.793),(t-79.01)/1.513))
  if k in (16,17,20,22):camera(50.682,-.13,1.391,1.443-.429*u,lens=44+24*u)
  elif k in (18,21):camera(49.296,-.143,1.393,1.326-.302*u)
  elif k==26:camera(50,-.173,1.27,2.872-.48*u,up=.517)
  else:camera(50,-.102,1.242,3.47-.635*u if not end else 3.104+.467*u,up=.365+.641*u)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(base/'Sunday-Price.blend'))
