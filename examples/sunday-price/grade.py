from pathlib import Path
import cv2 as c,numpy as np,time,subprocess as sp,sys,json
from PIL import Image,ImageDraw,ImageFont
c.setNumThreads(2)
fontpath='Lato-Black.ttf'
if not Path(fontpath).exists(): fontpath=str(Path(__file__).resolve().parents[2]/'fonts/Lato-Black.ttf')
W,H=720,1280
def words(msg,sz=56,w=660):
 im=Image.new('RGBA',(W,160));dr=ImageDraw.Draw(im)
 while True:
  face=ImageFont.truetype(fontpath,sz)
  if dr.textlength(msg,font=face)<=w:break
  sz-=1
 for shift,fc in [(4,'#2b182d'),(0,'#ffd04a')]:
  dr.text((360,80+shift),msg,font=face,fill=fc,stroke_width=5,stroke_fill='#20152b',anchor='mm')
 raw=np.array(im);alpha=raw[:,:,3].astype('float32')/255
 return raw[:,:,2::-1].copy(),1-alpha,alpha
def paste(pic,title,y):
 pic[y-80:y+80]=c.blendLinear(pic[y-80:y+80],*title)
lines=[x.split(' ',1) for x in Path('captions.txt').read_text('utf-8-sig').splitlines() if x.strip()]
groups=[(float(a),float(b),m) for (a,m),(b,_) in zip(lines,lines[1:]) if m!='~']
assert all(len(m.split())<=5 for _,_,m in groups)
captions=[(a,b,words(m)) for a,b,m in groups]
card=[words(m,64) for m in ['Some memories hurt','because only one','of you remembers.']]
def stamp(t):
 q=round(t*1000);return f'00:{q//60000:02}:{q//1000%60:02},{q%1000:03}'
Path('Sunday-Price.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{m}' for i,(a,b,m) in enumerate(groups+[(83,85,'Some memories hurt because only one of you remembers.')])),encoding='utf8')
json.dump(groups,open('phrases.json','w'))
Y,X=np.mgrid[:320,:180].astype('float32')
vignette=-.00094*(X-90)**2-.00061*(Y-147)**2
noise=np.random.default_rng(44)
grain=noise.normal(0,1.63,size=(1280,720)).astype('float32')
grain=c.merge([grain]*3)
def color(img,t):
 gold=38<=t<46;home=46<=t<68.18 or t>=78.87
 night=31<=t<38;board=t<4 or 68.18<=t<72.2
 # Soft glow, edge light and cool fill are applied before typography.
 small=c.resize(img,(180,320),interpolation=c.INTER_AREA)
 light=c.GaussianBlur(np.maximum(0,small.astype('float32')-126),(21,21),4.8)
 if gold or home:
  light+=np.exp(-((X-98)**2+(Y-87)**2)/9448)[:,:,None]*[8,24,32]
  tone=[1.07,1.2,1.31] if gold else [1.16,1.22,1.225]
 else:
  lamp=43+8*np.sin(t*1.65)
  light+=np.exp(-((X-lamp)**2+(Y-53)**2)/6998)[:,:,None]*[29,13,1]
  if night or 26<t<31:
   light+=np.exp(-((X-(134 if night else 87))**2+(Y-178)**2)/1066)[:,:,None]*(.94+.24*np.sin(t*5))*[63,43,0]
  tone=[1.26,1.21,1.21] if not night else [1.24,1.05,.896]
 layer=c.resize(light*.664+(vignette+6)[:,:,None],(W,H))
 col=c.transform(img,np.diag(tone).astype('float32'))
 col=c.add(col,layer+grain,dtype=c.CV_8U)
 if gold or t>=78.87:
  for i in range(68):
   x=int(360+((i*97+t*46)%706)-353);y=int((i*109+t*(347+i))%960)
   if 60<x<660 and (col[y,x,1]>145 and col[y,x,2]>183 or col[y,x,0]>179 and col[y,x,1]>176):
    c.line(col,(x,y),(x-2,y+12),(246,243,225),1,c.LINE_AA)
 if 38<=t<41.79 or 46<=t<49 or 78.88<=t<83:
  for x in (213,495):
   for j in range(8):
    c.circle(col,(int(x+9*np.sin(t*4+j*.58)),round(623-((j*11+t*55)%84))),1,(211,226,237),-1,c.LINE_AA)
 flash=max(0,1-abs(t-38)*4)*103
 if flash:col=c.convertScaleAbs(col,beta=flash)
 return col
def at(i):
 t=i/24
 p=Path('frames')/f'{i+1:04}.png'
 while not p.exists() or p.stat().st_size<1000:time.sleep(.15)
 for _ in range(10):
  if p.read_bytes()[-8:-4]==b'IEND':break
  time.sleep(.1)
 img=c.imread(str(p));assert img is not None,i
 col=color(img,t)
 if i==704:
  cover=col.copy()
  paste(cover,words('SUNDAY PRICE',88),827)
  c.imwrite('Sunday-Price-Cover.jpg',c.resize(cover,(1080,1920),interpolation=c.INTER_LANCZOS4),[1,97])
 if t>=83:
  col=c.convertScaleAbs(c.GaussianBlur(col,(43,43),16),alpha=.28)
  for k,x in enumerate(card):paste(col,x,547+k*86)
 else:
  for a,b,x in captions:
   if a<=t<b:
    high=68.18<=t<72.2 or 9.55<=t<18.2 or 75.98<=t<78.87
    paste(col,x,188 if high else 860 if t<4 else 835)
    break
 return col
if 'review' in sys.argv:
 v=c.VideoWriter('quick.mp4',c.VideoWriter_fourcc(*'mp4v'),1,(360,640))
 for f in [38,124,195,232,291,337,428,475,571,632,700,765]:
  v.write(c.resize(at(f),(360,640)))
 v.release();sys.exit()
pilot='pilot' in sys.argv
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','Mix.wav','-t','10' if pilot else '85','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-threads','5','-crf','16','-pix_fmt','yuv420p','-af','aresample=192000,volume=8dB,alimiter=limit=0.64:level=0:attack=2:release=20:latency=1,aresample=48000','-c:a','aac' if pilot else 'pcm_s24le','Pilot.mp4' if pilot else 'mix.mov']
proc=sp.Popen(cmd,stdin=sp.PIPE)
for i in range(240 if pilot else 2040):
 proc.stdin.write(at(i))
 if not i%120:print(i,flush=True)
proc.stdin.close();sys.exit(proc.wait())
