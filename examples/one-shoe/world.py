from collections import defaultdict
rng=random.Random(338);U=rng.uniform;pick=rng.choice
batch=defaultdict(lambda:([],[]))
def poly(o,c,*points):
 vs,fs=batch[o,c];k=len(vs);vs.extend(points);fs.append(tuple(range(k,k+len(points))))
def tile(o,c,x,y,z,w,d):
 poly(o,c,(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z))
def panel(o,c,x,y,z,w,h):
 poly(o,c,(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h))
def leaf(o,c,x,y,z,w,h):
 poly(o,c,*[(x+w*cos(i*pi/5),y,z+h*sin(i*pi/5)) for i in range(10)])
def ellipse(o,c,x,y,z,w,h):
 poly(o,c,*[(x+w*cos(i*pi/9),y+h*sin(i*pi/9),z) for i in range(18)])
# Staggered stone courses, chipped edges, sand grain and lime mortar
for o,size,col in [(street,.41,['bd8564','c58f6d','ce9a72','be8e70','d4a57e']),(shop,.32,['be8452','aa6a47','c98957']),(home,.23,['7a452f','733d29','894e35'])]:
 for i in range(-13,11):
  for k in range(-12,13):
   w=size*1.86;x=(k+.5*(i%2))*w;y=i*size
   tile(o,pick(col),x,y,.0005,w-.009,size-.007)
   tile(o,'e3b589' if o!=home else 'ab7453',x+.014,y+.006,.001,w-.04,.006)
   for _ in range(7):
    a=x+U(0,w*.86);d=y+U(.01,size*.95)
    tile(o,pick(col),a,d,.0016,U(.003,.09),U(.002,.011))
# facade detail in world space
for i in range(17):
 x=i*1.65-12
 for o,y in [(street,3.5),(park,8)]:
  z=height[o,i];front=y+.271
  for n0 in range(210):
   xx=x+U(-.809,.716);zz=U(0,z-.02)
   panel(o,pick(['b46643','df965c','e3a772','d3895a']),xx,front,zz,U(.013,.093),U(.009,.033))
  panel(o,'945437',x-.817,front-.01,z-.12,1.634,.098)
  panel(o,'ffd09a',x-.817,front-.012,z-.08,1.634,.035)
  for m in [-1,1]:
   X=x+m*.36
   for j in range(5):panel(o,'412c33',X-.178,front-.03,z-1+j*.121,.364,.019)
   panel(o,'af7c61',X-.011,front-.04,z-1.056,.022,.626)
   panel(o,'f4bf89',X-.239,front-.06,z-1.106,.478,.061)
   panel(o,'543d37',X-.248,front-.05,z-1.129,.491,.029)
   for j in range(6):panel(o,'c88961',X-.219,front-.03,z-1.5-j*.146,.058,.067)
  panel(o,'814132',x-.72,front-.02,0,.06,z)
  panel(o,'8c4936',x-.24,front-.03,0,.48,1.42)
  panel(o,'533036',x-.191,front-.05,0,.38,1.36)
# awning stalls
for i in range(-4,5):
 x=.26+i*1.61
 plank(street,(x,2.44,.44),(.721,.325,.44),'754432')
 for j in range(6):
  panel(street,pick(['995237','a85c3b','b86a46']),x-.718+.24*j,2.107,.012,.232,.824)
 for j in [0,.69,.83]:panel(street,'d99963',x-.72,2.096,j,1.44,.053)
 for j in [-1,0,1]:
  color,shade=pick([('e73f25','ff9461'),('f5a426','ffe186'),('579447','9ac952'),('a83450','ec5861')])
  X=x+.46*j
  for row in range(3):
   for k in range(5-row):
    a=X+(k-2+row*.5)*.082;z=.923+row*.064+U(0,.015)
    leaf(street,color,a,2.17-row*.02,z,.055,.053);leaf(street,shade,a-.017,2.166-row*.02,z+.019,.014,.012)
  panel(street,'d49861',X-.208,2.039,.849,.421,.062)
 for j in [-1,1]:
  X=x+.39*j
  rod(street,(X,2.15,2.13),(X,2.15,1.89),.008,'754331')
  shape(street,(X,2.15,1.85),(.067,.066,.09),'ffe283')
for i in range(36):
 x=-9+i*.52;z=2.76+.27*sin(x*1.88)
 poly(street,pick([gold,red,'178477',cream]),(x,1.21,z),(x+.416,1.21,z+.18*cos(x*1.88)),(x+.225,1.21,z-.29))
line(street,[(x/4,1.21,2.76+.27*sin(x/4*1.88)) for x in range(-36,37)],.008,brown)
# Grass clumps, turf, chalk, shadows, trees
for i in range(880):
 x=U(-6,6);y=U(-4,6);r=U(.024,.074)
 ellipse(park,pick(['7a9c4c','8fad58','73954b','99b45e']),x,y,.0002+i*.0000001,r,r*.52)
for i in range(4800):
 x=U(-6.0,6.0);y=U(-6.8,5.3)
 if -.19<x<.58 and -.96<y<-.21:continue
 for j in [-1,0,1]:
  a=x+j*.012;h=U(.015,.066)*(1 if abs(x)>1 or y>1 else .51)
  poly(park,pick(['577e3b','afc960','719b3d','a2bc54','5e8539']),(a-.004,y,.001),(a+.004,y,.001),(a+.014*j,y+.01,h))
for j in [-1,1]:tile(park,'f1efcd',-2.98,j*2.35,.004,5.96,.045)
for i in range(74):
 a=i*2*pi/74;b0=(i+1)*2*pi/74
 poly(park,'ede8c7',*[(r*cos(d),r*sin(d),.006) for d,r in [(a,1.28),(b0,1.28),(b0,1.315),(a,1.315)]])
for i in range(17):
 x=U(-8,8);y=U(5.1,7.4);z=U(2,4.25)
 rod(park,(x,y,.04),(x,y,z),.105,'6a442d')
 for j in range(26):
  a=x+U(-1,1);h=z+U(-.53,.63);r=U(.18,.67)
  leaf(park,pick(['32624a','487944','799541','537943','90ad54']),a,y-.013*j,h,r,r*.84)
# playground swing and slide
for j in [-1,1]:
 x=2.25+j*.97
 for f0 in [-1,1]:rod(park,(x,2.04+.66*f0,.01),(x,2.04,2.41),.05,red)
rod(park,(1.21,2.04,2.41),(3.33,2.04,2.41),.06,gold)
for x in [1.86,2.68]:
 for j in [-1,1]:rod(park,(x+j*.21,2.04,.62),(x+j*.21,2.04,2.41),.013,'394651')
 box(park,(x,2.04,.62),(.248,.137,.038),'147b99')
for y in [1.56,2.11]:
 for x in [-3.18,-2.58]:rod(park,(x,y,.01),(x,y,2.18),.039,'165776')
 rod(park,(-2.58,y,1.46),(-1.39,y,.15),.068,gold)
for i in range(7):rod(park,(-3.18,1.56,.17+i*.207),(-3.18,2.11,.17+i*.207),.026,red)
sl=box(park,(-1.99,1.83,.76),(.92,.28,.045),'ea4c32');sl.rotation_euler.y=.833
box(park,(-2.88,1.83,1.43),(.35,.32,.065),'f3a925')
for j in [-1,1]:
 roof=plank(park,(-2.88+.212*j,1.83,2.28),(.29,.44,.051),'008f97');roof.rotation_euler.y=.55*j
crowd=[]
def extra(o,i,x,y,speed,size):
 root=obj('Shopper' if o==street else 'Player',(x,y,0),o)
 root.scale=(size,)*3
 tone=pick(['a96042','b36a4b','df9963','f3b987','8f4b37'])
 shirt=pick(['cb6040','427579','eeac32','634876','c34b50','279295','427eb4','d98b55'])
 pants=pick(['32435b','433643','373c3c','684438'])
 hair=pick(['392729','271e24','522f28'])
 torso=obj('Chest',(0,0,.79),root)
 hull(torso,'Cotton',[(z,w,w*.74,0,.86) for z,w in [(-.038,.155),(.147,.151),(.424,.198),(.49,.09)]],shirt)
 h=obj('Head',(0,-.011,.622),torso)
 shape(h,(0,0,0),(.154,.145,.197),tone);shape(h,(0,.023,.091),(.166,.148,.127),hair)
 if i%3==0:shape(h,(0,.086,.194),(.1,.094,.086),hair)
 if i%4==0:shape(h,(0,-.057,.136),(.182,.191,.084),pants)
 for j in [-1,1]:
  shape(h,(.056*j,-.137,.004),(.013,.008,.018),hair);shape(h,(.148*j,0,-.016),(.023,.032,.043),tone)
 line(h,[(-.035,-.131,-.068),(0,-.133,-.077),(.035,-.131,-.068)],.004,'79362b')
 arms=[];legs=[]
 for j in [-1,1]:
  arm=obj('Shoulder',(.17*j,0,.37),torso);arms.append(arm)
  rod(arm,(0,0,.025),(.057*j,.023,-.193),.072,shirt)
  rod(arm,(.057*j,.023,-.181),(.067*j,-.067,-.412),.049,tone)
  shape(arm,(.068*j,-.075,-.425),(.054,.05,.082),tone)
  leg=obj('Leg',(.083*j,0,.78),root);legs.append(leg)
  rod(leg,(0,0,.013),(0,-.02,-.364),.091,pants)
  rod(leg,(0,-.02,-.34),(0,0,-.692),.064,pants if o==street else tone)
  shape(leg,(0,-.046,-.72),(.07,.137,.06),cream if i%2 else '382a28')
 if i%3==1 and o==street:
  box(arms[0],(-.073,-.092,-.694),(.096,.146,.136),'bc7943')
  for j in [-1,1]:rod(arms[0],(-.073,-.083,-.447),(-.067,-.08+j*.098,-.56),.012,brown)
 shadow=shape(o,(x,y,.006),(.31*size,.17*size,.006),'ab7251' if o==street else '638840')
 crowd.append((o,i,root,torso,h,arms,legs,x,y,speed,shadow))
for i in range(11):extra(street,i,-6.05+i*1.16,1.84,0,U(.83,1.08))
for i in range(14):extra(street,i+14,-6+i*1.04,.796 if i%2 else 1.34,.59 if i%2 else -.48,U(.69,1.07))
for i in range(7):extra(park,i,-3.02+i*1.025,3.57 if i%2 else 2.49,.41*(-1)**i,U(.62,.85))
def bustle(t):
 for o,i,r,tor,h,arms,legs,x,y,speed,shadow in crowd:
  if o.location.z<-10:continue
  dur=13 if o==street else 7
  if speed:
   r.location.x=((x+speed*t+dur/2)%dur)-dur/2;shadow.location.x=r.location.x
  phase=t*(6.4+.22*(i%4))+i
  r.rotation_euler.z=(math.copysign(1.45,speed) if speed else pi*(i%2))+.15*sin(t+i)
  r.location.z=.029*abs(sin(phase)) if speed else 0
  tor.rotation_euler.y=.032*sin(phase);h.rotation_euler.z=.28*cos(t*1.6+i)
  for k,j in enumerate([-1,1]):
   legs[k].rotation_euler.x=.34*j*sin(phase) if speed else 0
   arms[k].rotation_euler.x=-.36*j*sin(phase) if speed else -.64+.29*sin(t*3+i+j)
for (o,c),(vs,fs) in batch.items():
 mesh=b.data.meshes.new('Painted surface');mesh.from_pydata(vs,[],fs);mesh.update()
 layer=b.data.objects.new('Pigment '+c,mesh);s.collection.objects.link(layer);layer.parent=o;C(layer,c)
# Paper tracing
page=group('Elias tracing');G.append(page)
plank(page,(0,0,0),(.164,.226,.002),'ffefc6')
outline=[(-.043,-.123),(-.053,-.06),(-.049,.019),(-.066,.098),(-.051,.137),(.025,.164),(.065,.149),(.071,.102),(.042,.021),(.034,-.062),(.046,-.116),(0,-.155),(-.043,-.123)]
line(page,[(x,y,.003) for x,y in outline],.0025,'5c4545')
line(page,[(-.132,-.029,.003),(.141,-.029,.003)],.001,'debc91')
for x,y,r in [(.04,.122,.019),(.009,.127,.011),(-.012,.12,.01),(-.031,.109,.008),(-.045,.095,.007)]:
 shape(page,(x,y,.003),(r,r*1.14,.0006),'a28c72')
for i in range(16):
 y=U(-.12,.089);line(page,[(-.029,y,.003),(.032,y+.025,.003)],.0007,'c39c79')
fit=shoe(red);fit.name='Noah fitted shoe';fit.parent=foot;fit.location=(0,-.058,-.069);fit.scale=(.96,.93,1.03)
# persistent grip at ankle; training sizes scale around the heel
def fitshoe(t):
 active=100<=t<108 or 112<=t<116 or t>=117.72
 for part in fit.children:part.hide_render=not active
 if not active:return
 zoom=1 if not 112<=t<116 else [1.17,.84,1][min(2,int((t-112)*.75))]
 fit.scale=(.96*zoom,.93*zoom,1.03)
 fit.location.y=-.058-.083*(zoom-1)
 for part in fit.children:
  if part.get('dye'):C(part,('3077a7' if zoom>1 else 'a45933' if zoom<1 else red))
for part in fit.children:
 if abs(part.color[0]-rgb(red)[0])<.001:part['dye']=True

shadows={actor0:shape(None,(0,0,-20),(.265,.137,.008),'597e3a','Contact') for actor0 in actors}
def contact():
 for a,o in shadows.items():
  if a.location.z<0 or (street.location.z<0 and park.location.z<0):hide(o);continue
  o.location=(a.location.x-.06,a.location.y-.012,.004)
  o.scale.x=.28+.19*abs(sin(t*10.1)) if a==E else .285
  C(o,'597e3a' if park.location.z>-10 else '92613e')
