import cv2 as c,numpy as np,json,subprocess,shutil,sys,math
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
from functools import lru_cache
c.setNumThreads(2)
times=json.load(open('script.json'))['times']
capt=json.load(open('words.json'))
def tex(n):
 p=Path('textures') if Path('textures').exists() else Path('../../v5/assets')
 return c.resize(c.imread(str(p/(n+'.png')),0),(540,960)).astype('f')
Y,X=np.mgrid[:960,:540].astype('f')
maps=c.convertMaps(X+(tex('edge-x')-128)/53,Y+(tex('edge-y')-128)/53,c.CV_16SC2)
paper=c.cvtColor(np.clip(128+(tex('paper')-128)*.064,0,255).astype('uint8'),c.COLOR_GRAY2RGB)
pressure=tex('ink-pressure')/255
y,x=np.mgrid[:240,:135].astype('f')/240;x-=.28
rng=np.random.default_rng(36);dust=rng.random((60,4))
sky=np.zeros((240,135,3),'f')
for j in range(3):sky[:,:,j]=np.interp(y,[0,.5,.86],[[247,151,74][j],[255,212,127][j],[252,223,174][j]])
@lru_cache(None)
def stamp(w):
 im=Image.new('RGBA',(720,110));d=ImageDraw.Draw(im)
 for size in range(58,27,-2):
  try:f=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',size)
  except:f=ImageFont.truetype('DejaVuSans-Bold.ttf',size)
  if f.getlength(w)<655:break
 for off,col in [(5,'#30131d'),(0,'#ffd04a')]:d.text((360,54+off),w,font=f,anchor='mm',fill=col,stroke_width=6,stroke_fill='#1b1221')
 im=np.array(im).astype('f');return im[:,:,:3]*im[:,:,3:]/255,1-im[:,:,3:]/255
def frame(i):
 t=i/12;n=sum(t>=v for v in times)
 u=(t-times[n-1])/(times[n]-times[n-1])
 fg=c.imread('frames/%04d.png'%(i+1),-1);fg=c.remap(fg,*maps,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 im=c.cvtColor(fg,c.COLOR_BGRA2RGB)
 a=c.extractChannel(fg,3)
 night=15<=n<=19
 sun=np.exp(-((x-.108-.079*math.cos(t*.81))**2+(y-.187)**2)*22)
 if a.min()<128:
  bg=sky+np.clip((sun-.9)*17,0,1)[:,:,None]*np.array([30,91,159],'f')
  if t<100 and t>=68:bg=bg*.75+[0,36,75]
  if night:bg=sky*.11+[0,0,40]
  bg=c.resize(np.clip(bg,0,255).astype('uint8'),(540,960))
  c.copyTo(im,a,bg);im=bg
 edge=c.Canny(im,35,80);pen=c.multiply(c.GaussianBlur(edge,(3,3),.57),pressure,scale=.57,dtype=c.CV_8U)
 im=c.multiply(im,c.cvtColor(255-pen,c.COLOR_GRAY2RGB),scale=1/255)
 band=x+y*.44+.055*math.sin(1.53*t)
 shade=np.clip((band-.383)*28,0,1)*.26+np.clip((.049-band)*36,0,1)*.29
 if night:
  lamp=np.exp(-(x*x*7+(y-.32)**2*2))
  light=.44+.69*lamp+.017*math.cos(t*7)
  gain=np.stack((light*1.07,light*.865,light*.79+.16),axis=-1)
  air=np.stack([lamp*15+4,lamp*5+7,19+lamp*0],axis=-1)
 else:
  light=1.087-.78*x*x-.53*(y-.46)**2-shade+.028*math.cos(2*t)
  gain=light[:,:,None]*np.array([1.06,1,.914] if t<68 or t>=100 else [1,1.015,1.028],'f')
  air=(sun+np.exp(-((band-.357)*18)**2)*.31)[:,:,None]*np.array([32,22,8],'f')+[3,2,5]
 im=c.multiply(im,c.resize(gain,(540,960)),dtype=c.CV_8U)
 im=c.add(im,c.resize(air.astype('uint8'),(540,960)))
 mask=np.clip((y-.67)*3,0,.67)+np.clip((.23-y)*3,0,.65)+np.clip((abs(x)-.21)*6,0,.45)
 if n==7:mask=np.clip((.23+u*.4-y)*2.8,0,.9) if u>.5 else np.clip((y-.54)*3,0,.89)
 if n in [1,2,3,4,7,9,14,16,18,23,26,27,28,31,32]:mask*=.46
 blur=c.resize(c.GaussianBlur(c.resize(im,(135,240)),(5,5),1),(540,960))
 m=c.resize((np.clip(mask,0,1)*255).astype('uint8'),(540,960))
 im=c.blendLinear(im,blur,(255-m).astype('f'),m.astype('f'))
 im=c.addWeighted(im,1,paper,.83,-105)
 if not night:
  for l,j,b,r in dust[:27]:
   xx=int((l+.027*t)%1*540);yy=int((j-.041*t*b)%1*960)
   if xx<95 or xx>449:c.circle(im,(xx,yy),1,(255,222,159),-1)
 im=c.resize(im,(720,1280),interpolation=c.INTER_CUBIC)
 if n==4:im=c.flip(im,1)
 if n==8:
  for j in [0,1]:
   a=36+int(14*math.cos(t*1.6+j))
   strip=im[:,0:a] if not j else im[:,720-a:]
   strip[:]=c.addWeighted(strip,.13,np.full_like(strip,(61,31,30)),.87,0)
 if n==10 and u<.19:
  k=1+2*int(11*math.sin(u/.19*math.pi));im=c.blur(im,(k,k))
 if t>117.72:
  card=Image.fromarray(im);draw=ImageDraw.Draw(card)
  try:font=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',32)
  except:font=ImageFont.truetype('DejaVuSerif-Bold.ttf',32)
  for j,txt in enumerate(['He taught his son honesty.','His son taught him compassion.']):
   draw.text((360,1062+j*49),txt,font=font,anchor='mm',fill='#fff2c9',stroke_width=4,stroke_fill='#341f1f')
  im=c.addWeighted(im,1-min(1,(t-117.72)*6),np.asarray(card),min(1,(t-117.72)*6),0)
 w=next(w for v,w in reversed(capt) if t>=v)
 if 100<=t<100.45:w=''
 if w:
  k=946 if n not in (2,17,18,29,30,31,32,33) else 72
  tile,alpha=stamp(w);im[k:k+110]=(im[k:k+110]*alpha+tile).astype('uint8')
 return im
if __name__=='__main__':
 if 'test' in sys.argv:
  sheet=np.zeros((5*224,8*126,3),'uint8')
  for j,t in enumerate([1,4.4,7,11,15,18.3,22,27,30,33,37,41,44,48,52,56,59,63,66,70,73,77,81,85,89,92,95,98,101,103,106,110,112.5,113.8,115,116.9,119]):
   if Path('frames/%04d.png'%(1+round(t*12))).exists():sheet[j//8*224:j//8*224+224,j%8*126:j%8*126+126]=c.resize(frame(round(t*12)),(126,224))
  c.imwrite('shots.jpg',sheet[:,:,::-1]);quit()
 ff=shutil.which('ffmpeg') or 'ffmpeg'
 p=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','12','-i','-','-vf','fps=24','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','Elias-One-Shoe-V2.mp4'],stdin=subprocess.PIPE)
 for i in range(1440):
  import time
  while not Path('frames/%04d.png'%min(1440,i+5)).exists():time.sleep(.5)
  p.stdin.write(frame(i).tobytes())
  if i%60==0:Path('progress').write_text(str(i))
 p.stdin.close();assert p.wait()==0
