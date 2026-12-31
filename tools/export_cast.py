from pathlib import Path
import bpy as b
root=Path(__file__).resolve().parents[1]
for group in b.data.collections:
 if not group.name.startswith('Cast - '):continue
 name=group.name[7:]
 actor=b.data.objects[name]
 actor.parent=None
 actor.location=(0,0,0)
 actor.rotation_euler=(0,0,0)
 b.data.libraries.write(str(root/'assets'/(name.replace(' ','_')+'.blend')),{group},fake_user=True,compress=True)
