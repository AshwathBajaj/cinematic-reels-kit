from pathlib import Path
import sys,cv2 as c,json,numpy as np,subprocess as sp,os
from PIL import Image,ImageFont,ImageDraw
here=Path(__file__).resolve().parent
sys.argv[1:]=[str(Path(a).resolve()) if a!="preview" else a for a in sys.argv[1:]]
os.chdir(here)
root=here.parents[1]
cfg=json.loads((root/'config/reel.config.json').read_text())
tracks=json.loads(Path('tracks.json').read_text())
fps=cfg['render']['fps']
W,H=cfg['render']['width'],cfg['render']['height']
c.setNumThreads(2)
paper=c.resize(c.imread(str(root/'assets/paper.png'),0),(W,H)).astype('float32')
paper=np.clip((paper-paper.mean())*3/max(1,paper.std()),-8,8)
Y,X=np.mgrid[:H//2,:W//2].astype('float32')*2
tone=c.resize((.04*Y-.000061*Y**2-.000052*(X-360)**2),(W,H))+paper
titles={}
for end,msg in [(1.12,'Every boat'),(2.55,'in our village'),(3.61,'was tied'),(5,'at the house shore.'),(6.37,"My father’s"),(7.53,'lay alone'),(9,'on the empty sand.')]:
 im=Image.new('RGBA',(W,100));dr=ImageDraw.Draw(im)
 font=ImageFont.truetype(str(root/'fonts/Lato-Black.ttf'),cfg['captions']['font_size_max'])
 dr.text((W//2,50),msg,font=font,anchor='mm',fill='#ffda3e',stroke_width=5,stroke_fill='#211625')
 titles[end]=np.asarray(im)
def frame(i):
 t=i/fps;h,x=tracks[i];h*=H
 sun=496 if t<5 else 568-164*x if t<9 else 420-193*(x-.83)
 z=Y-h;r=((X-sun)**2+(z+74)**2)**.5
 sky=np.clip(-z/360,0,1)
 light=np.exp(-r/142)*87+(r<48)*116
 bg=np.dstack([135+85*sky+light,185+28*sky+light*.83,255-136*sky+light*.3])
 for k in range(6):
  a=int(h-15-k*38)
  c.ellipse(bg,(int((k*381+t*2+sun)%1040-160),a),(95+k*6,3+k%3),-1,0,360,(175,215,255),-1)
 noise=c.resize(np.random.default_rng(7).normal(size=(148,26)).astype('float32'),(W//2,H//2),interpolation=c.INTER_CUBIC)
 wave=noise*1.21+np.sin(.037*(X-sun)+.09*z+t*2)+np.sin(.077*X+.18*z-t*2.1)
 fo=np.sin(124*np.log(np.maximum(z+22,1))+wave*1.85-3*t)
 glint=np.exp(-((X-sun+wave*27)/112)**2)*np.maximum(0,fo+.61)
 v=np.minimum(z/282,1)
 sea=np.dstack([130+38*v,98+75*v,55+23*v])+((fo*14+wave*6)[:,:,None])+glint[:,:,None]*[54,88,127]
 bg[z>0]=sea[z>0]
 for k in range(4):
  px=int(sun-350+33*t+k*47);py=int(h-121-33*np.sin(k*4+t*.5)-k*13)
  for j in (-1,1):
   c.polylines(bg,[np.int32([[px,py],[px+j*8,py-6],[px+j*16,py-4+5*np.sin(5*t+k)]])],False,(63,61,85),2,c.LINE_AA)
 bg=c.resize(c.GaussianBlur(np.uint8(bg.clip(0,255)),(5,5),.85),(W,H))
 raw=c.imread(f'frames/{i+1:04}.png',-1);a=raw[:,:,3]
 sea=c.inRange(raw,(158,178,0,0),(255,255,58,255))
 shore=int(np.percentile(np.where(sea)[0],99.8))
 color=raw[:,:,:3].copy()
 color[(a<125)|(sea>0)]=bg[(a<125)|(sea>0)]
 sand=c.inRange(raw,(77,146,194,255),(135,199,255,255))
 tide=shore+7*np.sin(.021*X[0]+t)+4*np.sin(.069*X[0]-t)+11*np.sin(2*t)+23
 dist=Y-tide
 mask=c.resize(np.where(abs(dist)<3,1.,np.where(dist<0,.54,0.)).astype('float32'),(W,H))*sand/255
 tint=c.resize(np.uint8(np.where((abs(dist)<4)[:,:,None],[211,246,255],[149,167,102])),(W,H))
 color=c.blendLinear(color,tint,1-mask,mask)
 color=c.add(color,c.merge([tone]*3),dtype=c.CV_8U)
 for end,txt in titles.items():
  if t<end:
   y=cfg['captions']['y']-50
   alpha=txt[:,:,3].astype('float32')/255
   color[y:y+100]=c.blendLinear(color[y:y+100],txt[:,:,2::-1],1-alpha,alpha)
   break
 return color
if 'preview' in sys.argv:
 out=c.VideoWriter('preview.mp4',c.VideoWriter_fourcc(*'mp4v'),1,(W,H))
 for f in [0,120,214,217,258,311]:out.write(frame(f))
 out.release()
else:
 e=cfg['export']
 proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',sys.argv[1],'-vf',f"scale={e['width']}:{e['height']}:flags={e['scale_filter']}",'-c:v','libx264','-crf','16','-preset','veryfast','-threads','5','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',sys.argv[2]],stdin=sp.PIPE)
 for i in range(len(tracks)):proc.stdin.write(frame(i))
 proc.stdin.close()
 sys.exit(proc.wait())
