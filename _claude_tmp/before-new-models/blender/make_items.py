"""Builds the models of items/*.py (lamps, furniture, mirrors, small ironwork).

  blender -b --factory-startup --python make_items.py -- [ids or category names ...] [--draft] [--no-render] [--out DIR] [--jobs N]
Writes wwwroot/models/<id>.glb (full), <id>.phone.glb (light) and <id>.json (sizes, description, cut list, drawing), scenes/<id>.blend, and the
list of these designs for the site: wwwroot/js/builder/items.js. With --draft only trial pictures and files in OUT.
--jobs N shares the work between N copies of Blender (67 designs with 8, pictures included: 3 minutes).
"""
import warnings; warnings.simplefilter('ignore')
import bpy, json, math, os, sys, time, traceback, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import make
from items import core
make.MATS.update({'wood': ((1, 1, 1), 0, .55), 'glass': ((1, 1, 1), 0, .05), 'mirror': ((1, 1, 1), 1, .03), 'shade': ((1, 1, 1), 0, .9), 'glow': ((1, 1, 1), 0, .5), 'stone': ((1, 1, 1), 0, .8), 'cloth': ((1, 1, 1), 0, 1), 'gloss': ((1, 1, 1), 0, .35), 'metal': ((1, 1, 1), 1, .32), 'mesh': ((1, 1, 1), .3, .6), 'edge': ((1, 1, 1), 0, .1), 'bottle': ((1, 1, 1), 0, .07), 'wicker': ((1, 1, 1), 0, .85)})
make.MATS.update({a + k: v for k, v in list(make.MATS.items()) for a in ('x-', 'p-')})      # x- = shown on request, p- = an example that is not part of the piece
OWN = [*core.OWN]

def material(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    c, m, r = make.MATS[n]; x = bpy.data.materials.new(n); x.use_nodes = True; t = x.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r
    n = n.removeprefix('x-').removeprefix('p-')
    if n in OWN:
        a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; t.links.new(a.outputs['Color'], b.inputs['Base Color'])
        if n in ('glow', 'shade'): t.links.new(a.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.5 if n == 'glow' else .25
        if n in ('glass', 'mesh'): b.inputs['Alpha'].default_value = .3 if n == 'glass' else .45; x.surface_render_method = 'BLENDED'; x.use_backface_culling = n == 'glass'
    return x
make.material = material

def render(path, objs, it, color, res=(760, 760)):
    from mathutils import Vector
    sc = bpy.context.scene; P = np.concatenate([np.array([v.co for v in list(o.data.vertices)[::5]]) for o in objs if it['opt'] or o.data.materials[0].name[:2] != 'x-']); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; m = float((hi - lo).max())
    az, el = (math.radians(v) for v in it['view']); d = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); right = np.array([math.cos(az), math.sin(az), 0]); up = np.cross(right, -d) * 1.0; up = np.cross(-d, right) * -1
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); cam.lens = 85; cam.sensor_width = 36; cam.clip_end = 500; Q = P - c; dist = m * 2.2; tf = 18 / 85
    for _ in range(6): z = dist - Q @ d; dist *= max(np.abs(Q @ right / z).max(), np.abs(Q @ up / z).max()) / tf * 1.06
    co.location = Vector(c + d * dist); co.rotation_euler = (Vector(c) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.93, .92, .9, 1); bg.inputs[1].default_value = .62
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 2.6; l.angle = .1; so = bpy.data.objects.new('sun', l); so.rotation_euler = (math.radians(48), math.radians(-22 if az < 0 else 22), 0); sc.collection.objects.link(so)
    def plane(loc, rot, c_): bpy.ops.mesh.primitive_plane_add(size=60, location=loc, rotation=rot); g = bpy.context.object; mt = bpy.data.materials.new('bg'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c_, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(mt); return g
    tmp = [co, so]
    if type(it['wall']) is tuple: tmp.append(plane((float(lo[0]) - .001, 0, 0), (0, math.pi / 2, 0), (.74, .7, .62)))
    elif it['wall'] is not None: tmp.append(plane((0, float(hi[1]) + .001, 0), (math.pi / 2, 0, 0), (.74, .7, .62)))
    elif it['hang'] is None: tmp.append(plane((0, 0, -.001), (0, 0, 0), (.72, .68, .6)))
    bpy.data.materials['steel'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*core.lin(color), 1)
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    for o in tmp: bpy.data.objects.remove(o)

def forge_it(it, phone):
    o = core.Obj(phone); it['f'](o); phone or core.welds(o); allp = np.concatenate([p[0] for q in o.k.parts.values() for p in q]); lo, hi = allp.min(0), allp.max(0); dy = 0
    if it['wall'] is not None: dy = (it['wall'][1] if type(it['wall']) is tuple else it['wall']) - (lo[1] + hi[1]) / 2
    elif it['hang'] is not None: dy = it['hang'] - lo[1]
    sh = np.array([0, dy, 0]); o.k.parts = {m: [(p[0] + sh, *p[1:]) for p in q] for m, q in o.k.parts.items()}; o.log = [(P + sh, *r) for P, *r in o.log]; o.cut = [P + sh for P in o.cut]; return o

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(D, 'preview'); os.makedirs(out, exist_ok=True); draft = '--draft' in argv; dest = out if draft else make.MODELS
    reg = core.load(); want = [a for a in argv if not a.startswith('--') and a != out and not a.isdigit()]; ids = [i for i, it in reg.items() if not want or i in want or it['cat'] in want]; bad = []
    HEX = {'9005': '#111214', '7016': '#383e42', '8017': '#45322e', '6005': '#0f4336', '7035': '#c5cac6', '9010': '#f0ece0'}   # as COLORS in js/builder/model.js
    for name in list(ids):      # an id that make.py already uses would overwrite that model
        if os.path.exists(f'{make.MODELS}/{name}.glb') and not os.path.exists(f'{make.MODELS}/{name}.json'): print('SKIPPED: the id is taken by another design:', name); ids.remove(name); bad.append(name)
    if '--jobs' in argv:      # several Blenders side by side; the list is written once, at the end
        import subprocess
        n = int(argv[argv.index('--jobs') + 1]); ids.sort(key=lambda i: -os.path.getsize(f'{make.MODELS}/{i}.glb') if os.path.exists(f'{make.MODELS}/{i}.glb') else 0); keep = [a for a in argv if a in ('--draft', '--no-render', '--both')] + ['--out', out, '--nolist']
        P = [subprocess.Popen([bpy.app.binary_path, '-b', '--factory-startup', '--python', os.path.abspath(__file__), '--', *ids[i::n], *keep], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') for i in range(min(n, len(ids)))]
        for p in P: t = p.communicate()[0]; print('\n'.join(l for l in t.splitlines() if l.startswith(('OK', 'FAILED', 'SKIPPED', 'Traceback', '  File', '    ')) or 'Error' in l), flush=True); bad += [t.split('FAILED ')[1].splitlines()[0]] if 'FAILED ' in t else ['a Blender stopped early'] if p.returncode else []
        ids = []
    for name in ids:
        t0 = time.time(); it = reg[name]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; made = {}
        try:
            for ph in (False, True):
                o = forge_it(it, ph); col = bpy.data.collections.new('phone' if ph else 'full'); sc.collection.children.link(col); made[ph] = make.objects(o.k, col); kb, tri = make.write_glb(f'{dest}/{name}{".phone" if ph else ""}.glb', made[ph])
                if not ph: sh = core.sheet(o, it); json.dump(sh, open(f'{dest}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); info = f'{kb} KB {tri} tri'
                else: info += f' | phone {kb} KB {tri} tri'
        except Exception: traceback.print_exc(); bad.append(name); continue
        if '--no-render' not in argv:
            material('steel')
            for ph in (False, True):
                if ph and '--both' not in argv: continue
                for q in (False, True):
                    for ob in made[q]: ob.hide_render = q != ph
                render(f'{out}/{name}{"_phone" if ph else ""}.jpg', made[ph], it, HEX.get(it['color'], '#222222'))
        if not draft and os.path.isdir(D + '/scenes'):
            for ob in made[True]: ob.hide_viewport = True
            bpy.context.preferences.filepaths.save_version = 0      # no .blend1 copies of files that are built again
            bpy.ops.wm.save_as_mainfile(filepath=f'{D}/scenes/{name}.blend', compress=True)
        print('OK', name, info, sh['size'], 'kg', sh['kg'], 's', round(time.time() - t0, 1), flush=True)
    if not draft and '--nolist' not in argv:   # the list for the site: every design that has all its files
        rows = []
        for i, it in reg.items():
            f = f'{make.MODELS}/{i}.json'
            if not os.path.exists(f): continue
            j = json.load(open(f, encoding='utf-8')); r = {'id': i, 'photo': it['photo'], 'tpl': 'item', 'cat': it['cat'], 'name': it['name'], 'color': it['color'], 'size': j['size'], 'kg': j['kg'], **({'opt': core.OPTS[it['opt']]} if it['opt'] else {}), **({'pair': 1} if it['pair'] else {})}; rows.append('  ' + json.dumps(r, ensure_ascii=False))
        open(os.path.join(D, '..', 'wwwroot', 'js', 'builder', 'items.js'), 'w', encoding='utf-8', newline='\n').write('// Lamps, furniture, mirrors and small ironwork with a 3D model. Written by blender/make_items.py from blender/items/*.py: do not edit by hand.\n// Sizes in mm (width, height, depth). Description, cut list and drawing of each one: /models/<id>.json\nexport const ITEMS = [\n' + ',\n'.join(rows) + '\n];\n')
    if bad: print('FAILED', bad)
