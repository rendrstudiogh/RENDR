// ------------------------------------------------------------------ roof gets its own materials so it can fade
const roofFade = [];
roofGroup.traverse(o => { if (o.isMesh) { o.material = (Array.isArray(o.material) ? o.material : [o.material]).map(m => { const c = m.clone(); c.transparent = true; roofFade.push(c); return c; }); if (o.material.length === 1) o.material = o.material[0]; } });
const roofLights = []; roofGroup.traverse(o => { if (o.isPointLight) roofLights.push([o, o.intensity]); });
function setRoof(lift, alpha) {
  roofGroup.position.y = lift; roofGroup.visible = alpha > 0.002;
  roofFade.forEach(m => { m.opacity = alpha; m.depthWrite = alpha > 0.98; });
  roofLights.forEach(([l, i]) => l.intensity = i * alpha);
}
function setLabels(a) { labelGroup.visible = a > 0.002; labelGroup.children.forEach(s => s.material.opacity = a); }
function setDoorB(open) { doorB.rotation.y = -1.6 * open; }

// ------------------------------------------------------------------ camera shots
const CENTER = new THREE.Vector3(8.55, 1.6, 2.9);
const ease = t => { t = Math.min(1, Math.max(0, t)); return t * t * t * (t * (6 * t - 15) + 10); };
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => ease((t - a) / (b - a));
function cam(fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
function orbit(target, radius, height, angDeg) {
  const a = THREE.MathUtils.degToRad(angDeg);
  camera.position.set(target.x + Math.sin(a) * radius, height, target.z + Math.cos(a) * radius);
  camera.lookAt(target);
}
const reset = () => { setRoof(0, 1); setLabels(0); setDoorB(0); };
// walkthrough keyframes: [t, position, look-at]
const WALK = [
  [0.00, [8.48, 1.95, 12.5], [8.48, 2.1, 5.8]],
  [0.14, [8.48, 2.0, 7.4], [8.48, 2.0, 4.0]],
  [0.23, [8.6, 2.0, 5.05], [3.6, 1.7, 4.95]],
  [0.31, [9.25, 2.0, 4.75], [4.5, 1.6, 4.4]],
  [0.39, [10.15, 2.0, 3.75], [9.0, 1.5, 0.9]],
  [0.48, [10.25, 2.0, 2.65], [8.4, 1.5, 0.7]],
  [0.58, [10.1, 2.0, 1.55], [12.6, 1.5, 0.9]],
  [0.67, [10.0, 2.0, 0.95], [12.8, 1.35, 0.8]],
  [0.78, [10.1, 2.0, 4.1], [11.2, 1.8, 5.2]],
  [0.88, [10.35, 2.0, 5.05], [12.6, 1.2, 3.6]],
  [1.00, [11.9, 2.05, 5.15], [13.2, 1.0, 3.0]],
];
const walkPos = new THREE.CatmullRomCurve3(WALK.map(k => new THREE.Vector3(...k[1])), false, 'centripetal');
const walkLook = new THREE.CatmullRomCurve3(WALK.map(k => new THREE.Vector3(...k[2])), false, 'centripetal');
function walkU(t) {               // map shot time to spline parameter through the keyframe times, eased at both ends
  t = lerp(0, 1, t < 0.06 ? 0.06 * ease(t / 0.06) * 0.5 + t * 0.5 : t > 0.94 ? t : t);
  for (let i = 0; i < WALK.length - 1; i++) if (t <= WALK[i + 1][0]) return (i + (t - WALK[i][0]) / (WALK[i + 1][0] - WALK[i][0])) / (WALK.length - 1);
  return 1;
}
// interior vignettes: [t, position, look-at] keyframes, eased along a smooth spline
function path(keys, fov) {
  keys.fov = fov;
  const P = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k[0])), false, 'centripetal');
  const L = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k[1])), false, 'centripetal');
  return (t, fov = keys.fov || 60) => { setRoof(0, 1); setLabels(0); cam(fov); const u = ease(t); camera.position.copy(P.getPoint(u)); camera.lookAt(L.getPoint(u)); };
}
const E = 2.0;   // eye height
const SHOTS = {
  doll: t => {
    setDoorB(0);
    const r = seg(t, 0.06, 0.34); setRoof(3.2 * r, 1 - seg(t, 0.12, 0.34)); setLabels(seg(t, 0.36, 0.5));
    cam(46); orbit(new THREE.Vector3(8.5, 0.5, 2.9), lerp(13, 11.5, ease(t)), lerp(18, 16.5, ease(t)), lerp(-10, 120, ease(t)));
  },
  entry: (t) => { setDoorB(1); path([[[8.48, E, 9.6], [8.48, 2.1, 5.8]], [[8.48, E, 6.6], [8.48, 2.0, 3.5]], [[8.6, E, 5.05], [3.6, 1.7, 4.95]]])(t, 62); },
  kitchen: path([[[10.25, E, 3.7], [8.9, 1.5, 0.9]], [[10.2, E, 2.6], [8.6, 1.45, 1.0]], [[10.15, E, 1.75], [8.3, 1.5, 2.0]]]),
  terrace: path([[[10.15, E, 1.0], [12.7, 1.35, 0.9]], [[10.6, E, 0.95], [13.3, 1.25, 0.6]], [[11.0, E, 0.9], [13.4, 1.4, 1.6]]]),
  bath: path([[[7.35, 2.2, 2.85], [6.75, 1.1, 0.7]], [[7.25, 2.2, 2.65], [6.95, 1.1, 0.6]], [[7.15, 2.2, 2.5], [7.3, 1.25, 0.8]]], 66),
  bed3: path([[[10.3, E, 5.0], [12.4, 1.2, 3.8]], [[11.0, E, 5.1], [12.9, 1.15, 3.3]], [[11.7, E, 5.1], [13.0, 1.2, 2.4]]]),
  bed2: path([[[5.75, E, 5.0], [4.4, 1.2, 2.4]], [[5.85, E, 4.0], [4.0, 1.15, 1.9]], [[5.95, E, 3.3], [3.9, 1.25, 1.5]]]),
  bed1: path([[[3.7, E, 5.05], [1.0, 1.2, 3.6]], [[2.6, E, 5.1], [0.9, 1.2, 3.0]], [[1.8, E, 5.05], [1.0, 1.3, 2.5]]]),
  corridor: path([[[3.7, E, 5.15], [10.0, 1.7, 4.95]], [[4.4, E, 5.15], [10.2, 1.7, 4.8]], [[5.2, E, 5.1], [10.2, 1.6, 4.4]]]),
  // top view: opens at the angle of the site-model render, roof lifts, slow orbit with labels
  top: t => {
    setDoorB(0);
    const lift = seg(t, 0.10, 0.27);
    setRoof(7.5 * lift * lift, 1 - seg(t, 0.20, 0.27)); setLabels(seg(t, 0.31, 0.40));
    cam(38);
    const r = lerp(25, 13.5, ease(t)), h = lerp(24, 15.5, ease(t)), a = lerp(-38, 62, ease(t));
    orbit(new THREE.Vector3(lerp(9.5, 8.6, ease(t)), 0.4, lerp(6.5, 3.0, ease(t))), r, h, a);
  },
  dollEnd: t => { setDoorB(0); setRoof(3.2, 0); setLabels(0); cam(44); orbit(new THREE.Vector3(8.5, 0.5, 2.9), lerp(9, 14, ease(t)), lerp(11, 18, ease(t)), lerp(150, 200, ease(t))); },
};
window.renderShot = (name, t) => { SHOTS[name](t); if (window.composer && !window.NOAO) window.composer.render(); else renderer.render(scene, camera); return true; };
window.frameData = () => renderer.domElement.toDataURL('image/jpeg', 0.95);
window.ready = true;
</script></body></html>
