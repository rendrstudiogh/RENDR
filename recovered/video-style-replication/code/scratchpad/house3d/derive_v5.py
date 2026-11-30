# Rebuilds the v5 scene parts from the v4 parts by applying the exact edits made during the v5 pass.
# usage: python3 derive_v5.py   (run inside this folder; writes _head5.js, _site5.js, _shots5.js)
# then: cat _head5.js _house5.js _site5.js _shots5.js > scene5.html   (_house5.js is an unchanged copy of _house4.js)

def sub(s, old, new):
    assert old in s, old[:60]
    return s.replace(old, new)

# ---------------------------------------------------------------- head: MSAA, lighting, exposure, plaster walls
h = open('_head4.js').read()
h = sub(h, "const composer = new EffectComposer(renderer);",
 "// 4x MSAA render target: clean edges, no crawling on thin frames while the camera moves\nconst composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));")
h = sub(h, "new THREE.HemisphereLight(0xe4f0ff, 0x8a8f70, 1.05)", "new THREE.HemisphereLight(0xe2eeff, 0x8a8f70, 0.62)")
h = sub(h, "new THREE.DirectionalLight(0xfff1dc, 2.6)", "new THREE.DirectionalLight(0xffecd2, 3.3)")
h = sub(h, "sun.shadow.radius = 3;", "sun.shadow.radius = 4; sun.shadow.blurSamples = 16;")
h = sub(h, "sun.position.set(-18, 28, 22);", "sun.position.set(-13, 24, 30);")
h = sub(h, "scene.environmentIntensity = 0.5;", "scene.environmentIntensity = 0.38;")
h = sub(h, "new THREE.DirectionalLight(0xdfe8ff, 0.55)", "new THREE.DirectionalLight(0xdfe8ff, 0.32)")
h = sub(h, "renderer.toneMappingExposure = 1.22;", "renderer.toneMappingExposure = 1.12;")
h = sub(h, "  white: new THREE.MeshStandardMaterial({ color: 0xfbfaf6, roughness: 0.92 }),",
 "  white: new THREE.MeshStandardMaterial({ color: 0xfbfaf6, roughness: 0.92, map: canvasTex(512, 512, (g, w, h) => {\n    g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);\n    for (let i = 0; i < 2500; i++) { const l = 93 + rnd() * 7; g.fillStyle = `hsla(40,8%,${l}%,0.35)`; g.beginPath(); g.arc(rnd() * w, rnd() * h, 3 + rnd() * 14, 0, 7); g.fill(); }\n  }) }),")
open('_head5.js', 'w').write(h)

# ---------------------------------------------------------------- site: lawn patches, real-leaflet bottle palms, soft shrubs, agaves
s = open('_site4.js').read()
s = sub(s, "const k = 0.93 + 0.07 * n; col.push(k * 0.98, k, k * 0.95); }",
 "const k = 0.9 + 0.1 * n, yp = 0.5 + 0.5 * Math.sin(x * 0.11 - y * 0.17 + 2.0) * Math.sin(y * 0.09 + 0.7);   // light patches + drier yellow patches\n    col.push(k * (0.96 + 0.08 * yp), k, k * (0.97 - 0.08 * yp)); }")
a = s.index('// ------------------------------------------------------------------ planting')
b = s.index('// (no distant tree ring')
planting = r'''// ------------------------------------------------------------------ planting
// bottle palms built from real leaflets (rachis arch + drooping leaflet pairs), coloured like the renders
const trunkTex = canvasTex(64, 256, (g, w, h) => {
  g.fillStyle = '#b9a58c'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 5 + rnd() * 4) { g.fillStyle = `rgba(90,70,50,${0.18 + rnd() * 0.2})`; g.fillRect(0, y, w, 1.5 + rnd() * 1.5); }
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,245,230,${rnd() * 0.12})`; g.fillRect(rnd() * w, rnd() * h, 2, 1); }
});
const trunkMat = new THREE.MeshStandardMaterial({ map: trunkTex, roughness: 0.95 });
const frondMat = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.75 });
const rachisMat = new THREE.MeshStandardMaterial({ color: 0x5e7040, roughness: 0.8 });
function frondGeo(L, lift, droop, nLeaf = 34) {
  // rachis along +X in the XY plane: rises with `lift`, then droops
  const P = u => new THREE.Vector3(L * u, L * (lift * u - droop * u * u), 0);
  const pos = [], col = [];
  const base = new THREE.Color(), c = new THREE.Color();
  for (let i = 1; i <= nLeaf; i++) {
    const u = i / (nLeaf + 1), p = P(u), q = P(Math.min(1, u + 0.01));
    const tang = q.clone().sub(p).normalize();
    const ll = L * 0.36 * Math.pow(Math.sin(Math.PI * Math.min(1, u * 1.15)), 0.7) * (0.85 + rnd() * 0.3) + 0.04;
    for (const side of [-1, 1]) {
      // leaflet direction: sideways, hanging down, swept toward the tip
      const dir = new THREE.Vector3(0, 0, side).multiplyScalar(0.5).add(new THREE.Vector3(0, -0.8 - 0.3 * u, 0)).add(tang.clone().multiplyScalar(0.4)).normalize();
      const tip = p.clone().add(dir.clone().multiplyScalar(ll));
      const mid = p.clone().add(dir.clone().multiplyScalar(ll * 0.45)).add(new THREE.Vector3(0, ll * 0.06, 0));   // slight arch
      const wv = tang.clone().multiplyScalar(0.022 + 0.01 * (1 - u));
      // two triangles: base -> mid (wide) -> tip
      const b0 = p.clone().sub(wv), b1 = p.clone().add(wv), m0 = mid.clone().sub(wv), m1 = mid.clone().add(wv);
      pos.push(...b0.toArray(), ...b1.toArray(), ...m1.toArray(), ...b0.toArray(), ...m1.toArray(), ...m0.toArray(), ...m0.toArray(), ...m1.toArray(), ...tip.toArray());
      base.setHSL(0.23 + rnd() * 0.05, 0.38 + rnd() * 0.14, 0.17 + rnd() * 0.07);
      const tipC = base.clone().offsetHSL(-0.012, 0.0, 0.06);
      for (let k = 0; k < 6; k++) col.push(base.r, base.g, base.b);
      for (let k = 0; k < 3; k++) { c.copy(k === 2 ? tipC : base); col.push(c.r, c.g, c.b); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const curve = new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(P));
  return [g, new THREE.TubeGeometry(curve, 12, 0.018, 4, false)];
}
function palm(x, z, hgt = 2.6, s = 1) {
  const g = new THREE.Group();
  const prof = []; for (let i = 0; i <= 14; i++) { const t = i / 14;
    const bulb = 1 + 1.25 * Math.exp(-((t - 0.22) ** 2) / 0.03);       // bottle swell low on the trunk
    prof.push(new THREE.Vector2(0.11 * s * bulb * (1 - 0.3 * t), t * hgt)); }
  const trunk = new THREE.Mesh(new THREE.LatheGeometry(prof, 18), trunkMat); trunk.castShadow = true; trunk.receiveShadow = true; g.add(trunk);
  // green crownshaft
  const cs = new THREE.Mesh(new THREE.CylinderGeometry(0.075 * s, 0.1 * s, 0.45 * s, 12), new THREE.MeshStandardMaterial({ color: 0x7f9a5a, roughness: 0.8 }));
  cs.position.y = hgt + 0.2 * s; cs.castShadow = true; g.add(cs);
  const n = 11 + Math.floor(rnd() * 3);
  for (let i = 0; i < n; i++) {
    const up = rnd();                                   // young fronds stand up, old ones droop
    const L = (1.6 + rnd() * 0.5) * s * (1 - 0.15 * up);
    const [fg, rg] = frondGeo(L, 0.6 + 0.55 * up, 0.95 + 0.45 * (1 - up));
    const f = new THREE.Group(); f.add(new THREE.Mesh(fg, frondMat), new THREE.Mesh(rg, rachisMat));
    f.children.forEach(m => { m.castShadow = true; m.receiveShadow = true; });
    f.rotation.order = 'YZX'; f.rotation.y = (i / n) * Math.PI * 2 + rnd() * 0.4; f.rotation.z = 0.15 * (rnd() - 0.5); f.rotation.x = 0.2 * (rnd() - 0.5);
    f.position.y = hgt + 0.38 * s; g.add(f);
  }
  g.rotation.y = rnd() * 6.28; g.position.set(x, 0, z); scene.add(g);
}
// soft, lumpy shrubs (smooth shaded, clustered blobs) instead of faceted low-poly balls
function shrub(x, z, r, col) {
  const mat = new THREE.MeshStandardMaterial({ color: col, roughness: 1 });
  for (let k = 0; k < 5; k++) {
    const rr = r * (0.55 + rnd() * 0.35), geo = new THREE.IcosahedronGeometry(rr, 2);
    const p = geo.attributes.position, cc = new THREE.Color(col), cl = [];
    for (let v = 0; v < p.count; v++) { const j = 1 + 0.12 * (rnd() - 0.5); p.setXYZ(v, p.getX(v) * j, p.getY(v) * j, p.getZ(v) * j);
      const sh = 0.82 + 0.3 * rnd(); cl.push(cc.r * sh, cc.g * sh, cc.b * sh); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat); mat.vertexColors = true; mat.color.set(0xffffff);
    m.scale.y = 0.75; m.position.set(x + (rnd() - 0.5) * r, rr * 0.6, z + (rnd() - 0.5) * r); m.castShadow = true; m.receiveShadow = true; scene.add(m);
  }
}
// spiky agave-like clumps
function agave(x, z, s = 0.5) {
  const mat = new THREE.MeshStandardMaterial({ color: 0x8fa88a, roughness: 0.7, side: THREE.DoubleSide });
  for (let i = 0; i < 14; i++) {
    const geo = new THREE.ConeGeometry(0.05 * s * 2, s * (0.8 + rnd() * 0.5), 4); geo.translate(0, s * 0.5, 0);
    const m = new THREE.Mesh(geo, mat); m.position.set(x, 0, z); m.rotation.order = 'YXZ';
    m.rotation.y = rnd() * 6.28; m.rotation.x = 0.3 + rnd() * 0.7; m.castShadow = true; scene.add(m);
  }
}
palm(3.0, 7.35, 2.2, 0.95); palm(11.3, 7.45, 2.4); palm(12.9, 7.3, 2.0, 0.85); palm(15.3, 5.2, 2.3); palm(-0.9, 4.8, 2.6);
palm(18.8, -1.5, 2.4); palm(21.5, 12, 2.8); palm(-3.5, -1.5, 2.5);
for (let i = 0; i < 7; i++) shrub(0.3 + i * 0.5, 6.35 + rnd() * 0.1, 0.24 + rnd() * 0.06, i % 3 === 1 ? 0xa678b0 : (i % 2 ? 0x5c7f45 : 0x7d9a64));
agave(0.15, 6.3, 0.45); agave(3.7, 6.4, 0.4);
for (let i = 0; i < 4; i++) shrub(14.3 + i * 0.5, 5.15, 0.22 + rnd() * 0.05, i % 2 ? 0xa678b0 : 0x6a8f52);

'''
open('_site5.js', 'w').write(s[:a] + planting + s[b:])

# ---------------------------------------------------------------- shots: open at the iso render's angle, end clear of foreground palms
t = open('_shots4.js').read()
t = sub(t, "    const r = lerp(25, 13.5, ease(t)), h = lerp(24, 15.5, ease(t)), a = lerp(-38, 62, ease(t));\n    orbit(new THREE.Vector3(lerp(9.5, 8.6, ease(t)), 0.4, lerp(6.5, 3.0, ease(t))), r, h, a);",
 "    const e = ease(t), r = lerp(23, 15.5, e), h = lerp(25, 17.5, e), a = lerp(-52, 38, e);\n    orbit(new THREE.Vector3(lerp(9.5, 8.6, e), 0.4, lerp(7.5, 3.4, e)), r, h, a);")
open('_shots5.js', 'w').write(t)
print('wrote _head5.js _site5.js _shots5.js')
