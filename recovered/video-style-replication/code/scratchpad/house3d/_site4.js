// ------------------------------------------------------------------ site
const LOT = { x0: -6, x1: 27, z0: -4.5, z1: 21 };
const lawnGeo = new THREE.PlaneGeometry(LOT.x1 - LOT.x0, LOT.z1 - LOT.z0, 96, 72);
{ const pa = lawnGeo.attributes.position, col = [];
  for (let i = 0; i < pa.count; i++) { const x = pa.getX(i), y = pa.getY(i);
    const n = 0.5 * Math.sin(x * 0.31 + 1.3) * Math.sin(y * 0.27 + 0.4) + 0.3 * Math.sin(x * 0.73 - y * 0.41) + 0.2 * Math.sin(x * 1.37 + y * 1.11);
    const k = 0.93 + 0.07 * n; col.push(k * 0.98, k, k * 0.95); }
  lawnGeo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); }
M.lawn.vertexColors = true;
const lawn = new THREE.Mesh(lawnGeo, M.lawn);
lawn.rotation.x = -Math.PI / 2; lawn.position.set((LOT.x0 + LOT.x1) / 2, 0.001, (LOT.z0 + LOT.z1) / 2); lawn.receiveShadow = true; scene.add(lawn);
const outside = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ map: (() => { const t = lawnPhoto.clone(); t.repeat.set(300, 300); t.needsUpdate = true; return t; })(), color: 0xd8dccc, roughness: 1 }));
outside.rotation.x = -Math.PI / 2; outside.position.y = -0.02; outside.receiveShadow = true; scene.add(outside);
function paving(x0, x1, z0, z1) {
  const p = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), M.gravel);
  p.material = M.gravel.clone(); p.material.map = gravelPhoto.clone(); p.material.map.repeat.set((x1 - x0) / 2.4, (z1 - z0) / 2.4); p.material.map.needsUpdate = true;
  p.rotation.x = -Math.PI / 2; p.position.set((x0 + x1) / 2, 0.012, (z0 + z1) / 2); p.receiveShadow = true; scene.add(p);
  const k = 0.12, h = 0.1;                                   // white kerbs
  box(x0 - k, x1 + k, 0, h, z0 - k, z0, M.kerb); box(x0 - k, x1 + k, 0, h, z1, z1 + k, M.kerb);
  box(x0 - k, x0, 0, h, z0, z1, M.kerb); box(x1, x1 + k, 0, h, z0, z1, M.kerb);
}
paving(-0.2, 17.6, 6.05, 7.9);       // walk along the front
paving(-2.5, 4.8, 7.9, 21);          // driveway to the front gate
paving(17.6, 19.6, -4.5, 7.9);       // side path to the back gate
// planter bed in the storage recess
box(13.95, 16.0, 0, 0.25, 4.6, 5.75, M.kerb);
// boundary walls with gates
const BW = 1.9, BT = 0.22;
box(LOT.x0, LOT.x1, 0, BW, LOT.z0 - BT, LOT.z0, M.bwall);                        // back
box(LOT.x0 - BT, LOT.x0, 0, BW, LOT.z0 - BT, LOT.z1 + BT, M.bwall);              // left
box(LOT.x1, LOT.x1 + BT, 0, BW, LOT.z0 - BT, LOT.z1 + BT, M.bwall);              // right
box(LOT.x0, -2.5, 0, BW, LOT.z1, LOT.z1 + BT, M.bwall);                          // front, left of gate
box(4.8, LOT.x1, 0, BW, LOT.z1, LOT.z1 + BT, M.bwall);                           // front, right of gate

// ------------------------------------------------------------------ planting
const leafTex = canvasTex(256, 64, (g, w, h) => {
  g.clearRect(0, 0, w, h); g.strokeStyle = '#3f7d2a'; g.lineWidth = 3;
  g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke();
  for (let x = 6; x < w - 4; x += 6) {
    const L = (h / 2 - 2) * Math.sin(Math.PI * x / w) ** 0.6;
    g.strokeStyle = `hsl(${95 + rnd() * 20},55%,${30 + rnd() * 15}%)`; g.lineWidth = 2.5;
    g.beginPath(); g.moveTo(x, h / 2); g.lineTo(x + 10, h / 2 - L); g.moveTo(x, h / 2); g.lineTo(x + 10, h / 2 + L); g.stroke();
  }
});
leafTex.wrapS = leafTex.wrapT = THREE.ClampToEdgeWrapping;
const leafMat = new THREE.MeshStandardMaterial({ map: leafTex, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.8 });
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x9a8063, roughness: 1 });
function palm(x, z, hgt = 2.6, s = 1) {
  const g = new THREE.Group();
  const prof = []; for (let i = 0; i <= 10; i++) { const t = i / 10; prof.push(new THREE.Vector2(0.16 * s * (1 + 1.1 * Math.sin(Math.PI * Math.min(1, t * 1.6)) * (1 - t)) * (1 - 0.35 * t), t * hgt)); }
  const trunk = new THREE.Mesh(new THREE.LatheGeometry(prof, 14), trunkMat); trunk.castShadow = true; g.add(trunk);
  const n = 14;
  for (let i = 0; i < n; i++) {
    const len = (1.5 + rnd() * 0.5) * s;
    const geo = new THREE.PlaneGeometry(len, 0.5 * s, 12, 1); geo.translate(len / 2, 0, 0);
    const pos = geo.attributes.position;
    for (let v = 0; v < pos.count; v++) { const px = pos.getX(v); pos.setZ(v, -0.45 * (px / len) ** 2 * len * 0.6); }
    geo.computeVertexNormals();
    const f = new THREE.Mesh(geo, leafMat); f.castShadow = true;
    f.rotation.order = 'YXZ'; f.rotation.y = (i / n) * Math.PI * 2 + rnd() * 0.3; f.rotation.x = -Math.PI / 2 + 0.25; f.rotation.z = 0.35 - rnd() * 0.5;
    f.position.y = hgt; g.add(f);
  }
  g.position.set(x, 0, z); scene.add(g);
}
function shrub(x, z, r, col) {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), new THREE.MeshStandardMaterial({ color: col, roughness: 1, flatShading: true }));
  m.scale.y = 0.7; m.position.set(x, r * 0.55, z); m.castShadow = true; m.receiveShadow = true; scene.add(m);
}
palm(3.0, 7.35, 2.4); palm(11.3, 7.45, 2.6); palm(12.9, 7.3, 2.2, 0.9); palm(15.3, 5.2, 2.5); palm(-0.9, 4.8, 2.8);
palm(18.8, -1.5, 2.6); palm(21.5, 12, 3.0); palm(-3.5, -1.5, 2.7);
for (let i = 0; i < 9; i++) shrub(0.2 + i * 0.4, 6.35 + rnd() * 0.1, 0.22 + rnd() * 0.08, i % 3 === 1 ? 0xb56aa8 : (i % 2 ? 0x5f8f4a : 0x7aa36a));
for (let i = 0; i < 5; i++) shrub(14.2 + i * 0.4, 5.15, 0.2 + rnd() * 0.06, i % 2 ? 0xb56aa8 : 0x6a9a50);

// (no distant tree ring: the top-down camera never sees the horizon)

