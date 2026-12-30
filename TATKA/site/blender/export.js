// Saves the shapes of all 3D designs for Blender. Run it after a change in js/builder/ (model.js, presets.js, traced.js, panels.js):
// open /builder.html on the running site, paste this into the browser console, then `python split.py <the downloaded shapes.json>`.
(async () => {
  const [M, PR, PV, cfg] = await Promise.all([import('/js/builder/model.js'), import('/js/builder/presets.js'), import('/js/builder/preview.js'), fetch('/api/config').then(r => r.json())]);
  const out = {};
  for (const p of PR.PRESETS) {
    const params = PV.fullParams(p, cfg), m = M.build(p.tpl, params, cfg);
    out[p.id] = { tpl: p.tpl, color: M.COLORS[p.color][0], params, items: m.items, env: m.env, dims: m.dims, scene: m.scene };
  }
  Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([JSON.stringify(out)])), download: 'shapes.json' }).click();
})();
