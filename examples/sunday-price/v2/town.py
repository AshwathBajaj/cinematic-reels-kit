# Modular storefronts and walkers, opening crane
town=obj('Market square',(90,0,0))
box(town,(0,-3,-.15),(22,21,.14),'ad8272')
for row in range(14):
 for j in range(-12,13):box(town,(j*.84+row%2*.42,-row*.49,0),(.415,.238,.028),pick(['d69e7d','d9ad90','deb197','d29a79']),.04)
for i in range(-5,6):
 x=i*3.5; h=pick([5,6,7]) if i else 5
 c=pick(['da745a','6f9da0','ffbb72','99749b']) if i else '176578'
 box(town,(x,2,h/2),(1.74,2,h/2),c,.025)
 for z in [.19,2.45,h]:box(town,(x,0,z),(1.78,.17,.096),iv,.06)
 for j in [-1,0,1]:
  for z in [1.16,3.69]+([5.34] if h>5 else []):
   xx=x+j*1.08
   box(town,(xx,-.13,z),(.48,.076,.92 if z<2 else .64),iv,.05)
   box(town,(xx,-.216,z),(.402,.032,.86 if z<2 else .56),'ffca76' if not i or random.random()<.36 else '374560',.05)
   box(town,(xx,-.26,z+.23),(.42,.035,.029),oak)
   box(town,(xx,-.26,z),(.027,.035,.61),oak)
  if j:plant(town, x+j*1.31,-.54,.04)
 for j in range(11):
  box(town,(x+(j-5)*.307,-.495,2.18),(.153,.478,.064),iv if j%2 else 'c84d49',.1).rotation_euler.x=.27
 box(town,(x,-.22,2.74),(1.52,.087,.31),dark,.09)
 label(town,(x,-.317,2.74),['MEMORY SHOP','FLORIST','BOOKS','CAFE','BAKERY','TEA'][abs(i)],.32,iv)
 for j in range(7):orb(town,(x+(j-3)*.44,-.98,2.02),(.047,)*3,'ffe4a4')
for j in [-6,-2.7,2.7,6]:
 disk(town,(j,-1.25,1.23),.058,1.24,dark);orb(town,(j,-1.25,2.59),(.192,.192,.241),'ffe4a4')
 for k in range(9):orb(town,(j*1.42+.44*cos(k),-.89+.32*sin(k),2.4+.44*sin(k*4)),(.62,)*3,pick(['568365','628753','839653']))
 disk(town,(j*1.42,-.89,1.14),.112,1.14,oak)
for i in range(32):
 lane=i%4; direction=(-1)**lane
 a=obj('Pedestrian',(0,0,0),town);a.scale=(random.uniform(.68,.92),)*3;a.rotation_euler.z=direction*pi*.49
 skin=pick(['cb7953','ffbb8b','a76850','ffd6a1']);c=pick(['437b89','b53e54','dda42c','9768ae','263756','e27a49'])
 box(a,(0,0,.94),(.29,.18,.32),c,.14);box(a,(0,0,1.546),(.29,.27,.284),skin,.28)
 box(a,(0,.044,1.796),(.325,.315,.126),pick([dark,oak,c]),.28)
 limbs=[]
 for j in [-1,1]:
  orb(a,(j*.116,-.269,1.56),(.027,.022,.049),dark)
  for arm in [0,1]:
   l=obj('Stride',(j*(.377 if arm else .14),0,1.195 if arm else .641),a)
   box(l,(0,0,-.25),(.105 if arm else .134,.127,.251),c if arm else dark,.16)
   box(l,(0,-.03,-.522),(.102 if arm else .129,.158,.081),skin if arm else iv,.17)
   limbs.append((l,j*(-1)**arm))
 for f in range(1,101,3):
  a.location=(-8.2+i//4*2.2+.31*lane+direction*(f/24-2)*(.88+.06*lane),-1.64-lane*1.165,.04+.047*abs(sin(f*.27+i)))
  a.keyframe_insert(data_path='location',frame=f)
  for l,j in limbs:l.rotation_euler.x=j*.51*sin(f*.27+i);l.keyframe_insert(data_path='rotation_euler',frame=f)
