// ORONORTE v2 hero scene: physically based gold North Star with studio reflections, bloom, gold dust.
// Bundled with esbuild into /preview/js/scene.min.js. Exposes window.ORO3D = { state } for GSAP to drive.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

const canvas = document.getElementById('gl');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mobile = matchMedia('(max-width: 820px)').matches;

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
} catch (e) { canvas.remove(); document.documentElement.classList.add('no-gl'); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, mobile ? 1.5 : 1.75));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
camera.position.set(0, 0, 9);

// studio reflections (no external HDR file needed)
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------- Custom brand object: sculpted North Star jewel ----------
// Concave 4-point outline (north/south arms longer), domed and ridged faces, rounded knife edge, smooth normals.
function jewelGeometry({ size = 1.7, north = 1.22, p = 0.62, ridge = 0.62, dome = 0.2, edge = 0.07, segT = 320, segR = 48 } = {}) {
  const pos = [], idx = [];
  const R = th => { const c = Math.abs(Math.cos(th)), s = Math.abs(Math.sin(th)); return Math.pow(Math.pow(c, p) + Math.pow(s, p), -1 / p); };
  const ridgeK = th => Math.pow(Math.abs(Math.cos(2 * th)), 3);
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= segR; i++) {
      const rho = i / segR;
      for (let j = 0; j < segT; j++) {
        const th = j / segT * Math.PI * 2, r = R(th) * rho * size;
        const x = Math.cos(th) * r, y = Math.sin(th) * r * (Math.sin(th) > 0 ? north : north * .92);
        const h = (dome + ridge * ridgeK(th)) * Math.pow(1 - rho, 1.15) + edge * Math.sqrt(Math.max(0, 1 - Math.pow(rho, 6)));
        pos.push(x, y, side * h * size * .55);
      }
    }
    for (let i = 0; i < segR; i++) for (let j = 0; j < segT; j++) {
      const a = base + i * segT + j, b = base + i * segT + (j + 1) % segT, c = a + segT, d = b + segT;
      if (side > 0) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

const gold = new THREE.MeshPhysicalMaterial({
  color: new THREE.Color('#E8B64A'), metalness: 1, roughness: 0.13,
  clearcoat: 0.8, clearcoatRoughness: 0.08, envMapIntensity: 1.2,
});
const star = new THREE.Mesh(jewelGeometry(), gold);
const rig = new THREE.Group(); rig.add(star); scene.add(rig);

// orbit ring: a thin brushed-gold band around the jewel
const ring = new THREE.Mesh(new THREE.TorusGeometry(2.45, 0.012, 16, 256), new THREE.MeshPhysicalMaterial({ color: '#F2CE72', metalness: 1, roughness: 0.25, envMapIntensity: 1.2 }));
ring.rotation.set(Math.PI * .43, 0, Math.PI * .12); rig.add(ring);

// satellites ride the ring
const sats = [];
for (let k = 0; k < 3; k++) {
  const m = new THREE.Mesh(jewelGeometry({ size: 1, segT: 96, segR: 12 }), gold);
  m.scale.setScalar(0.13 + k * 0.025); rig.add(m); sats.push(m);
}

// key lights for specular sparkle
const key = new THREE.DirectionalLight('#fff1d0', 2.2); key.position.set(4, 5, 6); scene.add(key);
const rim = new THREE.DirectionalLight('#ffd27a', 1.6); rim.position.set(-6, -2, -4); scene.add(rim);

// gold dust
const N = mobile ? 900 : 1800, pg = new THREE.BufferGeometry(), pp = new Float32Array(N * 3), ps = new Float32Array(N);
for (let i = 0; i < N; i++) {
  const r = 2.2 + Math.pow(Math.random(), 0.6) * 9, a = Math.random() * Math.PI * 2, y = (Math.random() - .5) * 9;
  pp.set([Math.cos(a) * r, y, Math.sin(a) * r - 3], i * 3); ps[i] = Math.random();
}
pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('seed', new THREE.BufferAttribute(ps, 1));
const dustMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { t: { value: 0 }, px: { value: renderer.getPixelRatio() }, op: { value: 1 } },
  vertexShader: `attribute float seed; uniform float t, px; varying float a;
    void main(){ vec3 p = position; p.y += sin(t*.25 + seed*20.)*.25; p.x += cos(t*.18 + seed*13.)*.2;
      vec4 mv = modelViewMatrix*vec4(p,1.); gl_Position = projectionMatrix*mv;
      gl_PointSize = (1.2 + seed*2.6)*px*(6./-mv.z); a = .35 + .65*abs(sin(t*.9 + seed*40.)); }`,
  fragmentShader: `uniform float op; varying float a; void main(){ float d = length(gl_PointCoord-.5);
      float k = smoothstep(.5,0.,d); gl_FragColor = vec4(vec3(1.,.82,.5)*k*a*op, k*a*op); }`,
});
const dust = new THREE.Points(pg, dustMat); scene.add(dust);

// halo sprite behind the star
const haloMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { op: { value: .9 } },
  vertexShader: `varying vec2 v; void main(){ v = uv-.5; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform float op; varying vec2 v; void main(){ float r = length(v)*2.; float k = exp(-r*r*5.)*.38;
      float ray = pow(max(0.,1.-abs(v.x)*14.),3.)*exp(-abs(v.y)*3.) + pow(max(0.,1.-abs(v.y)*14.),3.)*exp(-abs(v.x)*3.);
      float a = (k+ray*.3)*op; gl_FragColor = vec4(vec3(1.,.78,.4)*a, a); }`,
});
const halo = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), haloMat); halo.position.z = -1.2; rig.add(halo);

// post: bloom
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), mobile ? 0.28 : 0.36, 0.5, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- state driven by GSAP (scroll) + pointer ----------
const state = { x: 2.75, y: 0, z: 0, scale: 1, spin: 0, tilt: 0, dust: 1, halo: .9, intro: 0, exposure: 1.05 };
window.ORO3D = { state, ready: true };
const ptr = { x: 0, y: 0, tx: 0, ty: 0 };
addEventListener('pointermove', e => { ptr.tx = e.clientX / innerWidth - .5; ptr.ty = e.clientY / innerHeight - .5; }, { passive: true });

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false); composer.setSize(w, h); bloom.setSize(w, h);
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();

let lastT = performance.now(), elapsed = 0; const clock = { getDelta() { const n = performance.now(), d = (n - lastT) / 1000; lastT = n; elapsed += Math.min(d, .05); return d; }, get elapsedTime() { return elapsed; } };
let running = true;
document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) { clock.getDelta(); loop(); } });

function frame() {
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
  ptr.x += (ptr.tx - ptr.x) * Math.min(1, dt * 4); ptr.y += (ptr.ty - ptr.y) * Math.min(1, dt * 4);
  const narrow = camera.aspect < 0.9;
  const s = state.scale * (narrow ? 0.34 : 0.6) * (0.6 + 0.4 * state.intro);
  rig.position.set(narrow ? state.x * 0.25 : state.x, (narrow ? 1.25 : 0) + state.y + Math.sin(t * .8) * .06, state.z);
  rig.scale.setScalar(s);
  star.rotation.y = state.spin + (RM ? .35 : Math.sin(t * .45) * .38) + ptr.x * .7;
  star.rotation.x = state.tilt - .12 + ptr.y * .45;
  star.rotation.z = Math.sin(t * .3) * .05;
  ring.rotation.z = Math.PI * .12 + t * .05; ring.rotation.x = Math.PI * .43 + Math.sin(t * .2) * .05;
  sats.forEach((m, k) => {
    const a = t * (.32 + k * .05) + k * 2.1, v = new THREE.Vector3(Math.cos(a) * 2.45, Math.sin(a) * 2.45, 0).applyEuler(ring.rotation);
    m.position.copy(v); m.rotation.y = t * (1 + k * .3);
  });
  halo.lookAt(camera.position);
  haloMat.uniforms.op.value = state.halo * state.intro;
  dustMat.uniforms.t.value = t; dustMat.uniforms.op.value = state.dust;
  dust.rotation.y = t * .015 + state.spin * .1;
  camera.position.x = ptr.x * .35; camera.position.y = -ptr.y * .25; camera.lookAt(0, 0, 0);
  renderer.toneMappingExposure = state.exposure;
  composer.render();
}
let blank = false;
function loop() { if (!running) return;
  if (state.intro < 0.003 && !RM) { if (!blank) { renderer.clear(); blank = true; } requestAnimationFrame(loop); return; }
  blank = false; frame(); if (!RM) requestAnimationFrame(loop); }
if (RM) { state.intro = 1; frame(); } else loop();
document.documentElement.classList.add('gl-ready');
