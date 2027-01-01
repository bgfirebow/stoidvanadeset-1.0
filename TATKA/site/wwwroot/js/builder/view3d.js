import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { COLORS } from './model.js';

const MM = 0.001; // model is in mm, scene in metres

/** A phone (or a window as narrow as one): the same models, only the picture of the shadows is smaller. */
const isPhone = () => innerWidth < 600 || (navigator.maxTouchPoints > 0 && Math.min(screen.width, screen.height) < 600);

// Models made in Blender (wwwroot/models/<id>.glb), the same for computers and phones; metres, same axes and origin as build().
// Each file is fetched once per page.
const glbs = new Map(), loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const loadGlb = id => {
  if (!glbs.has(id)) glbs.set(id, loader.loadAsync(new URL(`../../models/${id}.glb`, import.meta.url).href)
    .then(g => g.scene, e => { glbs.delete(id); throw e; }));
  return glbs.get(id);
};

// everything on a bed that is not its metal frame; shown only when the visitor asks for it
const BEDDING = new Set(['mattress', 'linen', 'pillow', 'slats', 'upholstery']);
// the same for lamps, furniture and small ironwork: loose cushions, bottles, firewood … have material names that begin with this
const EXTRA = 'x-';
/** Is there anything in the file that can be switched on? */
export const hasExtras = glb => { let any = false; glb.traverse(m => { any ||= !!m.material?.name?.startsWith(EXTRA); }); return any; };
// an example that is always shown but is not part of the piece: the board on a pair of shelf brackets
const SAMPLE = 'p-';
// the soft shadow of the piece on the floor or wall it touches, worked out in Blender
const CONTACT = 'contact';

// ---- surfaces: hammer marks, wood grain, weave ----
// Worked out per pixel from the place on the object (metres), so the files stay small.
const NOISE = `
varying vec3 vAt;
float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
// shallow dents of a hammer, about a cell wide
float dents(vec3 p) { vec3 i = floor(p), f = fract(p); float d = 1.;
  for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
    vec3 g = vec3(x, y, z), o = vec3(h31(i + g), h31(i + g + 17.), h31(i + g + 41.)); d = min(d, dot(g + o - f, g + o - f)); }
  return min(d, .6); }
float seen(float size) { return 1. - smoothstep(.25, .8, length(fwidth(vAt)) / size); }   // fades out what is finer than a pixel
`;
// height in metres at a point p; tone = change of the colour there
const SURFACE = {
  steel: `float height(vec3 p) { return uTex * (.00085 * dents(p / .011) * seen(.011) + .00035 * vnoise(p / .0045) * seen(.0045)) + .00005 * vnoise(p / .0011) * seen(.0011); }
    vec3 tone(vec3 p) { return vec3(1. + uTex * .28 * (dents(p / .011) - .22) * seen(.008)); }`,
  // steel whose raised places are rubbed bright and whose hollows stay dark: uRub = the colour that shows through, uWear = how much of it
  patina: `uniform vec3 uRub; uniform float uWear;
    float height(vec3 p) { return uTex * (.00085 * dents(p / .011) * seen(.011) + .00035 * vnoise(p / .0045) * seen(.0045)) + .00005 * vnoise(p / .0011) * seen(.0011); }
    vec3 tone(vec3 p) { return vec3(1.); }
    float bend(vec3 n) { vec3 a = dFdx(-vViewPosition), b = dFdy(-vViewPosition); return dot(dFdx(n), a) / max(dot(a, a), 1e-9) + dot(dFdy(n), b) / max(dot(b, b), 1e-9); }   // 1/m; > 0 on ridges, < 0 in hollows
    float rubbed(vec3 p, vec3 n) {
      float c = clamp(bend(n), -900., 900.), up = (vec4(n, 0.) * viewMatrix).y;
      float r = .20 + .40 * (vnoise(p / .0019) - .5) * seen(.0019) + .22 * (vnoise(vec3(p.x, p.y * .6, p.z) / .008) - .5) * seen(.008) + .26 * up + .60 * smoothstep(140., 700., c) - .34 * smoothstep(15., 220., -c);
      return mix(smoothstep(.02, 1., r), 1., .75 * smoothstep(.6, 1., uWear)); }`,
  // the glass of a bottle: a hard shine, and light that comes through where it is looked at squarely
  bottle: `float height(vec3 p) { return 0.; }
    vec3 tone(vec3 p) { return vec3(.42); }`,
  // rows of cane woven around upright stakes
  wicker: `vec2 cane(vec3 p) { vec3 n = normalize(cross(dFdx(p), dFdy(p))), t = normalize(vec3(n.z, 0., -n.x) + 1e-5); return vec2(dot(p, t) / .0125, p.y / .0056); }
    float strand(vec2 q) { float row = floor(q.y), over = .5 + .5 * cos(3.14159 * (q.x + row)); return sqrt(max(0., 1. - pow(2. * fract(q.y) - 1., 2.))) * (.35 + .65 * over); }
    float height(vec3 p) { return .0022 * strand(cane(p)) * seen(.0045); }
    vec3 tone(vec3 p) { vec2 q = cane(p); return vec3(mix(.86, .42 + .70 * strand(q), seen(.004))) * (.86 + .28 * h31(vec3(floor(q.y), floor(q.x * .5 + .5 * floor(q.y)), 3.))); }`,
  wood: `vec3 lay(vec3 p) { return uAxis > 1.5 ? p.zyx : uAxis > .5 ? p.yxz : p; }
    float grain(vec3 q) { float r = q.y * 1.7 + q.z + .022 * vnoise(vec3(q.x * 3.2, q.yz * 16.)) + .006 * vnoise(vec3(q.x * 9., q.yz * 60.)); return .5 + .5 * sin(r * 520.); }
    float pores(vec3 q) { return vnoise(vec3(q.x * 45., q.yz * 1500.)); }
    float height(vec3 p) { vec3 q = lay(p); return .00010 * grain(q) * seen(.006) + .00016 * pores(q) * seen(.0009); }
    vec3 tone(vec3 p) { vec3 q = lay(p); float g = mix(.5, grain(q), seen(.005)), k = smoothstep(.62, .95, pores(q)) * seen(.0008);
      return mix(vec3(1.12, 1.10, 1.06), vec3(.70, .62, .54), g * .62) * (1. - .35 * k) * (.90 + .22 * vnoise(vec3(q.x * 2.3, q.yz * 14.))); }`,
  cloth: `float weave(vec3 p) { vec3 q = p * 2100.; return (sin(q.x) * sin(q.y + q.z) + .5 * sin(q.y * .5 + 1.) * sin(q.z * .5)) * .5; }
    float height(vec3 p) { return .00022 * weave(p) * seen(.003) + .0009 * vnoise(p / .03); }
    vec3 tone(vec3 p) { return vec3(1. + .16 * weave(p) * seen(.003) + .10 * (vnoise(p / .011) - .5)); }`,
  stone: `float height(vec3 p) { return .0004 * vnoise(p / .004) * seen(.004) + .0009 * vnoise(p / .016); }
    vec3 tone(vec3 p) { return vec3(.90 + .20 * vnoise(p / .02) + .12 * (vnoise(p / .003) - .5) * seen(.003)); }`,
  mesh: `float wire(float x) { float f = fwidth(x) / .0042, d = abs(fract(x / .0042) - .5); return mix(1. - smoothstep(.10 - f, .10 + f, d), .20, smoothstep(.35, .9, f)); }
    float wires(vec3 p) { vec3 n = normalize(cross(dFdx(p), dFdy(p))), t = normalize(vec3(n.z, 0., -n.x) + 1e-5); return 1. - (1. - wire(p.y)) * (1. - wire(dot(p, t))); }
    float height(vec3 p) { return 0.; }
    vec3 tone(vec3 p) { return vec3(1.); }`,
  shade: `float height(vec3 p) { return .00012 * sin(p.y * 2400.) * seen(.0026); }
    vec3 tone(vec3 p) { return vec3(.95 + .10 * vnoise(vec3(p.x * 900., p.y * 60., p.z * 900.)) * seen(.0012) + .06 * vnoise(p / .025)); }`,
};
/** Joints, creases and undersides get less light: _occ (0 open … 1 closed) comes with the model, see blender/glb.py. Without it nothing changes. */
function shaded(sh) {
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float _occ;\nvarying float vOcc;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOcc = _occ;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vOcc;')
    .replace('#include <aomap_fragment>', `#include <aomap_fragment>
      { float open = 1. - clamp(vOcc, 0., 1.), sun = mix(1., open, .55);
        reflectedLight.indirectDiffuse *= open; reflectedLight.indirectSpecular *= open * open; reflectedLight.directDiffuse *= sun; reflectedLight.directSpecular *= sun; }`);
}
/** A material without a surface of its own. */
function plain(mat) { mat.onBeforeCompile = shaded; mat.customProgramCacheKey = () => 'shaded'; return mat; }
/** A lit bulb: white in the middle, warmer towards the edge, with the shine of its glass. */
function bulb(mat) {
  mat.onBeforeCompile = sh => { shaded(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', `
    { float f = abs(dot(normal, normalize(vViewPosition))); totalEmissiveRadiance *= mix(vColor.rgb * vec3(.95, .74, .46), mix(vColor.rgb, vec3(1.), .75) * 1.08, smoothstep(.12, .85, f)); }`); };
  mat.customProgramCacheKey = () => 'bulb'; return mat;
}
/** Clear glass: seen through from the front, a reflection when looked at along its surface (that is what makes a table top visible). */
function pane(mat) {
  mat.onBeforeCompile = sh => { shaded(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
    { float f = 1. - abs(dot(normal, normalize(vViewPosition))); diffuseColor.a = mix(diffuseColor.a, .78, f * f * f); }
    #include <opaque_fragment>`); };
  mat.customProgramCacheKey = () => 'pane'; return mat;
}
/** Gives a material one of these surfaces. tex: 0 smooth … 1 heavily hammered; axis: 0 x, 1 y, 2 z = the direction of the wood. */
function surface(mat, kind, { tex = .45, axis = 0, rub = null } = {}) {
  mat.onBeforeCompile = sh => {
    shaded(sh);
    sh.uniforms.uTex = { value: tex }; sh.uniforms.uAxis = { value: axis };
    if (rub) { sh.uniforms.uRub = { value: new THREE.Color(rub[0]) }; sh.uniforms.uWear = { value: rub[1] }; }
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uTex, uAxis;${NOISE}${SURFACE[kind]}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= tone(vAt);' + (kind === 'mesh' ? 'diffuseColor.a = wires(vAt);' : kind === 'patina' ? 'float bare = rubbed(vAt, normalize(vNormal)), shine = bare * uWear; diffuseColor.rgb = mix(diffuseColor.rgb * mix(1., .62 + .8 * bare, uWear), uRub, shine);' : ''))
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>' + (kind === 'patina' ? '\nmetalnessFactor = mix(metalnessFactor, .62, shine); roughnessFactor = mix(roughnessFactor + .06, .38, shine);' : ''))
      .replace('#include <emissivemap_fragment>', kind === 'shade' ? `totalEmissiveRadiance *= diffuseColor.rgb;   // glows in its own colour, strongest in front of the bulb (worked out in Blender: lamplight in items/core.py)
        #ifdef USE_COLOR
          totalEmissiveRadiance *= .35 + 3.2 * pow(max(vColor.r, max(vColor.g, vColor.b)), 3.);
        #endif`
        : kind === 'bottle' ? 'totalEmissiveRadiance += diffuseColor.rgb * (.05 + .5 * pow(abs(dot(normal, normalize(vViewPosition))), 2.));' : '#include <emissivemap_fragment>')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { vec3 px = dFdx(vAt), py = dFdy(vAt), sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); float h = height(vAt), hx = height(vAt + px) - h, hy = height(vAt + py) - h;
          vec3 r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1) * faceDirection;
          vec3 g = sign(det) * (hx * r1 + hy * r2); normal = normalize(abs(det) * normal - g); }`);
  };
  mat.customProgramCacheKey = () => 'surface-' + kind;
  return mat;
}

export class View3D {
  constructor(host) {
    this.host = host;
    this.renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    this.sharp = Math.min(devicePixelRatio, 2); this.renderer.setPixelRatio(this.sharp);
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.shadowMap.autoUpdate = false;   // nothing moves but the camera: the shadows are drawn once per model (see redraw)
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    host.append(this.renderer.domElement);

    this.labels = new CSS2DRenderer();
    Object.assign(this.labels.domElement.style, { position: 'absolute', inset: '0', pointerEvents: 'none' });
    host.append(this.labels.domElement);

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color('#dfe4e8');
    this.scene.fog = new THREE.Fog('#dfe4e8', 30, 90);
    this.camera = new THREE.PerspectiveCamera(38, 1, 0.05, 300);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.maxPolarAngle = Math.PI * 0.495;
    this.controls.minDistance = 0.8; this.controls.maxDistance = 40;

    this.scene.add(new THREE.HemisphereLight('#ffffff', '#9a8f7c', 1.4));
    const sun = this.sun = new THREE.DirectionalLight('#fff6e8', 2.6);
    sun.castShadow = true;
    sun.shadow.mapSize.setScalar(isPhone() ? 2048 : 4096);
    sun.shadow.bias = -0.0004;
    this.scene.add(sun, sun.target);
    this.fill = new THREE.DirectionalLight('#eaf0ff', 0);   // a soft light from the other side, for the detailed models
    this.scene.add(this.fill, this.fill.target);

    // something for the metal to reflect
    const pm = new THREE.PMREMGenerator(this.renderer), rs = new RoomEnvironment();
    this.env = pm.fromScene(rs, .04);
    pm.dispose(); rs.dispose();

    this.ground = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ color: '#8d9a6c', roughness: 1 }));
    this.ground.rotation.x = -Math.PI / 2; this.ground.receiveShadow = true; this.ground.renderOrder = -2;
    this.scene.add(this.ground);

    this.group = new THREE.Group();
    this.scene.add(this.group);
    this.box = new THREE.BoxGeometry(1, 1, 1);
    this.cyl = new THREE.CylinderGeometry(0.5, 0.5, 1, 18);
    this.coneG = new THREE.ConeGeometry(1, 1, 4);
    this.ballG = new THREE.SphereGeometry(1, 14, 10);
    this.discG = new THREE.CylinderGeometry(1, 1, 1, 24).rotateX(Math.PI / 2);   // axis along z
    // a square bar twisted one full turn along its length (x axis), for forged twisted bars
    this.twistG = new THREE.BoxGeometry(1, 1, 1, 16, 1, 1);
    { const a = this.twistG.attributes.position, v = new THREE.Vector3();
      for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); const th = (v.x + .5) * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
        a.setXYZ(i, v.x, v.y * c - v.z * s, v.y * s + v.z * c); }
      this.twistG.computeVertexNormals(); }
    this.shared = [this.box, this.cyl, this.coneG, this.ballG, this.discG, this.twistG];
    const own = o => plain(new THREE.MeshStandardMaterial({ vertexColors: true, ...o })), envMap = this.env.texture;   // the model carries the colours itself
    this.envMats = {
      wall: new THREE.MeshStandardMaterial({ color: '#c9c0b0', roughness: .95 }),
      pillar: new THREE.MeshStandardMaterial({ color: '#b9a58c', roughness: .95 }),
      cap: new THREE.MeshStandardMaterial({ color: '#d8d2c6', roughness: .9 }),
      slab: new THREE.MeshStandardMaterial({ color: '#b4afa6', roughness: .95 }),
      facade: new THREE.MeshStandardMaterial({ color: '#e9e1d2', roughness: 1 }),
      coping: new THREE.MeshStandardMaterial({ color: '#d8d2c6', roughness: .9 }),
      track: new THREE.MeshStandardMaterial({ color: '#8f8f8f', roughness: .7 }),
      // bedroom
      roomwall: new THREE.MeshStandardMaterial({ color: '#efe8dc', roughness: 1 }),
      mattress: plain(new THREE.MeshStandardMaterial({ color: '#f3f1ec', roughness: 1 })),
      linen: plain(new THREE.MeshStandardMaterial({ color: '#e4dccd', roughness: 1 })),
      pillow: plain(new THREE.MeshStandardMaterial({ color: '#fbfaf6', roughness: 1 })),
      slats: plain(new THREE.MeshStandardMaterial({ color: '#b08a5c', roughness: .9 })),
      upholstery: plain(new THREE.MeshStandardMaterial({ color: '#3b3a3c', roughness: 1 })),
      // walls, pillars and slabs of the Blender models, and stone tops
      stone: own({ roughness: .95 }),
      // the other materials of lamps, furniture and small ironwork
      wood: own({ roughness: .7 }),
      cloth: own({ roughness: 1 }),
      gloss: own({ roughness: .35, envMap, envMapIntensity: .5 }),
      metal: own({ metalness: .8, roughness: .32, envMap, envMapIntensity: .9 }),
      copper: own({ metalness: 1, roughness: .2, envMap, envMapIntensity: 1.5 }),   // see copperRoom
      mirror: own({ metalness: 1, roughness: .04, envMap, envMapIntensity: 1 }),   // see studioRoom
      bottle: own({ roughness: .06, metalness: 0, envMap, envMapIntensity: .75 }),
      wicker: own({ roughness: .85 }),
      glass: pane(own({ color: '#93bfb8', transparent: true, opacity: .2, depthWrite: false, roughness: .05, envMap, envMapIntensity: .95 })),
      edge: own({ transparent: true, opacity: .75, roughness: .15, envMap, envMapIntensity: 1 }),   // the ground edge of a glass top
      mesh: own({ transparent: true, opacity: .2, depthWrite: false, roughness: 1 }),
      shade: own({ emissive: '#ffe2ab', emissiveIntensity: .28, roughness: .95 }),
      glow: bulb(own({ color: '#000', emissive: '#fff', toneMapped: false, roughness: .18, envMap, envMapIntensity: .35 })),
      // painted straight after the wall and floor and before the piece itself (renderOrder), so it can never cover a flat mirror or plate
      contact: new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.CustomBlending, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
    };
    this.first = true;

    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(host);
    this.resize();
    this.alive = true;
    // a picture is drawn only when something has changed, so a model that is just being looked at costs a phone no battery
    this.turned = -1e4; this.controls.addEventListener('change', () => { this.frames = 2; this.turned = performance.now(); });
    this.renderer.domElement.addEventListener('webglcontextrestored', () => this.redraw());
    this.redraw();
    // The models are the same everywhere, so a slow phone gets help another way: if pictures come slower than 25 a second while the model
    // is being turned, fewer pixels are drawn until it stands still again. At rest the picture is always the sharp one.
    let light = this.sharp, last = 0, slow = 0;
    const loop = now => {
      if (!this.alive) return;
      this.controls.update();
      const moving = now - this.turned < 150, ratio = this.renderer.getPixelRatio();
      if (!moving && ratio < this.sharp) this.frames = Math.max(this.frames, 1);
      if (this.frames > 0) {
        this.frames--;
        if (moving && last && now - last < 2000) { slow = now - last > 40 ? slow + 1 : Math.max(0, slow - 1); if (slow > 5) { light = Math.max(.75, light * .75); slow = 0; } }
        const want = moving ? light : this.sharp; if (want !== ratio) this.renderer.setPixelRatio(want);
        this.renderer.render(this.scene, this.camera); this.labels.render(this.scene, this.camera); last = now;
      } else last = 0;
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  /** The scene is not what it was: new shadows and a new picture. */
  redraw() { this.renderer.shadowMap.needsUpdate = true; this.frames = 3; }

  /** A painted room for shiny parts to reflect. shade(height -1..1, direction, c) sets the colour c of each spot. */
  room(shade) {
    const pm = new THREE.PMREMGenerator(this.renderer), room = new THREE.Scene(), g = new THREE.SphereGeometry(5, 48, 32), col = [], c = new THREE.Color(), a = g.attributes.position;
    for (let i = 0; i < a.count; i++) { shade(a.getY(i) / 5, Math.atan2(a.getX(i), a.getZ(i)), c); col.push(c.r, c.g, c.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const wall = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })); room.add(wall);
    const env = pm.fromScene(room, .015); g.dispose(); wall.material.dispose(); pm.dispose(); return env;
  }
  /** What a mirror shows: a light room with a window, a darker floor. Made for the first model that has a mirror. */
  studioRoom() {
    if (this.studio) return;
    const wall = new THREE.Color('#d3d8da'), light = new THREE.Color('#f7f7f4');
    this.studio = this.room((y, th, c) => { const up = Math.max(0, Math.min(1, (y + .45) / .5)); c.set('#aaa195').lerp(wall, up).lerp(light, Math.max(0, Math.min(1, .45 + y * .9 + .35 * Math.sin(th * 2 + 1.1 + y * 2.4))) * (.3 + .7 * up)); });
    this.envMats.mirror.envMap = this.studio.texture; this.envMats.mirror.needsUpdate = true;
  }
  /** What polished copper shows: tall soft windows all round over a dark floor, so that even a flat sheet gets streaks of light. */
  copperRoom() {
    if (this.forge) return;
    const light = new THREE.Color('#ffffff');
    this.forge = this.room((y, th, c) => { const up = Math.max(0, Math.min(1, (y + .5) / .6)), win = (.5 + .5 * Math.sin(th * 7 + .6 + Math.sin(th * 2) * .9)) ** 1.6; c.set('#6b5548').lerp(light, (.24 + .76 * win) * (.5 + .5 * up)); });
    this.envMats.copper.envMap = this.forge.texture; this.envMats.copper.needsUpdate = true;
  }

  /** Stops rendering and frees the GPU (used when a 3D preview is toggled off or closed). */
  dispose() {
    this.alive = false;
    this.ro.disconnect();
    this.controls.dispose();
    this.scene.traverse(o => { o.geometry?.dispose?.(); if (o.material && !Array.isArray(o.material)) o.material.dispose?.(); });
    Object.values(this.envMats).forEach(m => m.dispose());
    this.env.dispose(); this.studio?.dispose(); this.forge?.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss?.();
    this.renderer.domElement.remove();
    this.labels.domElement.remove();
  }

  resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h); this.labels.setSize(w, h);
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    this.frames = 3;
  }

  steel(finish, color) {
    const hex = COLORS[color]?.[0] || '#222', envMap = this.env.texture;
    if (finish === 'none') return new THREE.MeshStandardMaterial({ color: '#4a4a4c', metalness: .75, roughness: .5, envMap, envMapIntensity: .5 });
    if (finish === 'galv') return new THREE.MeshStandardMaterial({ color: '#b6bcc0', metalness: .85, roughness: .38, envMap, envMapIntensity: .6 });
    return new THREE.MeshStandardMaterial({ color: hex, metalness: .35, roughness: .5, envMap, envMapIntensity: .35 });
  }

  /** The same material with a visible surface; a board's grain runs along its length. */
  finish(part, mesh, model) {
    const m = this.envMats[part].clone();
    if (part === 'wood') { const s = new THREE.Box3().setFromObject(mesh).getSize(new THREE.Vector3()).toArray(); return surface(m, 'wood', { axis: s.indexOf(Math.max(...s)) }); }
    if (part === 'shade') { m.color.set('#8f8f8f'); m.emissive.set('#ffffff'); m.emissiveIntensity = 2.7; }
    return surface(m, part, { tex: model.tex });
  }

  /**
   * Rebuilds the scene from a model produced by build().
   * glb: the same object made in Blender (from loadGlb), with the masonry or bedding around it; it is shown instead of the generated
   * shapes. Its materials are told apart by name: steel takes the chosen colour, bronze is the patina of the castings, the rest is `envMats`.
   * extras: a bed is shown as a bare metal frame, a wine rack without bottles … unless this is true.
   */
  show(model, params, tpl, glb, extras = false) {
    const item = tpl === 'item';
    for (const c of [...this.group.children]) { if (!this.shared.includes(c.geometry)) c.geometry?.dispose(); c.material?.dispose?.(); this.group.remove(c); }
    (this.glbMats || []).forEach(m => m.dispose()); this.glbMats = [];
    const steel = this.steel(params.finish, params.color);
    const rub = item && model.rub;
    if (rub) { rub[0] ||= '#' + steel.color.clone().lerp(new THREE.Color('#d9d2c6'), .3).getHexString(); steel.color.multiplyScalar(rub[2] ?? 1); }   // another paint is only rubbed lighter
    surface(steel, rub ? 'patina' : 'steel', { tex: model.tex ?? .4, rub }); steel.envMapIntensity = rub ? 1 : .75; steel.roughness = .46;
    // rosettes and panel fields are picked out in bronze patina, as on the shop's own work
    const bronze = plain(new THREE.MeshStandardMaterial({ color: params.site?.bronze || '#b06a44', metalness: .7, roughness: .4, envMap: this.env.texture, envMapIntensity: .9 }));
    let glbBox = null, bareBox = null;
    if (glb) {
      const root = glb.clone(), own = {};   // shares the geometry with the loaded file
      const tint = part => {   // a design's own bedding or upholstery colour
        const color = model.env.find(e => e.type === part && e.color)?.color || params.site?.[part];
        return color ? own[part] ||= plain(Object.assign(this.envMats[part].clone(), { color: new THREE.Color(color) })) : this.envMats[part];
      };
      root.traverse(m => {
        if (!m.isMesh) return;
        if (m.material.name === CONTACT) { m.material = this.envMats.contact; m.renderOrder = -1; return; }
        const name = m.material.name, loose = name.startsWith(EXTRA), part = loose || name.startsWith(SAMPLE) ? name.slice(2) : name;
        if (item) (glbBox ||= new THREE.Box3()).expandByObject(m);   // with room for what can be switched on
        if (item && !loose) (bareBox ||= new THREE.Box3()).expandByObject(m);
        if (!extras && (loose || BEDDING.has(part))) { m.visible = false; return; }
        m.material = part === 'bronze' ? bronze : this.envMats[part] ? tint(part) : steel;
        if (part === 'mirror') this.studioRoom(); else if (part === 'copper') this.copperRoom();
        if (part === 'stone' || item && part !== 'steel' && SURFACE[part]) m.material = own[name] ||= this.finish(part, m, model);
        m.receiveShadow = part !== 'mesh'; m.castShadow = !['glass', 'glow', 'mesh', 'edge'].includes(part);
        if (!item && m.material === steel) (glbBox ||= new THREE.Box3()).expandByObject(m);
      });
      this.group.add(root); this.glbMats = [steel, bronze, ...Object.values(own)];
    }
    const draw = (items, mat) => {
    const boxes = [], cyls = [], cones = [], balls = [], discs = [], twists = [];
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
    const bx = new THREE.Vector3(), by = new THREE.Vector3(), bz = new THREE.Vector3(), basis = new THREE.Matrix4();
    // a bar from a to b; its depth `d` faces along the panel normal n (z for a front panel, x for a side return)
    const seg = (a, b, w, d, round, list, n) => {
      const A = new THREE.Vector3(...a).multiplyScalar(MM), B = new THREE.Vector3(...b).multiplyScalar(MM);
      const dir = B.clone().sub(A); const len = dir.length(); if (len < 1e-5) return;
      dir.normalize();
      if (round) { q.setFromUnitVectors(Y, dir); list.push(m4.clone().compose(A.add(B).multiplyScalar(.5), q.clone(), new THREE.Vector3(w * MM, len, w * MM))); return; }
      bz.set(...(n || [0, 0, 1])); bz.addScaledVector(dir, -bz.dot(dir));
      if (bz.lengthSq() < 1e-6) q.setFromUnitVectors(X, dir);
      else { bz.normalize(); by.crossVectors(bz, dir); basis.makeBasis(dir, by, bz); q.setFromRotationMatrix(basis); }
      list.push(m4.clone().compose(A.add(B).multiplyScalar(.5), q.clone(), new THREE.Vector3(len + (w * MM) * .02, w * MM, d * MM)));
    };
    for (const it of items) {
      if (it.kind === 'bar') seg(it.a, it.b, it.w, it.d, it.round, it.round ? cyls : it.twist ? twists : boxes, it.n);
      else if (it.kind === 'ball') balls.push(m4.clone().compose(new THREE.Vector3(...it.at).multiplyScalar(MM), new THREE.Quaternion(), new THREE.Vector3(it.r * MM, (it.ry || it.r) * MM, it.r * MM)));   // ry: stretched into a spindle
      else if (it.kind === 'disc') discs.push(m4.clone().compose(new THREE.Vector3(...it.at).multiplyScalar(MM),
        (it.n ? new THREE.Quaternion().setFromUnitVectors(Z, new THREE.Vector3(...it.n)) : new THREE.Quaternion()).multiply(new THREE.Quaternion().setFromAxisAngle(Z, it.rot || 0)), new THREE.Vector3(it.r * (it.sx || 1) * MM, it.r * MM, it.t * MM)));
      else if (it.kind === 'poly') {
        const P = it.pts3 || it.pts.map(([x, y]) => [x, y, it.z]);
        for (let i = 1; i < P.length; i++) {
          const a = P[i - 1], b = P[i];
          // stretch each piece a little so the joints of a curve look continuous
          const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz) || 1, e = it.w * .45;
          seg([a[0] - dx / L * e, a[1] - dy / L * e, a[2] - dz / L * e], [b[0] + dx / L * e, b[1] + dy / L * e, b[2] + dz / L * e], it.w, it.d, false, boxes, it.n);
        }
      }
      else if (it.kind === 'plate') {
        const c = it.min.map((v, i) => (v + it.max[i]) / 2 * MM), s = it.min.map((v, i) => Math.max(0.5, it.max[i] - v) * MM);
        boxes.push(m4.clone().compose(new THREE.Vector3(...c), new THREE.Quaternion(), new THREE.Vector3(...s)));
      }
      else if (it.kind === 'cone') {
        cones.push(m4.clone().compose(new THREE.Vector3(it.at[0] * MM, (it.at[1] + it.h / 2) * MM, it.at[2] * MM),
          new THREE.Quaternion().setFromAxisAngle(Y, Math.PI / 4), new THREE.Vector3(it.r * MM, it.h * MM, it.r * MM)));
      }
    }
    const inst = (geo, list) => {
      if (!list.length) return;
      const m = new THREE.InstancedMesh(geo, mat, list.length);
      list.forEach((x, i) => m.setMatrixAt(i, x));
      m.castShadow = m.receiveShadow = true;
      this.group.add(m);
    };
    inst(this.box, boxes); inst(this.cyl, cyls); inst(this.coneG, cones); inst(this.ballG, balls); inst(this.discG, discs); inst(this.twistG, twists);
    };
    if (!glb) {
      draw(model.items.filter(it => it.layer !== 'accent'), steel);
      draw(model.items.filter(it => it.layer === 'accent'), bronze);
    }

    for (const e of glb ? model.env.filter(e => e.type === 'roomwall') : model.env) {
      if (!extras && BEDDING.has(e.type)) continue;
      const c = e.min.map((v, i) => (v + e.max[i]) / 2 * MM), s = e.min.map((v, i) => (e.max[i] - v) * MM);
      // a design can give its own site colours (white pillars, brick, stone wall …) as params.site = { pillar, cap, wall }
      const col = e.color || params.site?.[e.type];
      let geo;
      if (e.arch) {
        // a wall with a round-topped opening cut out of it: one outline, extruded through the wall's depth
        const [w, h, d] = s, a = e.arch.a * MM, b = e.arch.b * MM, ys = e.arch.ys * MM, r = (b - a) / 2;
        const sh = new THREE.Shape();
        sh.moveTo(0, 0); sh.lineTo(a, 0); sh.lineTo(a, ys); sh.absarc(a + r, ys, r, Math.PI, 0, true);
        sh.lineTo(b, 0); sh.lineTo(w, 0); sh.lineTo(w, h); sh.lineTo(0, h); sh.closePath();
        geo = new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: false, curveSegments: 64 });
        geo.translate(-w / 2, -h / 2, -d / 2);
      } else geo = e.round ? new THREE.CylinderGeometry(s[0] / 2, s[0] / 2, s[1], 32) : new THREE.BoxGeometry(...s);
      const mesh = new THREE.Mesh(geo, col ? new THREE.MeshStandardMaterial({ color: col, roughness: .92 }) : this.envMats[e.type]);
      mesh.renderOrder = -2;
      mesh.position.set(...c); mesh.castShadow = e.type !== 'facade'; mesh.receiveShadow = true;
      this.group.add(mesh);
    }
    // where it stands: a yard, a first-floor balcony or a bedroom
    const room = model.scene === 'room';
    this.ground.position.y = model.scene === 'balcony' ? -3 : 0;
    this.ground.material.color.set(room ? '#9c7a58' : '#8d9a6c');
    this.scene.background.set(room ? '#ece6dc' : '#dfe4e8'); this.scene.fog.color.set(room ? '#ece6dc' : '#dfe4e8');

    // dimension labels (from the model; older models without them fall back to length × height)
    const dims = glbBox && tpl === 'bed' ? this.glbDims(glbBox) : model.dims || [{ a: [0, 20, 300], b: [params.length, 20, 300], mm: params.length }, { a: [params.length + 250, 0, 0], b: [params.length + 250, params.height, 0], mm: params.height }];
    for (const d of dims) this.dim(d.a.map(v => v * MM), d.b.map(v => v * MM), d.text || `${(Math.round(d.mm / 10) / 100).toFixed(2)} m`);

    // fit the camera to the steel itself
    const bb = new THREE.Box3(), v = new THREE.Vector3();
    // a curtain is so much larger than its rod that the rod alone gets a view of its own
    const face = b => (b.max.x - b.min.x) * (b.max.y - b.min.y), alone = !extras && !!bareBox && face(bareBox) < face(glbBox) * .2;
    if (alone) glbBox = bareBox;
    if (alone !== !!this.alone) { this.alone = alone; this.first = true; }
    if (glbBox) bb.copy(glbBox);
    else for (const it of model.items) for (const p of it.a ? [it.a, it.b] : it.at ? [it.at] : it.min ? [it.min, it.max] : it.pts3 || (it.pts || []).map(([x, y]) => [x, y, it.z])) bb.expandByPoint(v.set(...p).multiplyScalar(MM));
    const lo = bb.min, hi = bb.max, W = hi.x - lo.x, D = hi.z - lo.z, base = Math.max(0, lo.y);
    this.center = new THREE.Vector3((lo.x + hi.x) / 2, (base + hi.y) / 2, (lo.z + hi.z) / 2);
    // a hook on the wall is as small as a fence is long: the light and the reach of the camera follow the size
    const size = item ? Math.max(W, D, hi.y - base, .1) * 1.1 : Math.max(W, D, 3);
    Object.assign(this.sun.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: item ? size * .1 : .5, far: size * 6 });
    this.sun.shadow.camera.updateProjectionMatrix();
    this.sun.target.position.set(this.center.x, item ? this.center.y : 0, this.center.z);
    this.sun.position.set(this.center.x + size * .6, (item ? this.center.y : 0) + size * 1.4, hi.z + size * 1.2);
    if (model.pair) this.sun.position.set(this.center.x + size * .9, this.center.y + size * .35, hi.z + size * 1.3);   // low, so that it reaches under the board
    this.fill.intensity = item ? 1.1 : 0; this.fill.target.position.copy(this.center); this.fill.position.set(this.center.x - size * 1.2, this.center.y + size * (model.pair ? .1 : .5), hi.z + size);
    this.small = item; this.look = model.look; this.pair = !!model.pair;
    this.camera.near = item ? Math.min(.05, size * .05) : .05; this.camera.updateProjectionMatrix();
    this.controls.minDistance = item ? size * .3 : .8;
    if (item) {   // not behind the wall, and from below only at what hangs high
      const w = model.env[0], back = w && w.max[0] - w.min[0] > w.max[2] - w.min[2], side = w && !back;
      this.controls.minAzimuthAngle = back ? -1.4 : side ? -.01 : -Infinity; this.controls.maxAzimuthAngle = back ? 1.4 : side ? Math.PI - .1 : Infinity;
      this.controls.maxPolarAngle = Math.PI * (base > .8 ? .62 : .495);
    }
    // what a view has to show: the corners of the object and the dimension labels
    this.fitPts = [lo.x, hi.x].flatMap(x => [base, hi.y].flatMap(y => [lo.z, hi.z].map(z => ({ at: new THREE.Vector3(x, y, z) }))));
    for (const d of dims) { const a = new THREE.Vector3(...d.a).multiplyScalar(MM), b = new THREE.Vector3(...d.b).multiplyScalar(MM); this.fitPts.push({ at: a }, { at: b }, { at: a.clone().add(b).multiplyScalar(.5), label: true }); }
    if (this.first) { this.view('3d'); this.first = false; }
    this.redraw();
  }

  /** Width, length and height above the floor of a Blender model, measured on its steel (mm). */
  glbDims({ min, max }) {
    const [x0, , z0] = min.toArray().map(v => v / MM), [x1, y1, z1] = max.toArray().map(v => v / MM);
    return [
      { a: [x0, 20, z1 + 240], b: [x1, 20, z1 + 240], mm: x1 - x0 },
      { a: [x1 + 240, 20, z0], b: [x1 + 240, 20, z1], mm: z1 - z0 },
      { a: [x1 + 190, 0, z0], b: [x1 + 190, y1, z0], mm: y1 },
    ];
  }

  dim(a, b, text) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
    const g = new THREE.BufferGeometry().setFromPoints([A, B]);
    const line = new THREE.Line(g, new THREE.LineBasicMaterial({ color: '#b0532a' }));
    this.group.add(line);
    const el = document.createElement('div');
    el.className = 'dim-label'; el.textContent = text;
    const lab = new CSS2DObject(el);
    lab.position.copy(A.clone().add(B).multiplyScalar(.5));
    this.group.add(lab); // direct child so removing it also removes its HTML element
  }

  /** Turns to a side and goes as near as the whole object with its dimension labels allows. */
  view(kind) {
    const c = this.center, cam = this.camera, v = new THREE.Vector3();
    const dir = kind === 'front' ? new THREE.Vector3(0, .02, 1) : kind === 'top' ? new THREE.Vector3(0, 1, .25) : kind === 'side' ? new THREE.Vector3(1, .02, 0) : new THREE.Vector3(.45, .3, .85);
    if (kind === '3d' && this.look) {   // from the side of the photo, but never flat from the front
      let [az, el] = this.look; if (Math.abs(az) < 20) az = az < 0 ? -20 : 20;
      az *= Math.PI / 180; el = (el < 0 ? el : Math.max(el, 10)) * Math.PI / 180;
      dir.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    }
    // no further round than the wall behind it allows, so that the distance is worked out for the side that is really shown
    const { minAzimuthAngle: a0, maxAzimuthAngle: a1 } = this.controls, turn = Math.atan2(dir.x, dir.z), at = Math.min(a1, Math.max(a0, turn));
    if (at !== turn) { const flat = Math.hypot(dir.x, dir.z); dir.x = Math.sin(at) * flat; dir.z = Math.cos(at) * flat; }
    dir.normalize(); this.controls.target.copy(c);
    // room around the labels, in parts of the half view
    const mx = Math.min(.4, 68 / (this.host.clientWidth || 600)), my = Math.min(.3, 30 / (this.host.clientHeight || 400));
    const fits = d => {
      cam.position.copy(c).addScaledVector(dir, d); cam.lookAt(c); cam.updateMatrixWorld();
      return this.fitPts.every(p => { v.copy(p.at).project(cam); return v.z < 1 && Math.abs(v.x) < (p.label ? 1 - mx : .95) && Math.abs(v.y) < (p.label ? 1 - my : .92); });
    };
    let near = this.small ? .02 : .5, far = this.small ? 30 : 120;
    for (let i = 0; i < 20; i++) { const d = (near + far) / 2; if (fits(d)) far = d; else near = d; }
    fits(far);
    this.controls.maxDistance = this.small ? far * 3 : Math.max(40, far * 1.5); this.scene.fog.near = Math.max(30, far * 1.3); this.scene.fog.far = Math.max(90, far * 3);
    this.controls.update();
  }

  /** JPEG snapshots for the quote and the inquiry. */
  async snapshots() {
    this.renderer.setPixelRatio(this.sharp);
    const keep = this.camera.position.clone(), keepT = this.controls.target.clone();
    const shots = [];
    for (const v of ['3d', this.pair ? 'side' : 'front']) {   // brackets show their shape from the side
      this.view(v);
      this.renderer.render(this.scene, this.camera);
      shots.push(this.renderer.domElement.toDataURL('image/jpeg', .85));
    }
    this.camera.position.copy(keep); this.controls.target.copy(keepT); this.controls.update(); this.frames = 3;
    return shots;
  }
}
