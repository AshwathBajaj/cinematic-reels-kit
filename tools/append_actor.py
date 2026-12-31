"""Append one actor with its own animation. Call inside Blender."""
from pathlib import Path
import bpy as b
def append_actor(name,location=(0,0,0)):
 file=Path(__file__).resolve().parents[1]/'assets'/(name.replace(' ','_')+'.blend')
 with b.data.libraries.load(str(file),link=False) as (src,dst):
  dst.collections=['Cast - '+name]
 group=dst.collections[0]
 b.context.scene.collection.children.link(group)
 root=next(x for x in group.objects if x.parent is None)
 root.location=location
 return root
if __name__=='__main__':
 import sys
 name=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Mother'
 append_actor(name)
