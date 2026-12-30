# The light version of the b-knot bed for phones: thins out bed_full.blend and writes wwwroot/models/b-knot.phone.glb
#   blender -b --factory-startup --python b-knot/phone.py [-- out.glb]
import bpy, os, sys, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D))
out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(D, '..', '..', 'wwwroot', 'models', 'b-knot.phone.glb')
from make import write_glb
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, 'bed_full.blend')); light = []
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = {'steel': .16, 'cover': .10, 'mattress': .5}.get(o.name, .16)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(o.data.materials[0])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(75 if o.name == 'steel' else 60)); n = bpy.data.objects.new(o.name + '_phone', me); bpy.context.scene.collection.objects.link(n); light.append(n)
bpy.context.view_layer.update(); print('b-knot phone KB %d triangles %d' % write_glb(out, light))
