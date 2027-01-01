from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finish5 import paper,pressure,dx,dy,c,np
root=Path(__file__).resolve().parents[2]/'assets'
for name,data,scale,offset in [('paper',paper,14,128),('ink-pressure',pressure,255,0),('edge-x',dx,48,128),('edge-y',dy,48,128)]:
 assert c.imwrite(str(root/(name+'.png')),np.clip(data*scale+offset,0,255).astype('uint8'))

