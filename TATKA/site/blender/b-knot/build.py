# The b-knot bed for the site: the steel frame of bed.py with the bedding saved in bed_full.blend -> wwwroot/models/b-knot.glb
#   blender -b --factory-startup --python b-knot/build.py [-- out.glb]
import bpy, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D)); import glb, make
out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(make.MODELS, 'b-knot.glb')
try: exec(compile(open(D + '/bed.py', encoding='utf-8').read(), 'bed.py', 'exec'), {'__file__': D + '/bed.py', '__name__': 'bed', 'ONLY_STEEL': 1})
except SystemExit: pass
soft = ['cover', 'mattress', 'pillow0', 'pillow1']
with bpy.data.libraries.load(D + '/bed_full.blend') as (a, b): b.objects = [n for n in a.objects if n in soft]
for o in b.objects: bpy.context.scene.collection.objects.link(o); o.name != 'cover' and o.modifiers.new('fine', 'SUBSURF')      # the cover is fine enough
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = make.parts_of([bpy.data.objects['steel']])
for o in b.objects:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); n = o.data.materials[0].name.split('.')[0]
    x = bpy.data.objects.new(o.name + '_fine', me); x.matrix_world = o.matrix_world; me.materials.clear(); me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)); [parts.setdefault(n, []).extend(q) for q in make.parts_of([x]).values()]
env = json.load(open(os.path.dirname(D) + '/shapes/b-knot.json', encoding='utf-8'))['env']
print('OK b-knot %d KB %d tri' % glb.finish(out, parts, env, make.MATS)[:2])
