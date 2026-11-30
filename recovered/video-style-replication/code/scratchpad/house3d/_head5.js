<!doctype html>
<html><head><meta charset="utf-8"><style>html,body{margin:0;background:#000}canvas{display:block}</style></head>
<body>
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ------------------------------------------------------------------ setup
const params = new URLSearchParams(location.search);
const W = +(params.get('w') || 1920), H = +(params.get('h') || 1080);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
const pmrem = new THREE.PMREMGenerator(renderer);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 400);
// 4x MSAA render target: clean edges, no crawling on thin frames while the camera moves
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const gtao = new GTAOPass(scene, camera, W, H);
gtao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.5, thickness: 1.2, scale: 1.25, samples: 10 });
gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 10 });
gtao.blendIntensity = 0.85;
// keep see-through things (glass, labels, a fading roof) out of the AO depth/normal pass
{ const ov = gtao.overrideVisibility.bind(gtao);
  gtao.overrideVisibility = function () { ov(); scene.traverse(o => {
    if (o.isSprite) o.visible = false;
    else if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material];
      if (ms.some(m => m.transparent && m.opacity < 0.99)) o.visible = false; } }); }; }
composer.addPass(gtao);
composer.addPass(new OutputPass());
window.composer = composer;

// sky: vertical gradient dome
{
  const g = new THREE.SphereGeometry(300, 32, 16);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color('#6fa3d8') }, mid: { value: new THREE.Color('#cfe3f2') }, bot: { value: new THREE.Color('#e9f0e4') } },
    vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 top; uniform vec3 mid; uniform vec3 bot; varying vec3 p; void main(){ float h=p.y; vec3 c = h>0.0 ? mix(mid, top, pow(h,0.6)) : bot; gl_FragColor = vec4(c,1.0); }'
  });
  scene.add(new THREE.Mesh(g, m));
}

// lights
scene.add(new THREE.HemisphereLight(0xe2eeff, 0x8a8f70, 0.62));
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.38;
const fill = new THREE.DirectionalLight(0xdfe8ff, 0.32); fill.position.set(25, 12, -20); scene.add(fill);
scene.fog = new THREE.Fog(0xd4e4ee, 55, 170);
const sun = new THREE.DirectionalLight(0xffecd2, 3.3);
sun.position.set(-13, 24, 30);
sun.target.position.set(8.5, 0, 6);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -28, right: 28, top: 28, bottom: -28, near: 1, far: 120 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.radius = 4; sun.shadow.blurSamples = 16;
scene.add(sun, sun.target);

// ------------------------------------------------------------------ procedural textures
function canvasTex(w, h, draw, repeat = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const lawnTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#5b8636'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) {
    const v = rnd(); g.fillStyle = `hsl(${80 + v * 18},${24 + v * 12}%,${28 + rnd() * 15}%)`;
    g.fillRect(rnd() * w, rnd() * h, 1.5, 3 + rnd() * 3);
  }
}, [14, 14]);
const gravelTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#c9c6bf'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    const l = 62 + rnd() * 30; g.fillStyle = `hsl(${30 + rnd() * 20},${6 + rnd() * 6}%,${l}%)`;
    g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 3, rnd() * 3, 0, 7); g.fill();
  }
}, [6, 6]);
const roofTex = canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#a7a9ad'; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(80,80,90,0.25)';
  for (let x = 0; x < w; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  for (let y = 0; y < h; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
}, [6, 6]);
const stoneTex = new THREE.TextureLoader().load('stone.jpg');
const photoTex = (f, rep) => { const t = new THREE.TextureLoader().load(f); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t; };
const lawnPhoto = photoTex('tx_lawn.jpg', 9), gravelPhoto = photoTex('tx_gravel.jpg', 1);
stoneTex.colorSpace = THREE.SRGBColorSpace; stoneTex.wrapS = stoneTex.wrapT = THREE.MirroredRepeatWrapping;
stoneTex.repeat.set(2, 3);

// ------------------------------------------------------------------ materials
const M = {
  white: new THREE.MeshStandardMaterial({ color: 0xfbfaf6, roughness: 0.92, map: canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2500; i++) { const l = 93 + rnd() * 7; g.fillStyle = `hsla(40,8%,${l}%,0.35)`; g.beginPath(); g.arc(rnd() * w, rnd() * h, 3 + rnd() * 14, 0, 7); g.fill(); }
  }) }),
  plinth: new THREE.MeshStandardMaterial({ color: 0xdedbd3, roughness: 0.9 }),
  roof: new THREE.MeshStandardMaterial({ map: roofTex, roughness: 0.85 }),
  stone: new THREE.MeshStandardMaterial({ map: stoneTex, color: 0xd9dfe6, roughness: 0.95 }),
  black: new THREE.MeshStandardMaterial({ color: 0x1d1f22, roughness: 0.55, metalness: 0.3 }),
  doorBack: new THREE.MeshStandardMaterial({ color: 0x8d8a84, roughness: 0.9 }),
  glass: new THREE.MeshStandardMaterial({ color: 0x2a3540, roughness: 0.08, metalness: 0.6 }),
  wood: new THREE.MeshStandardMaterial({ color: 0xc69a6a, roughness: 0.7 }),
  dark: new THREE.MeshStandardMaterial({ color: 0x2b2420, roughness: 0.9 }),
  step: new THREE.MeshStandardMaterial({ color: 0xc8b7a0, roughness: 0.85 }),
  lawn: new THREE.MeshStandardMaterial({ map: lawnPhoto, roughness: 1 }),
  gravel: new THREE.MeshStandardMaterial({ map: gravelTex, roughness: 1 }),
  kerb: new THREE.MeshStandardMaterial({ color: 0xf1efe9, roughness: 0.9 }),
  bwall: new THREE.MeshStandardMaterial({ color: 0xe4e2dc, roughness: 0.95 }),
  tank: new THREE.MeshStandardMaterial({ color: 0x24272b, roughness: 0.45, metalness: 0.1 }),
};

// box from min/max corners; plan x -> X, plan depth -> Z (front = +Z), height -> Y
function box(x0, x1, y0, y1, z0, z1, mat, opts = {}) {
  const geo = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0);
  const m = new THREE.Mesh(geo, mat);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  m.castShadow = opts.cast !== false; m.receiveShadow = true;
  scene.add(m); return m;
}

