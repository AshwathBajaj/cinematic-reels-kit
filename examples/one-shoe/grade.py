import cv2 as c,numpy as np,json,subprocess,shutil,sys,math
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
from functools import lru_cache
c.setNumThreads(2)
import os,time
os.chdir(Path(__file__).parent)
cfg=json.load(open('config.json'))
shots=json.load(open('script.json'))
fps=cfg['fps'];W,H=cfg['render'];ow,oh=cfg['export']
kit=next(p for p in [Path('.'),Path('../..'),Path('../../cinematic-reels-kit')] if (p/'fonts'/cfg['font']).is_file())
def font(size):return ImageFont.truetype(str(kit/'fonts'/cfg['font']),size)
capt=json.load(open('words.json'))
def tex(n):
 p=Path('textures') if Path('textures').exists() else kit/'assets'
 return c.resize(c.imread(str(p/(n+'.png')),0),(W,H)).astype('f')
Y,X=np.mgrid[:H,:W].astype('f')
maps=c.convertMaps(X+(tex('edge-x')-128)/53,Y+(tex('edge-y')-128)/53,c.CV_16SC2)
paper=c.cvtColor(np.clip(128+(tex('paper')-128)*.064,0,255).astype('uint8'),c.COLOR_GRAY2RGB)
pressure=tex('ink-pressure')/255
y,x=np.mgrid[:240,:135].astype('f')/240;x-=.28
rng=np.random.default_rng(36);dust=rng.random((60,4))
sky=np.zeros((240,135,3),'f')
for j in range(3):sky[:,:,j]=np.interp(y,[0,.5,.86],[[247,151,74][j],[255,212,127][j],[252,223,174][j]])
def label(d,at,w,size,limit,color='#ffd344',outline=5):
 f=font(size)
 if f.getlength(w)>limit:f=font(int(size*limit/f.getlength(w)))
 for delta,fill in [(4,'#311623'),(0,color)]:
  d.text((at[0],at[1]+delta),w,font=f,anchor='mm',fill=fill,stroke_width=outline,stroke_fill='#1e1219')
@lru_cache(None)
def stamp(w):
 im=Image.new('RGBA',(W,124));label(ImageDraw.Draw(im),(W//2,60),w,int(H*cfg['caption_size']),W*.89)
 im=np.array(im).astype('f');return im[:,:,:3]*im[:,:,3:]/255,1-im[:,:,3:]/255
@lru_cache(None)
def card(n):
 yy,xx=np.mgrid[:H,:W];light=np.exp(-((xx/W-.48)**2+(yy/H-.5)**2)*6)
 im=Image.fromarray(np.stack([26+44*light,24+11*light,38+9*light],axis=-1).astype('uint8'))
 d=ImageDraw.Draw(im);cx=W//2
 d.line((cx-50,H*.306,cx+50,H*.306),fill='#ec6550',width=5)
 if n==34:
  for j,w in enumerate(['He taught his son','honesty.','His son taught him','compassion.']):
   label(d,(cx,H*(.393+j*.072+.032*(j>1))),w,int(H*(.053 if j%2 else .041)),W*.87,'#ffcc45' if j%2 else '#fff5dd',3)
 else:
  label(d,(cx,H*.45),'Would you have',int(H*.056),W*.87,'#fff5df',3)
  label(d,(cx,H*.536),'forgiven him?',int(H*.061),W*.87,'#ffd043',4)
 return np.asarray(im)
def frame(i,clean=False):
 t=i/fps;shot=next(k for k in reversed(shots) if t>=k['start']);n=shot['id']
 if n>=34:return card(n)
 fg=c.imread('frames/%04d.png'%(i+1),-1);fg=c.remap(fg,*maps,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 im=c.cvtColor(fg,c.COLOR_BGRA2RGB)
 a=c.extractChannel(fg,3)
 night=15<=n<=19
 sun=np.exp(-((x-.108-.079*math.cos(t*.81))**2+(y-.187)**2)*22)
 if a.min()<128:
  bg=sky+np.clip((sun-.9)*17,0,1)[:,:,None]*np.array([30,91,159],'f')
  if 49.35<=t<71.85:bg=bg*.75+[0,36,75]
  if night:bg=sky*.11+[0,0,40]
  bg=c.resize(np.clip(bg,0,255).astype('uint8'),(W,H))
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
  gain=light[:,:,None]*np.array([1.06,1,.914] if t<49.35 or t>=71.85 else [1,1.015,1.028],'f')
  air=(sun+np.exp(-((band-.357)*18)**2)*.31)[:,:,None]*np.array([32,22,8],'f')+[3,2,5]
 im=c.multiply(im,c.resize(gain,(W,H)),dtype=c.CV_8U)
 im=c.add(im,c.resize(air.astype('uint8'),(W,H)))
 if n in [5,20,21,22,23,24,27,28,29,30,33]:
  mask=np.clip((abs(x)-.185)*3.5,0,.32)+np.clip((.18-y)*1.6,0,.24)
  blur=c.GaussianBlur(im,(5,5),1.2)
  m=c.resize(mask,(W,H));im=c.blendLinear(im,blur,1-m,m)
 im=c.addWeighted(im,1,paper,.72,-92)
 if n==4:im=c.flip(im,1)
 if clean:return im
 w=next(w for v,w in reversed(capt) if t>=v)
 if w:
  k=int(H*(cfg['top_y'] if n in cfg['top_shots'] else cfg['caption_y']))-60
  tile,alpha=stamp(w);im[k:k+124]=(im[k:k+124]*alpha+tile).astype('uint8')
 return im
def cover():
 a=Image.fromarray(frame(round(cfg['cover_time']*fps),True)).crop((int(W*.014),int(H*.232),int(W*.766),int(H*.984))).resize((ow,oh),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(a)
 label(d,(ow//2,oh*.73),'THE BOY WHO STOLE',int(oh*.047),ow*.89,'#fff3cf',7)
 label(d,(ow//2,oh*.815),'ONE SHOE',int(oh*.08),ow*.89,'#ffd145',8)
 a.save('Elias-V3-Cover.jpg',quality=97)
if __name__=='__main__':
 if '--cover' in sys.argv:cover();quit()
 ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'
 audio=['-i','mix.wav','-c:a','aac','-b:a','256k'] if Path('mix.wav').exists() else []
 proc=subprocess.Popen([ff,'-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-',*audio,'-vf',f'scale={ow}:{oh}:flags=lanczos','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','Elias-One-Shoe-V3.mp4'],stdin=subprocess.PIPE)
 from concurrent.futures import ThreadPoolExecutor
 total=round(cfg['duration']*fps)
 assert all(Path('frames/%04d.png'%k).exists() for k in range(1,1+round(shots[-2]['start']*fps)))
 with ThreadPoolExecutor(max_workers=2) as pool:
  for block in range(0,total,8):
   for im in pool.map(frame,range(block,min(block+8,total))):
    proc.stdin.write(im.tobytes())
   if block%fps==0:Path('progress').write_text(str(block))
 proc.stdin.close();assert proc.wait()==0
 cover()
