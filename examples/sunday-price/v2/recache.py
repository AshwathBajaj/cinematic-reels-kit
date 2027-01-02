"""Export edits to the supplied Blender scene without rerunning the scene builder."""
from pathlib import Path
import bpy as b
base=Path(__file__).resolve().parent
s=b.context.scene
cam=s.camera
home,door,shop,night,kitchen,booth,board,town=[s.objects[k] for k in ('home','door','shop','night','gold','booth','board','Market square')]
cube=b.data.meshes['Cube']
sphere=b.data.meshes['Sphere']
mouths_found=[o for o in s.objects if o.type=='CURVE' and o.parent and o.parent.name.startswith('Face ') and o.data.animation_data]
assert len(mouths_found)==6, 'Expected six animated mouth curves'
N,H,E,C,Y,F=[[None]*5+[o] for o in mouths_found]
exec((base/'export.py').read_text(encoding='utf-8-sig'))
