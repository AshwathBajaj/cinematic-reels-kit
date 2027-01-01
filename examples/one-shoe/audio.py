"""Mix aligned, licensed stems. Measure the encoded deliverable with --check."""
from pathlib import Path
import subprocess as sp,sys,os,json,shutil
os.chdir(Path(__file__).parent)
cfg=json.load(open('config.json'))
ff=os.getenv('FFMPEG') or shutil.which('ffmpeg') or 'ffmpeg'
def run(*args):
 r=sp.run([ff,'-hide_banner','-nostats','-y',*args],stderr=sp.PIPE,text=True)
 if r.returncode:raise SystemExit(r.stderr[-1800:])
 return r.stderr
base=f"loudnorm=I={cfg['lufs']}:TP={cfg['true_peak']}:LRA=10"
def measure(file):
 line=run('-i',file,'-vn','-af',base+':print_format=json','-f','null','-')
 return json.loads(line[line.rfind('{'):line.rfind('}')+1])
if '--check' in sys.argv:
 a=measure(sys.argv[-1]);print(a)
 if abs(float(a['input_i'])-cfg['lufs'])>.55 or float(a['input_tp'])>-1:raise SystemExit('Audio exceeds delivery limits')
else:
 inputs=[];tracks=[]
 for stem in ['voice','score','effects']:
  if Path(stem+'.wav').exists():
   inputs.extend(['-i',stem+'.wav']);tracks.append(stem)
 if 'voice' not in tracks:raise SystemExit('Provide a voice.wav stem aligned to script.json first.')
 dur=str(cfg['duration'])
 run(*inputs,'-filter_complex',f'amix=inputs={len(tracks)}:normalize=0:duration=longest,apad,atrim=duration={dur}','-ac','2','-ar','48000','-c:a','pcm_f32le','premix.wav')
 m=measure('premix.wav')
 opts=':'.join(f'{k}={m[v]}' for k,v in [('measured_I','input_i'),('measured_TP','input_tp'),('measured_LRA','input_lra'),('measured_thresh','input_thresh'),('offset','target_offset')])
 run('-i','premix.wav','-af',base+':linear=true:'+opts,'-ar','48000','-c:a','pcm_s24le','mix.wav')
 print(measure('mix.wav'))
