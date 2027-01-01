from PIL import Image,ImageDraw,ImageFont
import numpy as np,subprocess as sp,os
from pathlib import Path
os.chdir(Path(__file__).parent)
import json,shutil

ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'
caption=json.loads(Path('captions5.json').read_text(encoding='utf8')) if Path('captions5.json').exists() else []
def typeface(size,label=False):
 for fn in ([os.environ.get('REELS_LABEL'),'C:/Windows/Fonts/georgiab.ttf','DejaVuSerif-Bold.ttf'] if label else [os.environ.get('REELS_FONT'),'C:/Windows/Fonts/ariblk.ttf','DejaVuSans-Bold.ttf']):
  if fn:
   try:return ImageFont.truetype(fn,size)
   except OSError:pass
 return ImageFont.load_default(size=size)
font=typeface(52)
label=typeface(40,True)
import cv2 as c,json,math,sys
c.setNumThreads(3)

rng=np.random.default_rng(77)
noise=rng.normal(0,1,(1024,1024)).astype('float32')
y,x=np.mgrid[0:640,0:360].astype('float32');y/=640;x=x/640-.28125
def ns(u,v):
 return c.remap(noise,u.astype('f'),v.astype('f'),c.INTER_LINEAR,borderMode=c.BORDER_WRAP)
def blend(a,b,w):
 return a+(np.array(b,dtype='f')-a)*np.clip(w,0,1)[:,:,None]
Yp,Xp=np.mgrid[:1280,:720].astype('f')
def field(w,h):
 return c.resize(rng.standard_normal((h,w),dtype='f'),(720,1280),interpolation=c.INTER_CUBIC)
dx=field(83,142)*.45+field(290,500)*.22
dy=field(72,131)*.42+field(310,470)*.23
paper=field(430,830)*2+field(150,270)*1.6+field(32,55)*1.3
pressure=np.clip(.75+.16*field(63,115)+.09*field(400,660),.25,1)
from math import sin,cos,pi
caption=[(0,'Every morning,'),(.96,'this father'),(1.62,'taught his son'),(2.4,'to carve'),(2.89,'the same'),(3.34,'wooden eye.'),(4,'Through scorching'),(4.85,'summers.'),(5.49,'Even through'),(6.13,'the monsoons.'),(7.19,'But why'),(7.97,'were his father’s'),(8.72,'hands'),(9.02,'shaking?'),(9.94,'')]
def landscape(wet):
 sky=Image.new('RGB',(600,640));d=ImageDraw.Draw(sky)
 ar=np.array([43,66,99] if wet else [255,157,70]);br=np.array([161,198,201] if wet else [255,239,165])
 for yy in range(640):d.line((0,yy,600,yy),fill=tuple((ar+(br-ar)*min(1,yy/340)).astype(int)))
 if not wet:
  d.ellipse((312,99,397,184),fill='#fffbd3')
 R=np.random.default_rng(123)
 for j,col in enumerate((['#647c96','#455f79','#263f55'] if wet else ['#e79562','#c27e57','#657451'])):
  pts=[(i,225+54*j+27*sin(.024*i+j)+19*cos(i*.039+j*2)+R.uniform(-4,4)) for i in range(601)]
  d.polygon(pts+[(600,640),(0,640)],fill=col)
 for i in range(12):
  xx=int(R.integers(0,585));yy=int(R.integers(320,390));w=int(R.integers(24,67))
  d.rectangle((xx,yy,xx+w,yy+64),fill='#75858c' if wet else '#edb977')
  d.polygon([(xx-6,yy),(xx+8,yy-19),(xx+w-8,yy-19),(xx+w+6,yy)],fill='#393e58' if wet else '#ae4a2b')
  d.rectangle((xx+10,yy+9,xx+19,yy+25),fill='#ffc373' if wet else '#71392c')
 for xx,yy,z in [(145,188,127),(440,161,128),(489,227,79),(52,243,71),(276,265,52)]:
  col='#23364c' if wet else '#464831'
  d.line([(xx-32,470),(xx-4,yy+83),(xx,yy)],fill=col,width=7)
  for a in range(11):
   ang=a*.58;L=z*(.5+R.random()*.55)
   for m in range(18):
    u=m/18;xx1=xx+cos(ang)*L*u;yy1=yy+sin(ang)*L*u*.58-28*sin(pi*u)+38*u*u
    d.line((xx1,yy1,xx1+cos(ang)*11,yy1+R.uniform(7,26)*(1-.5*u)),fill=col,width=5)
 return np.array(sky)
summer=landscape(0);rain=landscape(1)
maps=[c.imread('../../v5/assets/'+m+'.png',0).astype('f') for m in ['paper','edge-x','edge-y','ink-pressure']]
paper=(maps[0]-128)/14;dx=(maps[1]-128)/48;dy=(maps[2]-128)/48;pressure=maps[3]/255
mapx=Xp+dx;mapy=Yp+dy
drops=rng.random((470,4))
caption.extend([(10,'Each time'),(10.45,'the boy finished,'),(11.3,'his father'),(11.9,'checked one'),(12.52,'tiny detail.'),(13.5,'A little crease,'),(14.65,'right beside'),(15.6,'the eye.'),(16.55,''),(16.9,'“Too deep,”'),(18.2,'he’d say.'),(19.35,'“Try again.”'),(20.75,'The boy had carved'),(22.2,'hundreds'),(22.9,'of them.'),(24,''),(25.05,'Who were'),(25.6,'they for?'),(26.66,''),(27,'His father'),(27.65,'always looked'),(28.33,'at the same'),(29.25,'locked cupboard.'),(30.72,'Then one morning,'),(31.88,'the tapping stopped.'),(33,'His father'),(33.65,'couldn’t close'),(34.5,'his fingers'),(35.6,'around the chisel.'),(36.93,'Instead,'),(37.6,'he slid'),(38.2,'a little brass key'),(39.65,'across the table.'),(41.18,'Inside,'),(42.15,'beneath'),(42.95,'a sheet…'),(44.3,'was a wooden face.'),(46.62,'His mother.'),(48.2,'He’d lost her'),(49.52,'when he was three.'),(50.99,'That little crease'),(52,'appeared'),(52.65,'whenever she smiled.'),(54.7,'The boy took'),(55.42,'his father’s'),(56.08,'trembling hand.'),(57.7,'“Let’s finish her'),(58.6,'together, Dad.”')])
grain=c.cvtColor(np.clip(128+paper*.85,0,255).astype('uint8'),c.COLOR_GRAY2RGB)
def frame(i):
 t=i/24;wet=float(np.interp(t,[0,5.125,5.66,16.5,16.7,26.85,27,30.55,30.62,36,41,43,46.4],[0,0,1,1,0,0,1,1,.22,.56,.92,.8,0]))
 flash=sum(a*np.exp(-((i-f)/d)**2) for f,a,d in [(131,.71,1.7),(136,.32,1.1),(186,.2,2)])
 off=int(120+36*sin(.8*t)+(-42 if i>=169 else 0))
 sky=c.addWeighted(summer[:,off:off+360],1-wet,rain[:,off:off+360],wet,flash*147)
 if wet:
  for x0,y0,v,p in drops:
   a=int((x0*410-t*113)%410);b=int((y0*664+t*(450+300*v))%664)-24
   c.line(sky,(a,b),(a-4,b+int(12+14*p)),(173,203,216),1)
 sky=c.GaussianBlur(sky,(0,0),3.5 if i>=169 else 1.25)
 fg=c.imread(('finalframes/' if i<240 else 'filmframes/')+'%04d.png'%(i+1),-1)
 fg=c.remap(fg,mapx,mapy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 A=c.extractChannel(fg,3)
 color=c.cvtColor(fg,c.COLOR_BGRA2RGB)
 edge=c.Canny(c.cvtColor(fg,c.COLOR_BGRA2GRAY),25,72)
 pen=c.multiply(c.GaussianBlur(edge,(3,3),.55),pressure,scale=.71,dtype=c.CV_8U)
 img=c.resize(sky,(720,1280))
 c.copyTo(color,A,img)
 beam=x+y*.48+.04*sin(t*1.24)
 leaf=ns(x*12+sin(t*1.6)*.52,y*13+.35*cos(t*2))
 shade=np.clip((beam-.41+.044*leaf)*28,0,1)*.27+np.clip((.026-beam+.041*leaf)*27,0,1)*.32
 glow=np.exp(-((x-.17+.06*sin(t))**2+(y-.18)**2)*11)
 ray=np.exp(-((beam-.31)*15)**2)
 light=1.07+.032*sin(t*2)+flash*.81-shade*(1-wet*.47)-.6*x*x-.47*(y-.42)**2+.09*ray
 if 27<=t<30.6:light*=.81
 rgb=np.array([1.075,1,.895],'f')*(1-wet)+np.array([.79,.9,1.05],'f')*wet
 gain=c.resize(light[:,:,None]*rgb,(720,1280))
 img=c.multiply(img,gain,dtype=c.CV_8U)
 img=c.multiply(img,c.cvtColor(255-pen,c.COLOR_GRAY2RGB),scale=1/255)
 add=(glow+.24*ray)[:,:,None]*np.array([39,24,8],'f')*(1-.79*wet)+np.array([4,7,16],'f')*wet
 small=c.resize(color,(360,640))
 mask=c.inRange(small,(139,72,33),(223,164,96))
 shine=np.exp(-((beam-.4-.09*cos(t*1.4))*21)**2)
 add+=((mask/255.)*shine*np.clip((y-.42)*5,0,1))[:,:,None]*np.array([32,23,14])
 gold=c.inRange(small,(225,152,29),(255,237,141))
 add+=c.GaussianBlur(gold,(0,0),5)[:,:,None]*np.array([.36,.23,.06])
 img=c.add(img,c.resize(add.astype('uint8'),(720,1280)))
 img=c.addWeighted(img,1,grain,1,-128)
 im=Image.fromarray(img);d=ImageDraw.Draw(im)
 if not wet:
  d.ellipse((312,99,397,184),fill='#fffbd3')
 R=np.random.default_rng(123)
 for j,col in enumerate((['#647c96','#455f79','#263f55'] if wet else ['#e79562','#c27e57','#657451'])):
  pts=[(i,225+54*j+27*sin(.024*i+j)+19*cos(i*.039+j*2)+R.uniform(-4,4)) for i in range(601)]
  d.polygon(pts+[(600,640),(0,640)],fill=col)
 for i in range(12):
  xx=int(R.integers(0,585));yy=int(R.integers(320,390));w=int(R.integers(24,67))
  d.rectangle((xx,yy,xx+w,yy+64),fill='#75858c' if wet else '#edb977')
  d.polygon([(xx-6,yy),(xx+8,yy-19),(xx+w-8,yy-19),(xx+w+6,yy)],fill='#393e58' if wet else '#ae4a2b')
  d.rectangle((xx+10,yy+9,xx+19,yy+25),fill='#ffc373' if wet else '#71392c')
 for xx,yy,z in [(145,188,127),(440,161,128),(489,227,79),(52,243,71),(276,265,52)]:
  col='#23364c' if wet else '#464831'
  d.line([(xx-32,470),(xx-4,yy+83),(xx,yy)],fill=col,width=7)
  for a in range(11):
   ang=a*.58;L=z*(.5+R.random()*.55)
   for m in range(18):
    u=m/18;xx1=xx+cos(ang)*L*u;yy1=yy+sin(ang)*L*u*.58-28*sin(pi*u)+38*u*u
    d.line((xx1,yy1,xx1+cos(ang)*11,yy1+R.uniform(7,26)*(1-.5*u)),fill=col,width=5)
 return np.array(sky)
summer=landscape(0);rain=landscape(1)
maps=[c.imread('../../v5/assets/'+m+'.png',0).astype('f') for m in ['paper','edge-x','edge-y','ink-pressure']]
paper=(maps[0]-128)/14;dx=(maps[1]-128)/48;dy=(maps[2]-128)/48;pressure=maps[3]/255
mapx=Xp+dx;mapy=Yp+dy
drops=rng.random((470,4))
caption.extend([(10,'Each time'),(10.45,'the boy finished,'),(11.3,'his father'),(11.9,'checked one'),(12.52,'tiny detail.'),(13.5,'A little crease,'),(14.65,'right beside'),(15.6,'the eye.'),(16.55,''),(16.9,'“Too deep,”'),(18.2,'he’d say.'),(19.35,'“Try again.”'),(20.75,'The boy had carved'),(22.2,'hundreds'),(22.9,'of them.'),(24,''),(25.05,'Who were'),(25.6,'they for?'),(26.66,''),(27,'His father'),(27.65,'always looked'),(28.33,'at the same'),(29.25,'locked cupboard.'),(30.72,'Then one morning,'),(31.88,'the tapping stopped.'),(33,'His father'),(33.65,'couldn’t close'),(34.5,'his fingers'),(35.6,'around the chisel.'),(36.93,'Instead,'),(37.6,'he slid'),(38.2,'a little brass key'),(39.65,'across the table.'),(41.18,'Inside,'),(42.15,'beneath'),(42.95,'a sheet…'),(44.3,'was a wooden face.'),(46.62,'His mother.'),(48.2,'He’d lost her'),(49.52,'when he was three.'),(50.99,'That little crease'),(52,'appeared'),(52.65,'whenever she smiled.'),(54.7,'The boy took'),(55.42,'his father’s'),(56.08,'trembling hand.'),(57.7,'“Let’s finish her'),(58.6,'together, Dad.”')])
grain=c.cvtColor(np.clip(128+paper*.85,0,255).astype('uint8'),c.COLOR_GRAY2RGB)
def frame(i):
 t=i/24;wet=float(np.interp(t,[0,5.125,5.66,16.5,16.7,26.85,27,30.55,30.62,36,41,43,46.4],[0,0,1,1,0,0,1,1,.22,.56,.92,.8,0]))
 flash=sum(a*np.exp(-((i-f)/d)**2) for f,a,d in [(131,.71,1.7),(136,.32,1.1),(186,.2,2)])
 off=int(120+36*sin(.8*t)+(-42 if i>=169 else 0))
 sky=c.addWeighted(summer[:,off:off+360],1-wet,rain[:,off:off+360],wet,flash*147)
 if wet:
  for x0,y0,v,p in drops:
   a=int((x0*410-t*113)%410);b=int((y0*664+t*(450+300*v))%664)-24
   c.line(sky,(a,b),(a-4,b+int(12+14*p)),(173,203,216),1)
 sky=c.GaussianBlur(sky,(0,0),3.5 if i>=169 else 1.25)
 fg=c.imread(('finalframes/' if i<240 else 'filmframes/')+'%04d.png'%(i+1),-1)
 fg=c.remap(fg,mapx,mapy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 A=fg[:,:,3].astype('f')/255
 color=fg[:,:,2::-1].astype('f')
 edge=c.Canny(c.cvtColor(fg,c.COLOR_BGRA2GRAY),25,72)
 sil=c.morphologyEx(A,c.MORPH_GRADIENT,np.ones((3,3),np.uint8))
 pen=c.GaussianBlur(np.maximum(sil,edge.astype('f')/255),(3,3),.52)*pressure
 leaf=ns(x*12+sin(t*1.6)*.52,y*13+.35*cos(t*2))
 beam=x+y*.48+.047*sin(t*1.35)
 shade=np.clip((beam-.38+.054*leaf)*32,0,1)*.32+np.clip((.035-beam+.044*leaf)*27,0,1)*.41
 exposure=1.04+.051*sin(t*2)+flash*.94
 light=c.resize((exposure-shade*(1-wet*.5)).astype('f'),(720,1280))
 color*=light[:,:,None]*(np.array([1.08,1,.86],'f')*(1-wet)+np.array([.77,.85,1.04],'f')*wet)
 color+=np.array([5,10,22],'f')*wet
 color=blend(color,[29,14,28],pen*.78)
 bg=c.resize(sky,(720,1280)).astype('f')
 img=blend(bg,color,np.maximum(A,pen*.58))
 glow=np.exp(-((x-.16+.066*sin(t))**2+(y-.19)**2)*10)
 img+=c.resize(glow,(720,1280))[:,:,None]*np.array([41,26,9],'f')*(1-wet)
 img+=(paper*.8+rng.standard_normal((1280,720),dtype='f')*1.45)[:,:,None]
 im=Image.fromarray(img.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
 if not wet:
  for a,b,v,p in drops[:48]:
   xx=int(720*((a+t*.032)%1));yy=int(1280*((b-t*.05*v)%1))
   if A[yy,xx]<128:d.ellipse((xx,yy,xx+2,yy+2),fill='#ffebbc')
 words=next(w for start,w in reversed(caption) if t>=start)
 face=font if font.getlength(words)<658 else typeface(int(52*655/font.getlength(words)))
 d.text((360,1028),words,font=face,anchor='mm',fill='#301a11',stroke_width=7,stroke_fill='#301a11')
 d.text((360,1023),words,font=face,anchor='mm',fill='#ffcf42',stroke_width=5,stroke_fill='#16121b')
 return im
if __name__=='__main__':
 if 'test' in sys.argv:
  out=Image.new('RGB',(1080,960))
  for j,i in enumerate([7,36,80,115,150,183,209,234]):out.paste(frame(i).resize((270,480)),(270*(j%4),480*(j//4)))
  out.save('proof2.jpg',quality=95);quit()
 proc=sp.Popen([ff,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-c:a','aac','-b:a','192k','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','-t','60','The-Woodcarver-60s.mp4'],stdin=sp.PIPE)
 for i in range(1440):
  if i%24==0:print(i,flush=True)
  proc.stdin.write(frame(i).tobytes())
 proc.stdin.close();assert proc.wait()==0
