from pathlib import Path
base=Path(__file__).resolve().parent
src=(base.parent/'film.py').read_text(encoding='utf-8-sig').replace('Sunday-Price.blend','Sunday-Price-V2.blend')
src=src.replace('def key(o):',"exec((base/'town.py').read_text(encoding='utf-8-sig'))\ndef key(o):")
src=src.replace('e=eyes[j];','''e=eyes[j]
  gaze=(1 if id=='hale' else -1 if id=='edith' else 1 if k in [6,7,8,24] else -.4)
  if k in [3,4,5,9,10,25]:gaze=-.63 if k==9 else .18
  if k>=26 and id=='hale':gaze=.39
  e.location.x=(j*2-1)*.108+.021*gaze+.004*sin(t*4.21)
  e.location.z=.042+.006*sin(t*2.5)-(.017 if k in [4,5,9,11,12] else 0)
  ''')
src=src.replace('if k in (0,23):','''if k==0:
  camera(90,-.28,2.07+.58*u,7.95-4.29*u,3.35*(1-u),6.6-6.26*u,34)
 elif k==23:''')
src=src.replace('s.frame_set(1)',"""s.frame_set(1)
for o in list(s.objects):
 if o.type not in ['MESH','CURVE','FONT']:continue
 if o.data==cube and not o.modifiers:
  m=o.modifiers.new('Soft seam','BEVEL');m.width=.036;m.segments=2
 if not o.data.materials:o.data.materials.append(None)
 matname='Resin '+''.join('%02x'%round(255*v**.4545) for v in o.color[:3])
 mat=b.data.materials.get(matname)
 if not mat:
  mat=b.data.materials.new(matname);mat.use_nodes=True;mat.diffuse_color=o.color
  n=mat.node_tree;bs=n.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=o.color
  bs.inputs['Coat Weight'].default_value=.28
  noise=n.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=39
  rem=n.nodes.new('ShaderNodeMapRange');rem.inputs['To Min'].default_value=.22;rem.inputs['To Max'].default_value=.42
  n.links.new(noise.outputs['Fac'],rem.inputs[0]);n.links.new(rem.outputs[0],bs.inputs['Roughness'])
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat
sun=b.data.lights.new('Honey','SUN');sun.energy=2.6;sun.color=(1,.72,.44);sun.angle=.15
obj('Golden hour',(0,0,8),data=sun).rotation_euler=(.86,-.67,-.31)
s.world=b.data.worlds.new('Sky');s.world.color=(.46,.54,.73)
s.render.engine='CYCLES';s.cycles.samples=8
""")
exec(compile(src,'film.py','exec'))
exec((base/'export.py').read_text(encoding='utf-8-sig'))
