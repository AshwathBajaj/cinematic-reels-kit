import bpy as b,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from append_actor import append_actor
b.ops.wm.read_factory_settings(use_empty=True)
for i,name in enumerate(('Mother','Sister','Paddler','Younger brother')):
 root=append_actor(name,(i*2,0,0))
 hands=[o for o in root.children if o.name.startswith('Wrist')]
 assert len(hands)==2 and all(h.animation_data for h in hands)
 assert any(o.name.startswith('Face rig') for o in root.children)
 for f in (1,120,204,240):b.context.scene.frame_set(f)
 print(name,len(root.children_recursive),'parts',flush=True)
assert not any(o.name in ('Kayak','Paddleboard') for o in b.data.objects)
from motion import retime_actor
actor=b.data.objects['Mother']
hand=next(o for o in actor.children if o.name.startswith('Wrist'))
b.context.scene.frame_set(205);q=hand.location.copy()
assert retime_actor(actor,11,479)>6
b.context.scene.frame_set(419)
assert (hand.location-q).length<.001
print('Retime OK')
