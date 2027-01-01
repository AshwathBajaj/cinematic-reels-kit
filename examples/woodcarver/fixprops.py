import bpy as b
from pathlib import Path
for name,h in [('Gouge',.099),('The key',.104)]:
 o=b.data.objects[name]
 for f,z in [(784,0),(785,h),(985,h),(986,0)]:
  o.delta_location.z=z;o.keyframe_insert(data_path='delta_location',frame=f)
b.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('The-Lesson-Final.blend')))
