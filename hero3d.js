/* ORONORTE · Hero 3D. A faceted gold North Star rendered with raw WebGL2 (no libraries).
   Pointer / device-tilt parallax, scroll-driven turn and recede, gold dust, glow.
   Respects prefers-reduced-motion (renders one still frame), pauses when offscreen or tab hidden,
   and leaves the existing 2D sky in place if WebGL2 is not available. */
(function () {
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const cv = document.createElement('canvas');
  cv.id = 'hero3d'; cv.setAttribute('aria-hidden', 'true');
  hero.insertBefore(cv, hero.firstChild.nextSibling);
  const gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) { cv.remove(); return; }
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- math ----------
  const persp = (f, a, n, r) => { const t = 1 / Math.tan(f / 2), nf = 1 / (n - r); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (r + n) * nf, -1, 0, 0, 2 * r * n * nf, 0]; };
  const mul = (a, b) => { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
  const rotX = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; };
  const rotY = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]; };
  const rotZ = a => { const c = Math.cos(a), s = Math.sin(a); return [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; };
  const tr = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };

  // ---------- geometry: faceted 4-point star (8-point ring, front and back apex), flat-shaded ----------
  function starGeo(L, s, d, w) {
    const ring = [];
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 + Math.PI / 2, r = i % 2 ? s : L; ring.push([Math.cos(a) * r, Math.sin(a) * r, 0]); }
    // bevel: tips get a slight thickness so edges catch light
    const F = [0, 0, d], B = [0, 0, -d], out = [];
    for (let i = 0; i < 8; i++) {
      const p = ring[i], q = ring[(i + 1) % 8];
      for (const [a, b, c] of [[F, p, q], [B, q, p]]) {
        const n = norm(cross(sub(b, a), sub(c, a)));
        for (const v of [a, b, c]) out.push(v[0], v[1], v[2], n[0], n[1], n[2], w);
      }
    }
    return new Float32Array(out);
  }
  const main = starGeo(1.0, 0.25, 0.40, 1.0);
  const small = starGeo(1.0, 0.22, 0.26, 0.0);

  // ---------- shaders ----------
  const VS = `#version 300 es
  layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in float w;
  uniform mat4 P, V, M; out vec3 vn; out vec3 vp; out float vw;
  void main(){ vec4 wp = M*vec4(p,1.); vp = wp.xyz; vn = mat3(M)*n; vw = w; gl_Position = P*V*wp; }`;
  const FS = `#version 300 es
  precision highp float; in vec3 vn; in vec3 vp; in float vw; uniform vec3 eye; uniform float t, fade; out vec4 o;
  vec3 env(vec3 r){ // fake studio environment: warm key, cool fill, dark floor, soft bands
    float up = r.y*.5+.5; vec3 c = mix(vec3(.10,.07,.03), vec3(.85,.70,.45), smoothstep(.0,1.,up));
    c += vec3(1.2,1.0,.75)*pow(max(dot(r, normalize(vec3(.6,.7,.5))),0.),24.)*2.2;
    c += vec3(.9,.85,.8)*pow(max(dot(r, normalize(vec3(-.7,.2,.6))),0.),40.)*1.2;
    c += vec3(.35,.28,.18)*smoothstep(.96,1.,sin(r.y*9.+t*.25)*.5+.5);
    return c; }
  void main(){
    vec3 N = normalize(vn), Vd = normalize(eye-vp), R = reflect(-Vd, N);
    vec3 gold = vec3(1.0,.78,.36);
    float fr = pow(1.-max(dot(N,Vd),0.),3.);
    vec3 col = gold*env(R)*1.15 + vec3(1.,.93,.75)*fr*.55;
    col += gold*.16;
    col = col/(1.+col*.42); // soft tone map
    o = vec4(col*fade, fade); }`;
  const PVS = `#version 300 es
  layout(location=0) in vec4 a; uniform mat4 P, V; uniform float t, dpr, fade; out float al;
  void main(){ float r = a.x, ang = a.y + t*a.z, y = a.w;
    vec3 p = vec3(cos(ang)*r, y + sin(t*.3+a.y*3.)*.05, sin(ang)*r*.55);
    vec4 c = P*V*vec4(p,1.); gl_Position = c; float tw = .55+.45*sin(t*1.7+a.y*11.);
    gl_PointSize = (2.6*dpr)*(3.2/c.w); al = tw*fade*.8; }`;
  const PFS = `#version 300 es
  precision mediump float; in float al; out vec4 o;
  void main(){ vec2 d = gl_PointCoord-.5; float k = smoothstep(.5,0.,length(d)); o = vec4(vec3(1.,.86,.55)*k*al, k*al); }`;
  const GVS = `#version 300 es
  layout(location=0) in vec2 q; uniform mat4 P, V; uniform vec3 c; uniform float sz; out vec2 uv;
  void main(){ uv = q; vec4 cc = V*vec4(c,1.); cc.xy += q*sz; gl_Position = P*cc; }`;
  const GFS = `#version 300 es
  precision mediump float; in vec2 uv; uniform float fade, pulse; out vec4 o;
  void main(){ float r = length(uv); float k = exp(-r*r*3.2)*.42 + exp(-r*r*40.)*.5;
    float ray = pow(max(1.-abs(uv.x)*7.,0.),2.)*exp(-abs(uv.y)*1.3) + pow(max(1.-abs(uv.y)*7.,0.),2.)*exp(-abs(uv.x)*1.3);
    k += ray*.35*pulse; vec3 col = vec3(1.,.8,.42)*k*fade; o = vec4(col, k*fade); }`;

  function prog(v, f) {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const nm = gl.getActiveUniform(p, i).name; u[nm] = gl.getUniformLocation(p, nm); }
    return { p, u };
  }
  let S, PT, GL;
  try { S = prog(VS, FS); PT = prog(PVS, PFS); GL = prog(GVS, GFS); } catch (e) { cv.remove(); return; }

  function vao(data, layout) {
    const v = gl.createVertexArray(); gl.bindVertexArray(v);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    const stride = layout.reduce((a, x) => a + x, 0) * 4; let off = 0;
    layout.forEach((sz, i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, sz, gl.FLOAT, false, stride, off); off += sz * 4; });
    gl.bindVertexArray(null); return v;
  }
  const vMain = vao(main, [3, 3, 1]), vSmall = vao(small, [3, 3, 1]);
  const NP = 700, pd = new Float32Array(NP * 4);
  for (let i = 0; i < NP; i++) {
    const r = 1.6 + Math.pow(Math.random(), .7) * 3.4;
    pd.set([r, Math.random() * 6.283, (0.05 + Math.random() * .12) * (Math.random() < .5 ? 1 : .6) / Math.sqrt(r), (Math.random() - .5) * (0.25 + r * .08)], i * 4);
  }
  const vPts = vao(pd, [4]);
  const vQuad = vao(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), [2]);

  // ---------- state ----------
  let W = 0, H = 0, dpr = 1, running = false, visible = true, t0 = performance.now(), last = t0;
  let px = 0, py = 0, tx = 0, ty = 0, scroll = 0, fade = RM ? 1 : 0;
  function size() {
    dpr = Math.min(devicePixelRatio || 1, 1.75);
    const r = hero.getBoundingClientRect(); W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); gl.viewport(0, 0, cv.width, cv.height);
  }
  addEventListener('resize', () => { size(); if (!running) frame(performance.now()); }, { passive: true });
  addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5) * 2; ty = (e.clientY / innerHeight - .5) * 2; }, { passive: true });
  addEventListener('deviceorientation', e => { if (e.gamma == null) return; tx = Math.max(-1, Math.min(1, e.gamma / 30)); ty = Math.max(-1, Math.min(1, (e.beta - 45) / 30)); }, { passive: true });
  addEventListener('scroll', () => { scroll = Math.min(1, scrollY / Math.max(1, H)); }, { passive: true });

  function frame(now) {
    const t = (now - t0) / 1000, dt = Math.min(.05, (now - last) / 1000); last = now;
    px += (tx - px) * Math.min(1, dt * 3); py += (ty - py) * Math.min(1, dt * 3);
    if (!RM) fade = Math.min(1, fade + dt * .8);
    const mobile = W < 1000, asp = W / H, dist = mobile ? 7.2 : 6.2;
    // desktop: star on the right half beside the copy; phone/tablet: star floats above the headline
    const half = Math.tan(.31) * dist, sc = mobile ? Math.min(.72, (W / H) * 1.35) : 1.22;
    const cx = mobile ? 0 : Math.min(half * asp * .52, 2.1), cy = mobile ? half * (1 - 2 * (Math.min(190, H * .23) / H)) : .05;
    const P = persp(0.62, asp, .1, 60);
    const V = tr(-px * .25, py * .18, -dist - scroll * 2.5);
    const spin = RM ? .35 : Math.sin(t * .35) * .55 + Math.sin(t * .13) * .25;
    const S3 = [sc, 0, 0, 0, 0, sc, 0, 0, 0, 0, sc, 0, 0, 0, 0, 1];
    const Mm = mul(tr(cx, cy - scroll * .8, 0), mul(rotY(spin + px * .5 + scroll * 2.2), mul(rotX(-.18 + py * .25), mul(rotZ(Math.sin(t * .4) * .04), S3))));
    const eye = [px * .25, -py * .18, dist];

    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const pulse = .75 + .25 * Math.sin(t * 1.3);
    // glow (behind)
    gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    gl.useProgram(GL.p); gl.uniformMatrix4fv(GL.u.P, false, P); gl.uniformMatrix4fv(GL.u.V, false, V);
    gl.uniform3f(GL.u.c, cx, cy - scroll * .8, -.4); gl.uniform1f(GL.u.sz, 3.4 * sc); gl.uniform1f(GL.u.fade, fade * (1 - scroll * .7) * .85); gl.uniform1f(GL.u.pulse, pulse);
    gl.bindVertexArray(vQuad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    // dust
    gl.useProgram(PT.p); gl.uniformMatrix4fv(PT.u.P, false, P); gl.uniformMatrix4fv(PT.u.V, false, mul(V, mul(tr(cx, cy - scroll * .8, 0), [sc, 0, 0, 0, 0, sc, 0, 0, 0, 0, sc, 0, 0, 0, 0, 1])));
    gl.uniform1f(PT.u.t, RM ? 0 : t); gl.uniform1f(PT.u.dpr, dpr); gl.uniform1f(PT.u.fade, fade * (1 - scroll * .5));
    gl.bindVertexArray(vPts); gl.drawArrays(gl.POINTS, 0, NP);
    // stars (opaque, depth tested)
    gl.enable(gl.DEPTH_TEST); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(S.p); gl.uniformMatrix4fv(S.u.P, false, P); gl.uniformMatrix4fv(S.u.V, false, V);
    gl.uniform3fv(S.u.eye, eye); gl.uniform1f(S.u.t, t); gl.uniform1f(S.u.fade, fade);
    gl.uniformMatrix4fv(S.u.M, false, mul(Mm, rotZ(0))); gl.bindVertexArray(vMain); gl.drawArrays(gl.TRIANGLES, 0, main.length / 7);
    // two small satellite stars on an orbit
    for (let k = 0; k < 2; k++) {
      const a = (RM ? 1.2 : t * .35) + k * Math.PI, r = 2.35 * sc;
      const Ms = mul(tr(cx + Math.cos(a) * r, cy + Math.sin(a) * .35 - scroll * .8, Math.sin(a) * r * .5), mul(rotY(-t * .8 + k), [.17 * sc, 0, 0, 0, 0, .17 * sc, 0, 0, 0, 0, .17 * sc, 0, 0, 0, 0, 1]));
      gl.uniformMatrix4fv(S.u.M, false, Ms); gl.bindVertexArray(vSmall); gl.drawArrays(gl.TRIANGLES, 0, small.length / 7);
    }
    if (running) requestAnimationFrame(frame);
  }
  function start() { if (running || RM) return; running = true; last = performance.now(); requestAnimationFrame(frame); }
  function stop() { running = false; }
  size();
  if (RM) { frame(performance.now()); } else start();
  new IntersectionObserver(es => { visible = es[0].isIntersecting; visible && !document.hidden ? start() : stop(); }, { threshold: 0 }).observe(hero);
  document.addEventListener('visibilitychange', () => { document.hidden ? stop() : visible && start(); });
  hero.classList.add('has3d');
})();
