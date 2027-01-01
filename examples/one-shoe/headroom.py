"""Blender callback and standalone report reader."""
def inspect_heads(scene,*args):
 from mathutils import Matrix
 def matrix(o):return Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
 view=matrix(cam).inverted()
 def project(local):
  x,y,z=view @ pose @ V(local)
  k=camdata.lens/camdata.sensor_height/max(.001,-z)
  return V((.5+x*k*cfg['render'][1]/cfg['render'][0],.5+y*k,-z))
 shot,phase,_=timing(scene.frame_current-1)
 if shot in (3,4,7,17,18,31,32):return  # Intentional object inserts
 for who in actors:
  if who.location.z<0:continue
  face=info[who][2].children[0]
  pose=matrix(who) @ matrix(info[who][2]) @ matrix(face)
  pt=project((0,0,.354))
  base=project((0,-.1,-.235))
  if pt.z<0 or pt.y<0 or base.y>1.1 or not -.07<pt.x<1.07:continue
  if pt.y>1-cfg['head_margin'] or pt.x<.09 or pt.x>.91:
   print('HEADROOM',shot,scene.frame_current,who.name,round(pt.x,3),round(1-pt.y,3),flush=True)
if __name__=='__main__' and 'b' not in globals():
 import sys,collections
 from pathlib import Path
 groups=collections.defaultdict(list)
 for line in Path(sys.argv[1]).read_text(errors='replace').splitlines():
  if line.startswith('HEADROOM '):
   _,shot,f,actor,x,y=line.split()
   groups[shot,actor].append((int(f),float(x),float(y)))
 for key,rows in groups.items():print(*key,'frames',rows[0][0],rows[-1][0],'minimum space above',min(row[2] for row in rows))
 print('Flagged shot/actor pairs',len(groups))
