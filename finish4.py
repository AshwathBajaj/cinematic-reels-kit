from PIL import Image,ImageDraw,ImageFont
import numpy as np,subprocess as sp,os
from pathlib import Path
os.chdir(Path(__file__).parent)
import json,shutil
from swell import surface
ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg') or '../tools/ffmpeg.exe'
caption=json.loads(Path('captions4.json').read_text(encoding='utf8')) if Path('captions4.json').exists() else []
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
cams=json.load(open('camera4.json'))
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
def frame(i):
 t=(i+1)/24;cx,cy,cz,u,p,sx,sy=cams[i]
 horizon=np.interp(i,[0,14,23,32,48,74,90,101,113,125,138,151,177,185,192,209,219,230,239],[.331,.34,.355,.45,.34,.364,.31,.342,.43,.43,.21,.105,.09,.05,-.35,-.31,.32,.59,.63])
 h=y-horizon
 sunx=-.08+1.39*math.sin(u-.12)+.88*(1-math.cos(u))
 radius=np.hypot(x-sunx,h+.099)
 sky=blend(np.array([166,185,218],dtype='f'),[255,229,201],1+h*2.15)
 sky=blend(sky,[255,249,221],np.exp(-radius*6)*.91)
 sky=blend(sky,[255,255,252],(.038-radius)*130)
 depth=cz/np.maximum(.023,np.maximum(.42*h+.015,(y-.5-sy)*.7826*math.cos(p)+math.sin(p)))
 side=(x-sx)*depth*.7826
 along=depth/math.cos(p)-cz*math.tan(p)
 X=cx+side*math.cos(u)+along*math.sin(u);Y=cy+side*math.sin(u)-along*math.cos(u)
 swell=surface(X,Y,t,np.sin)
 X=X-.24*swell*math.sin(u);Y=Y+.24*swell*math.cos(u)
 n=ns(X*1.4,Y*2+t*.48);r=ns(X*6+t*.32,Y*13+t*1.2)
 f=ns(X*26,Y*54+.53*t)
 sea=blend(np.array([34,57,87],dtype='f'),[57,87,115],.51+n*.091+r*.06+f*.024+swell*1.86)
 # Sunlit ripples and fragmented foam
 wind=ns(8*x+t*.4,53*h-t*1.7)
 fine=ns(72*x+t,360*h-4*t)
 glint=np.exp(-((x-sunx)*5.1)**2)*np.exp(-np.maximum(0,h)*3)
 fleck=ns(44*x+t*1.1,390*h+wind*1.8-3*t)
 sea=blend(sea,[251,174,114],glint*np.clip(swell*5+wind*.21+fleck*.12-.08,0,.42))
 sea=blend(sea,[237,137,93],glint*np.clip(.47*fleck+.46*wind-.28,0,1))
 sea=blend(sea,[255,232,183],glint*np.clip(1.7*fleck+wind-1.76,0,1))
 for j in range(5):
  crest=(.014*1.91**j)*(1+.14*math.sin(t*1.6+j*2))
  if j==4:crest+=.54
  path=h-crest-.038*swell-(.019*np.sin(9*x+j*2.2+t)+.018*x*math.sin(j+t)+.006*wind)*min(1,crest*9)-.002*fine-.001*f
  lit=np.clip(.09+.33*wind+glint*.86+.15*fine,0,1)
  sea=blend(sea,[17,39,73],.48*np.exp(-abs(path-.024)/.022))
  sea=blend(sea,[143,175,209],.76*np.clip(1-path*26,0,1)*(path>0)*np.clip(.38+wind*.31+fine*.13,0,1))
  foam=np.clip((.0028+crest*.019-abs(path))*350,0,1)
  sea=blend(sea,[188,205,225],np.clip(.48+lit*.68+fine*.2,0,1)*foam)
  sea=blend(sea,[255,216,178],np.clip(1-abs(path+.003)*284,0,1)*lit)
 if 145<i<193:
  w=y-1.28+.41*x+.43*math.sin((i-145)*math.pi/48)+n*.009+f*.004+wind*.007
  sea=blend(sea,[105,139,177],(w>0)*np.clip(1-w*6+wind*.23,0,1))
  sea=blend(sea,[229,217,221],(w>0)*(w<.037+r*.008+wind*.01)*.92)
  sea=blend(sea,[255,233,204],(abs(w)<.005)*.66)
 for xx,yy,an,l in [(.15*t,0,.032*math.sin(t*1.4),1.98),(.15*t-1.78,-3.44-.26*math.sin(t),-1.03+.08*math.sin(t*2),1.45)]:
  a=X-xx;b=Y-yy
  d=np.hypot((a*math.cos(an)+b*math.sin(an))/l,(b*math.cos(an)-a*math.sin(an))/.52)
  sea=blend(sea,[12,32,58],np.clip(1.42-d,0,.62))
  dist=d+.046*n+.023*r
  sea=blend(sea,[92,150,173],np.exp(-abs(dist-1.09)*6)*np.clip(r*.26+.55,0,.77))
  sea=blend(sea,[220,233,231],(abs(dist-1.07)<.081)*np.clip(r+.53,0,.96))
  sea=blend(sea,[182,207,223],(abs(dist-1.23-.07*math.sin(4*t))<.027)*np.clip(f+.1,0,.67))
 bg=blend(sky,sea,(h+.001)*720)
 # Keep foreground ink crisp and rack focus on the distant plate.
 focus=float(np.interp(i,[0,12,26,45,90,112,126,145,183,196,211,224,239],[5.1,4.9,2.45,.45,.5,2.28,2.1,.46,.4,1.21,2.42,4.5,5.0]))
 fog=np.exp(-radius*radius/.024)
 bg=blend(bg,[255,244,222],fog*.27)
 bg=c.GaussianBlur(bg,(0,0),focus)

 bg=c.resize(bg,(720,1280))
 fg=c.imread('v4/%04d.png'%(i+1),-1)
 # Broken outline, directional cel shadow, paper tooth
 fg=c.remap(fg,Xp+dx,Yp+dy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 alpha=fg[:,:,3].astype('f')/255
 rgb=fg[:,:,2::-1].astype('f')
 lum=c.cvtColor(fg,c.COLOR_BGRA2GRAY)
 edges=c.Canny(lum,24,61).astype('f')/255
 sil=c.morphologyEx(alpha,c.MORPH_GRADIENT,np.ones((3,3),np.uint8))
 pen=c.GaussianBlur(np.maximum(sil,edges),(3,3),.55)*pressure
 tone=c.GaussianBlur(lum.astype('f'),(15,15),4)
 rim=np.roll(tone,(4,-3),(0,1))-tone
 dark=np.clip(rim/59,0,1)
 rgb=blend(rgb,[92,35,65],.23*dark)
 rgb=blend(rgb,[255,216,172],.24*np.clip(-rim/74,0,1))
 rgb=blend(rgb,[31,16,33],pen*.59)
 alpha=np.maximum(alpha,sil*pressure*.79)
 # Find bottom-facing hull pixels and reflect their actual colours into the wake.
 bottom=1279-np.argmax((alpha>.55)[::-1],axis=0)
 cols=np.arange(720)
 base=rgb[np.maximum(bottom-5,0),cols]
 mask=(bottom<1277)&(bottom>120)&(alpha[bottom,cols]>.45)
 if mask.any():
  lo=max(0,int(bottom[mask].min())-5);hi=min(1280,int(bottom[mask].max())+85)
  wave=c.resize((r*.65+fine*.4+wind*.74),(720,1280))[lo:hi]
  yy=Yp[lo:hi]-bottom.astype('f')
  q=yy+wave*2.2
  hit=mask[None,:]*(q>=-2)
  patch=bg[lo:hi]
  fade=np.exp(-np.maximum(q,0)/20)*hit
  patch=blend(patch,[9,25,48],fade*.76)
  patch=blend(patch,base,fade*np.clip(.18+wave*.26,0,.44))
  patch=blend(patch,[193,221,225],(abs(q-2)<2.8)*hit*np.clip(.4+wave*.61,0,.9))
  bg[lo:hi]=patch
 img=blend(bg,rgb,alpha)
 img+=(paper*.55+rng.standard_normal((1280,720),dtype='f')*1.96)[:,:,None]
 im=Image.fromarray(img.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
 if Path('location.txt').exists() and 44<=i<=100:
  d.multiline_text((360,134),Path('location.txt').read_text(encoding='utf8').strip()[:int(min((i-43)*1.36,(101-i)*3.4))],font=label,align='center',anchor='ma',fill='#1e3856')
 words=next((w for start,w in caption[::-1] if t>=start),'')
 face=font if font.getlength(words)<=660 else typeface(int(52*660/font.getlength(words)))
 d.text((360,1029),words,font=face,anchor='mm',fill='#301a11',stroke_width=7,stroke_fill='#301a11')
 d.text((360,1024),words,font=face,anchor='mm',fill='#ffcf42',stroke_width=5,stroke_fill='#16121b')
 return im
if __name__!='__main__':pass
elif 'test' in sys.argv:
 out=Image.new('RGB',(1080,1440))
 for j,i in enumerate([0,23,41,67,93,114,144,163,172,202,214,233]):
  out.paste(frame(i).resize((270,480)),(j%4*270,j//4*480))
 out.save('proof4.jpg',quality=94);quit()
if __name__=='__main__':
 audio=os.getenv('REELS_AUDIO')
 sound=['-i',audio,'-map','0:v','-map','1:a:0','-c:a','aac','-b:a','192k'] if audio else ['-an']
 cmd=[ff,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-',*sound,'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-t','10','Reel-v4.mp4']
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 for i in range(240):
  if i%24==0:print(i,flush=True)
  proc.stdin.write(frame(i).tobytes())
 proc.stdin.close();assert proc.wait()==0

