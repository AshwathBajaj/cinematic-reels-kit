from pathlib import Path
import os
here=Path(__file__).resolve().parent
os.chdir(here)
code=Path('base.py').read_text('utf8').split('random.seed(38)')[0]
code=code.replace("body.name='Elias Vale';body.location=(0,0,.99)","return body").replace("(.04,-.11,-.19)","(.04,-.11,-.19)")
exec(code)
V=Vector
def C(o,c):o.color=rgb(c)
def R(o,p=(0,0,0),a=0):
 o.location=p;o.rotation_euler.z=a
def hide(o):o.location.z=-200
def desc(o,n):return [x for x in o.children_recursive if x.name.startswith(n)]
def people(name,shirt,sz):
 random.seed(38)
 a=actor(False);a.name=name;a.scale=(sz,)*3
 neck=desc(a,'Neck')[0];face=desc(a,'Face')[0]
 for o in a.children_recursive:
  if o.name.startswith('Continuous'):o.modifiers[0].render_levels=1
  if name!='Elias':
   if o.name.startswith('Scarf') or o.name.startswith('Crimson'):o.hide_render=True
   if o.name.startswith('Honey') or o.color[:] in [rgb('f7bf52')]:o.hide_render=True
   if sum(abs(o.color[k]-rgb('277c80')[k]) for k in range(3))<.01:C(o,shirt)
   if o.parent==face and o.type=='CURVE' and o.color[0]>.7:o.hide_render=True
 if sz>1:
  face.scale*=.91
  for j in [-1,1]:
   if name=='Dad':rod(face,(j*.007,-.195,-.084),(j*.094,-.164,-.109),.019,'251728')
   rod(face,(j*.02,-.19,.065),(j*.135,-.15,.066),.01,'251728')
  if name=='Keeper':
   face.scale.x*=1.12
   shape(face,(0,-.06,.239),(.26,.23,.148),'91411e')
   shape(face,(0,-.05,.2),(.249,.232,.142),'b35724')
   shape(face,(0,-.201,.139),(.255,.161,.028),'753729')
   for j in [-1,1]:
    line(face,[(j*.076+.065*cos(t*pi/12),-.205,.041*sin(t*pi/12)) for t in range(25)],.005,'523426')
  else:
   for j in [-1,1]:
    for i in range(4):line(face,[(j*(.171+i*.008),-.141,.142),(j*(.19+i*.006),-.112,.096),(j*.171,-.084,.027)],.004,'c0b19a')
 if name=='Noah':
  for o in a.children_recursive:
   if o.color[0]>.65 and abs(o.color[1]-rgb('ed9e68')[1])<.01:C(o,'bc7046')
  for o in desc(a,'Hip'):
   if o.location.x<0:
    for child in o.children_recursive:
     if not child.name.startswith(('Denim','Turnup')):child.hide_render=True
  shape(face,(0,0,.215),(.24,.214,.143),'269984')
  shape(face,(0,-.155,.154),(.252,.204,.028),'136759')
 if name!='Elias':
  for part in desc(a,'Scarf')[0].children_recursive:part.hide_render=True
 return a
E=people('Elias','277c80',1);D=people('Dad','195368',1.24);K=people('Keeper','9d4d32',1.18);N=people('Noah','f0a936',.96)
actors=[E,D,K,N]
def side(o):return -1 if o.location.x<0 else 1
info={}
for a in actors:
 arms=sorted(desc(a,'Continuous'),key=lambda o:o.data.vertices[0].co.x)
 sleeves=sorted([o for o in a.children if o.type=='MESH' and .102<o.scale.x<.106],key=side)
 print(a.name,len(sleeves))
 info[a]=[arms,sleeves,desc(a,'Neck')[0],desc(a,'Blink'),desc(a,'Brow'),desc(a,'Smile')[0],desc(a,'Hip'),desc(a,'Scarf knot')[0],desc(a,'Grip'),desc(a,'Focus')]
def act(a,x,y,yaw=0,lean=0,turn=0,emotion=0,walk=0,sit=0,reach={},tilt=0,lift=0):
 arms,sleeves,neck,eyes,brows,mouth,hips,scarf,hands,pupils=info[a]
 z=a.scale.x;cycle=t*10.1;w=sin(cycle)*walk;breath=sin(t*3.2+z*12)
 R(a,(x,y,z*(.99+.034*abs(w)-.387*sit+lift)),yaw)
 a.rotation_euler.y=.024*w+tilt;a.rotation_euler.x=.017*breath+.05*walk
 neck.rotation_euler=(lean+.021*breath+.023*w,-tilt+.026*sin(t*2.1),turn+.024*sin(t*3))
 scarf.rotation_euler=(.16*walk*sin(cycle*2),.18*w+.09*sin(t*4),0)
 for h in hips:
  j=side(h);h.rotation_euler.x=j*w*.64-sit*1.49
  k=h.children[-1] if h.children[-1].name.startswith('Knee') else desc(h,'Knee')[0]
  k.rotation_euler.x=max(0,-j*cos(cycle))*.89*walk+sit*1.49
  desc(k,'Ankle')[0].rotation_euler.x=-h.rotation_euler.x-k.rotation_euler.x+.23*j*w
 for o in eyes:o.scale.z=1.26*(1-.96*max(0,1-abs(((t+z*10)%3.12)-1.7)*10))*(1+.12*abs(emotion))
 for o in pupils:o.location.x=.008*sin(turn*3);o.location.z=-lean*.018
 for o in brows:
  j=1 if o.data.splines[0].bezier_points[0].co.x>0 else -1
  o.rotation_euler.y=-j*emotion*.2;o.location.z=.004*breath-.01*emotion
 for pt,zz in zip(mouth.data.splines[0].bezier_points,[-.107,-.128,-.12,-.097]):
  pt.co.z=-.117+(zz+.117)*emotion+.002*breath
 for i,j in enumerate((-1,1)):
  root=V((j*.18,-.023,.306))
  q=V(reach.get(j,(j*(.282+.031*abs(w)),-.12+.31*j*w-.3*sit,-.175+.1*w*w+.111*sit)))
  using=a==N and (100<=t<108 or t>=117.72)
  if using:q=V((j*.275,-.06,-.013))
  ray=q-root;d=ray.normalized();pole=V((j*.43,.64,-1))
  elbow=root+ray*.5+(pole-d*pole.dot(d)).normalized()*math.sqrt(max(.0006,.268**2-ray.length_squared*.25))
  hand=hands[i];hand.location=q;hand.rotation_euler=(max(-.55,min(1.49,math.atan2(elbow.z-q.z,elbow.y-q.y))),0,j*.14)
  gripping=a==E and j==1 and (t<3 or 29<=t<35)
  hand['carve']=gripping or using
  if using:hand.rotation_euler=(1.24,0,0)
  if gripping:hand.rotation_euler=(.44,0,.05)
  if 87<=t<94 and a==E and j==-1:hand.rotation_euler=(-.045,0,.13)
  if 91<=t<94 and a==N:hand.rotation_euler=(.05,0,-.44)
  path=[(*pt,r*.84,r*.74) for pt,r in [(root,.078),(root.lerp(elbow,.48),.072),(root.lerp(elbow,.85),.06),(elbow,.059),(elbow.lerp(q,.19),.055),(elbow.lerp(q,.45),.052),(elbow.lerp(q,.88),.038),(q,.031),(q,.03)]]
  vs,fs=arm_geometry(path,hand,j)
  mesh=arms[i].data;mesh.vertices.foreach_set('co',[v for p in vs for v in p]);mesh.update()
  sleeve=sleeves[i];sleeve.location=root.lerp(elbow,.235);sleeve.scale.z=(elbow-root).length*.48;sleeve.rotation_euler=(elbow-root).to_track_quat('Z','Y').to_euler()
def group(n):return obj(n,(0,0,0))
red='dc2937';gold='f4b951';brown='723429';cream='ffe6bc'
def shoe(color,j=1):
 a=group('Left trainer' if j==1 else 'Right trainer')
 hull(a,'Tapered sole',[(.001,.062,.143,0,.8),(.006,.078,.16,0,.72),(.021,.082,.165,0,.71),(.029,.075,.154,0,.86)],'644138')
 shape(a,(0,-.015,.069),(.083,.159,.064),color)
 shape(a,(0,.075,.098),(.079,.091,.07),color)
 shape(a,(0,.086,.15),(.054,.056,.023),'3e2130')
 for k in range(4):rod(a,(-.047,-.004-k*.024,.132-k*.006),(.047,-.004-k*.024,.132-k*.006),.006,'fff7d9')
 for m in [-1,1]:line(a,[(m*.076,-.091,.068),(m*.084,-.005,.078),(m*.075,.109,.114)],.011,cream)
 box(a,(-.036,.025,-.002),(.008,.069,.003),'edc482');box(a,(0,-.044,-.002),(.044,.008,.003),'edc482')
 return a
worn=shoe('734036')
for i in range(5):rod(worn,(-.072,-.048+i*.033,.026),(-.073,-.028+i*.033,.091),.005,'d3b371')
shape(worn,(-.059,-.092,.067),(.023,.035,.019),'25191c')
gate=group('Gate')
for j in (-1,1):
 for k in range(7):box(gate,(j*(.57+k*.163),0,1.1),(.024,.02,1.1),'553a2c')
 for k in [.25,1.78]:box(gate,(j*1.07,0,k),(.53,.041,.034),'753a32')
A=shoe(red);B=shoe(red,-1);blue=shoe('248bd4')
shop=group('Shop');street=group('Bazaar');home=group('Home');park=group('Football ground');bench=group('Bench');pile=group('Stock');bag=group('Bag');ball=group('Football');sticks=group('Crutches');tree=group('Tree');cash=group('Payment');tear=group('Tear')
G=[worn,gate,shop,street,home,park,bench,pile,bag,ball,sticks,tree,cash,tear,A,B,blue]
def plank(o,p,r,c):
 a=box(o,p,r,c);a.modifiers.clear();return a
for o,col in [(shop,'d18a53'),(street,'dfaa73'),(home,'a36441'),(park,'87905b')]:
 plank(o,(0,0,-.055),(30,30,.05),col)
for i in range(19):
 for o in [home,shop]:
  plank(o,(0,2.4,i*.17),(5,.12,.082),'8e5537' if o==home else 'bf8050')
for i in range(5):
 z=.4+i*.47
 plank(shop,(0,2,z),(4,.33,.032),brown)
 for j in range(-7,8):
  x=j*.56
  plank(shop,(x,2,z+.19),(.259,.24,.146),[red,'268485','704334',gold][(i+j)%4])
  plank(shop,(x,1.755,z+.19),(.091,.01,.038),cream)
  plank(shop,(x,1.99,z+.335),(.267,.25,.031),'ffe1ab')
for o in (shop,home):
 box(o,(0,-.05,.884),(1.52,.465,.052),'a65130')
 for i in range(25):
  x=random.uniform(-1.5,1.1);y=random.uniform(-.49,.37)
  line(o,[(x,y,.937),(x+.17,y+.01,.937),(x+.38,y,.937)],.0015,brown)
 for j in [-1,1]:
  for k in [-1,1]:plank(o,(j*1.34,k*.33,.42),(.07,.064,.43),brown)
for j in range(7):
 a=shoe([red,gold,'49719c','398260','a9374c','694960','3a4975'][j],-1);a.parent=pile;R(a,((j-3)*.335,0,0),.15)
for i in range(7):
 x=(i-3)*.28
 plank(home,(x,2.21,1.79),(.132,.02,.56),'35446c')
shape(home,(0,0,2.34),(.17,.17,.165),'fff4ac')
rod(home,(0,0,2.5),(0,0,4),.013,brown)
height={}
for i in range(17):
 x=i*1.65-12
 for o,y in [(street,3.5),(park,8)]:
  h=random.uniform(3.25,5.4);height[o,i]=h;plank(o,(x,y+1,h/2),(.813,.7,h/2),random.choice(['e19958','bc7250','efa66c','d38e70']))
  for m in [-1,1]:plank(o,(x+m*.36,y+.282,h-.74),(.19,.02,.32),'514341')
 plank(street,(x,2.74,1.14),(.047,.047,1.14),brown)
 for k in range(4):
  r=plank(street,(x+k*.41,2.82,2.45),(.206,.83,.05),cream if k%2 else red);r.rotation_euler.x=.25
  plank(street,(x+k*.41,2.03,2.17),(.207,.045,.115),cream if k%2 else red)
for j in [-1,1]:
 plank(park,(j*1.36,2.91,1),(.048,.05,1),cream)
 plank(park,(j*3,-1,.001),(.038,5,.002),cream)
plank(park,(0,2.91,2),(1.4,.043,.044),cream)
for i in range(16):plank(park,(-1.31+i*.175,2.95,1),(.007,.012,1),'ead6ad')
for i in range(12):plank(park,(0,2.95,.16*i),(1.32,.012,.007),'ead6ad')
for j in [-1,1]:
 plank(bench,(j*.74,.12,.49),(.047,.045,.49),brown)
 plank(bench,(j*.74,-.15,.22),(.047,.048,.23),brown)
 for m in [-1,1]:rod(sticks,(j*.315,-.123,.533),(j*.219,-.057+m*.069,1.164),.016,'cd9a62')
 rod(sticks,(j*.36,-.155,.025),(j*.315,-.123,.533),.019,'ab7244')
 rod(sticks,(j*.219,-.154,1.164),(j*.219,.047,1.164),.039,'452c2a')
 rod(sticks,(j*.263,-.152,.868),(j*.263,-.021,.868),.022,brown)
 shape(sticks,(j*.36,-.155,.024),(.033,.033,.025),'463036')
for i in range(3):
 plank(bench,(0,.1-i*.148,.427),(1,.07,.041),'b6542d')
 plank(bench,(0,.176,.677+i*.145),(1,.041,.061),'bc6034')
shape(bag,(0,0,.19),(.228,.129,.21),'a66b39')
shape(bag,(0,0,.337),(.178,.103,.066),'522e21')
for j in [-1,1]:line(bag,[(-.11,j*.071,.31),(0,j*.08,.54),(.11,j*.071,.31)],.014,'d59b57')
shape(ball,(0,0,0),(.136,)*3,cream)
for j in range(10):
 a=j*2.4;z=.11-j*.024;r=math.sqrt(.13**2-z*z)
 shape(ball,(r*sin(a),r*cos(a),z),(.043,)*3,'262438')
rod(tree,(0,0,-.3),(0,0,4),.3,'74432c')
for i in range(7):shape(tree,(sin(i)*.8,cos(i)*.8,3.2+.2*i),(.94,.89,.8),'416b45')
plank(cash,(0,0,0),(.134,.069,.008),'73b676');shape(cash,(0,0,.009),(.034,.034,.002),cream)
shape(tear,(0,0,0),(.007,.006,.012),'d3eff7')
camdata=b.data.cameras.new('Lens');cam=b.data.objects.new('Camera',camdata);s.collection.objects.link(cam);s.camera=cam
camdata.sensor_fit='VERTICAL';camdata.sensor_height=36
def camera(p,q,l=40):
 cam.location=p;cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();camdata.lens=l
def lerp(a,b):return V(a).lerp(V(b),u)
shots=json.loads(Path('script.json').read_text())
cfg=json.loads(Path('config.json').read_text())
fps=cfg['fps']
def timing(f):
 actual=f/fps
 i=max(i for i,k in enumerate(shots) if k['start']<=actual)
 shot=shots[i];a,z=shot['source']
 u=(actual-shot['start'])/(shots[i+1]['start']-shot['start'])
 return shot['id'],u,a+u*(z-a)

s.render.resolution_x,s.render.resolution_y=cfg["render"];s.render.image_settings.compression=4
def draw(f):
 global t,u
 n,u,t=timing(f);u=.55*u+.45*ease(u)
 bag.scale=(1,1,1);D.scale=(1.24,)*3;K.scale=(1.18,)*3
 for a in G+actors:hide(a);a.rotation_euler=(0,0,0)
 p=ease((u-.13)/.71);v=sin(pi*u)
 if 20<=n<=28:n-=1
 elif n==19:n=18;u=.88+u*.12
 if n in [1,3,4,6,7,8,9,10,11,12,13,14,33] and not(n==33 and u>.43):R(shop)
 if n==1:
  r=ease(.37+u*1.61);x=.139-.079*r;y=.12+.247*r;z=.937+.259*r
  R(A,(x,y,z),-.14*r);R(B,(-.116,.12,.937))
  act(E,0,.688,0,.39,emotion=-.36,reach={1:(x,y+.076-.688,z+.189-.99)})
  camera((x+.18,-1.64+.27*p,1.49),(0,.5,1.46),52)
 elif n==2:
  R(park);R(bench,(.45,1,0));R(ball,(.65,.31,.14));act(N,.54,.81,-.31,.24,-.22,-.47,sit=1);x=-.74+.95*u;act(E,x,0,1.45,.03,-.34,0,.81)
  camera((-.16+.28*u,-2.25,1.28),(.246,.47,1.39),51)
 elif n==3:
  R(B,(-.116,.12,.937));camera((0,.119,2.47-.49*u),(-.1*u,.12,.94),50)
 elif n==4:
  r=ease((u-.47)*2);x=.13-.11*r;y=.216+.201*r;z=1.16+.135*r
  R(A,(x,y,z));A.rotation_euler.x=-1.47+.41*p+1.06*r;A.rotation_euler.y=pi*(1-r)
  act(E,0,.68,0,.33,emotion=-.21,reach={1:(x+.118,y+.136-.68,z-.99)})
  camera((.09,-.891-.32*u,1.25+.32*r),(x,y,z+.024+.16*r),100-41*r)
 elif n==5:
  R(street);act(E,-1.36+2.8*u,0,1.53,.19,-.26,.3,.79);
  camera(lerp((-2,-5,2.78),(1,-4.5,1.71)),(0,1,1.36),25)
 elif n in (6,7,12):
  R(pile,(0,-.09,.937))
  act(K,.02,.71,0,.51,-.39+.8*p,-.92,reach={1:(.24,-.43,-.1)})
  if n==6:camera((.42,-2.07,1.885),(.1,.41,1.47),40)
  if n==7:camera((-1.05+2.1*u,-.084,2.44),(-1.05+2.1*u,-.09,1),42)
  if n==12:
   act(D,-.79,.61,.58,.21,.55*p,-.48);camera((-.49,-2.62,1.82),(-.42+.28*p,.61,1.83),44)
 elif n in [8,9,10]:
  r=0 if n==8 else p if n==9 else 1
  R(blue,(.13,.139,.937));act(E,0,.68+(1-u)*1.18*(n==8),0,.33,.22*(1-r),-.83 if n==10 else 0,.44 if n==8 else 0,reach={1:(.14,-.11-.345*r,-.069+.199*r)})
  if n==8:
   R(pile,(-.21,-.271,.94));act(K,.771,.74,-.39,.2,-.53,-.59);camera((.56,-4.39+.62*p,1.54),(.16,.58,1.26),29)
  if n==9:camera((.28,-1.31+.13*u,1.25),(.104,.48,1.416),45)
  if n==10:
   act(K,.592,.571,-.59,.23,-.38,-.86,reach={-1:(-.344,-.143,.087)})
   camera((.32,-2.21,1.31),(.31,.49,1.42),36)
 elif n==11:
  act(D,.06,1.73-1.07*u,0,.21,-.37,-.67,.69)
  camera((-.34,-1.45,1.03),(0,.85,1.61),39)
 elif n==13:
  act(D,0,.76,0,.34-.19*p,.4-.62*p,-.94+.67*p)
  camera((-.45+.91*u,-1.28,1.94),(0,.7,2.032),60)
 elif n==14:
  act(D,-.27,.65,.49,.12,.39,-.54);act(K,.68,.71,-.74,.24,-.41,-.55)
  camera((.44,-1.89+.28*p,1.91),(-.19,.6,1.94),62)
 elif n<=18:
  R(home);act(D,-.456,.635,1.09,.28,.19,-.73+.47*p)
  act(E,.408,.635,-.99,.38+.13*v,.22*p,-.92,reach={1:(.118,-.417,.03),-1:(.029+.028*sin(t*9),-.412,.079)})
  if n==15:camera((.19,-3.14+.51*u,1.55),(0,.37,1.37),35)
  if n==16:camera((.39,-1.22+.21*u,1.93),(-.384,.583,1.997),60)
  if 57<=t<65:
   slide=ease((t-57.12)/2.55)
   R(page,(.232-.258*slide,-.023,.944),-.23+.31*slide)
   page.scale.x=.44+.56*slide
   if t<61:camera((.12,-.57,2.13),(.18-.17*slide,-.001,.95),49)
   else:camera((-.061,-.185,1.927-.21*p),(-.02,-.01,.94),55)
  if n==18 and t>=65:camera((.079,-1.12+.051*p,1.6),(.322,.54,1.62),53)
  if t>64:
   face=info[E][2].children[0]
   tear.parent=face;R(tear,(.091,-.186+.018*p,-.046-.067*p))
 elif n<=20:
  R(street);x=-1.41+u*2.71
  act(E,x,0,1.57,.115,-.23,.02,.71,reach={-1:(-.279,-.09,-.12)})
  R(bag,(x+.08,-.317,.424+.032*sin(t*10)),1.51)
  act(D,x-2,.59,1.45,.1,-.56,-.34,.56)
  if n==19:camera((x-1.54,-5.53,1.75),(x-.94,.04,1.18),31)
  else:
   R(tree,(x-1.37,-.1,0));camera((x-1.95,-5.41+1.02*u,1.54),(x-1.972,.53,1.89),100 if n==20 else 72)
 else:
  R(park);R(bench,(.28,0,0))
  if n==21:
   hide(bench);act(E,0,-1.5+2.64*u,pi,walk=.46)
   camera((1.06,-6.75,5.22-2.51*p),(0,.63,1.16),24)
  elif n==22:
   hide(bench)
   R(ball,(-.87+1.93*u,-1.18,.14+.45*abs(sin(u*8))))
   act(K,-1.45+2.02*u,-.98,1.36,walk=.87);act(D,1.73-1.49*u,-.71,-1.56,walk=.8)
   for child in (K,D):child.scale=(.78,)*3;child.location.z=.79+.041*abs(sin(t*10.1))
   act(E,-.65+1.02*u,.54,1.36,.13,-.18,.06,.48)
   camera((-1.69+2.05*u,-5.81,1.36),(0,0,1.09),29)
  elif n==33:
   if u<=.43:
    hide(park);hide(bench);R(pile,(0,-.12,.937));act(K,.4,.71,-.38,.38,-.4,.7);act(D,-.45,.64,.86,.31,.31,.62,reach={1:(.204,-.39,-.035)});R(cash,(-.31+u,.104,.96),.23);camera((0,-1.93,1.84),(0,.35,1.39),36)
   else:
    m=(u-.43)/.57;hide(bench);act(E,-1.07+.5*m,.21,1.14,.37,0,1,.83)
    act(N,.84,0,-.47,.21,-.28,1,lift=0);R(sticks,(.84,0,0),-.47)
    R(ball,(-.395+1.16*m,-.157,.143+.22*sin(m*pi)),m*6)
    camera((.31,-4.72-m*2,1.19+1.44*m),(0,0,1),32)
  else:
   stand=1 if n==29 else float(n in [30,32])
   act(N,.29,-.177-.23*stand,-.19,.32-.31*stand,-.28,-.51 if n<25 else .85*v if n<27 else 1,sit=1-stand,lift=.081*sin(pi*stand),reach={j:(.305*j,-.128,-.047) for j in [-1,1]} if stand else ({-1:(-.143,-.38,.237),1:(.026,-.327,.217)} if n==25 else {}))
   if n==23:camera((1.07,-3.47+.35*u,1.31),(.27,-.17,1.26),85)
   if n in [24,25]:
    R(bush,(.05*(1-p),-.01,.031))
    act(E,-.44,-.453,1.19,.35,.21,.31,sit=.77,reach={-1:(-.114,-.253-.143*p*(n==25),-.009+.123*p if n==24 else .117),1:(.22,-.31,-.066)})
    R(bag,(-.092,-.549,.40-.137*p if n==24 else .254))
    R(A,(-.122+.221*p*(n==25),-.568,.697+.108*p if n==24 else .806),1.35)
    if n==24:camera((-.19,-3.08,1.39),(-.062,-.4,1.084),40)
    else:camera((-.04,-3.05,1.23),(-.049,-.41,1.085),46)
   if n==27 and u>.64:n=28
   if n in [26,27]:camera((-.25+.36*u,-1.76+.1*u,1.253),(.256,-.21,1.20),61)
   if n==28:
    act(D,0,-2,0,.26,-.08,-.48+.798*p);camera((.18,-3.97+.311*u,2.021),(0,-2.069,2.034),57)
   if n in [29,30,32]:
    R(sticks,(.29,-.407,0),-.19)
    
    if n==29:camera((.17,-2.25-1.23*p,1.45),(.29,-.448,1.46-.48*p),45)
    if n==30:camera((.59,-3.53-.44*u,1.24),(.27,-.42,.98),45)
    if n==32:
     R(page,(.035,-.597,.008),.05)
     camera((.307,-1.57,.928),(.193,-.575,.096),47)
   if n==31:
    R(worn,(.85,-.51,.003),.86);camera((1.039,-1.42,.336),(.85,-.51,.081),64)
ankle=[a for a in desc(N,'Hip') if a.location.x>0][0]
foot=desc(ankle,'Ankle')[0]
for part in foot.children_recursive:part.hide_render=True
for person in [K,D]:
 for part in desc(person,'Face')[0].children_recursive:
  if part.scale.x==0:continue
  if .018<part.scale.x<.021 and part.location.z<-.075:part['beard']=1
exec(Path('world.py').read_text('utf8'))
bush=group('Near hedge');G.append(bush)
for i in range(44):
 x=-.55+i*.036
 z=.48+.04*cos(12*x)+.07*sin(i*3.51)
 leaf0=shape(bush,(x,-1.12-.04*cos(i),z),(.084,.088,.152),['48644a','576e43','81904d','364f40'][i%4])
 leaf0.rotation_euler.y=sin(i*1.73)*.92
shape(bush,(0,-1.03,.15),(1.3,.19,.356),'3b5741')
cache={a:[o for o in a.children_recursive if not o.hide_render] for a in G+actors}
def update(scene,*args):
 draw(scene.frame_current-1)
 for a,parts in cache.items():
  gone=a.location.z<-30
  for o in parts:
   off=gone or (79<=t<83 and bool(o.get("beard")))
   if o.hide_render!=off:o.hide_render=off
 bustle(t);fitshoe(t);contact()
 if 43<=t<50:
  smile=info[D][5];smile.scale.z=1+.03*sin(t*26)
  info[D][2].rotation_euler.x+=.052*sin(t*4)
  info[D][2].rotation_euler.z+=.071*cos(t*3.1)

s.frame_start=1;s.frame_end=round(shots[-2]['start']*fps);s.render.fps=fps;s.render.filepath=str(here/'frames')+os.sep
s.render.use_persistent_data=True
for k in shots[:-2]:s.timeline_markers.new('Shot %02d'%k['id'],frame=round(k['start']*fps)+1)
exec(Path('headroom.py').read_text('utf8'))
b.app.handlers.frame_change_pre.append(update)
b.app.handlers.frame_change_post.append(inspect_heads)
update(s)
if '--check-heads' in sys.argv:
 from types import SimpleNamespace
 for fid in range(1,s.frame_end+1):
  draw(fid-1)
  inspect_heads(SimpleNamespace(frame_current=fid))
 print('Checked frames',s.frame_end)
elif '--samples' in sys.argv:
 s.render.resolution_percentage=34
 for i,k in enumerate(shots[:-2]):
  s.frame_set(round((k['start']+shots[i+1]['start'])*fps*.5)+1);s.render.filepath=str(here/('test/%02d.png'%i));b.ops.render.render(write_still=True)
else:
 s.render.filepath='//frames/'
 b.ops.wm.save_as_mainfile(filepath=str(here/'Shoe.blend'))
