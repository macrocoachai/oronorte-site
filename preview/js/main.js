/* ORONORTE v2 motion: loader, kinetic type, smooth scroll, scroll-driven 3D camera, pinned story, velocity marquee, cursor. */
(function () {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const touch = matchMedia('(hover: none), (pointer: coarse)').matches;
  gsap.registerPlugin(ScrollTrigger, SplitText, ScrollSmoother);
  const S = (window.ORO3D && window.ORO3D.state) || { x: 1.55, y: 0, z: 0, scale: 1, spin: 0, tilt: 0, dust: 1, halo: .9, intro: 1, exposure: 1.05 };
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const loader = $('#loader');

  if (RM) {
    loader.style.visibility = 'hidden'; S.intro = 1;
    return; // static, fully readable page; scene renders one still frame
  }

  document.documentElement.classList.add('motion');
  if (!touch) ScrollSmoother.create({ wrapper: '#smooth-wrapper', content: '#smooth-content', smooth: 1.15, effects: false });

  // ---------- kinetic headline ----------
  const h1a = SplitText.create('.hero .ln1', { type: 'words,chars', mask: 'chars' });
  const h1b = SplitText.create('.hero .ln2', { type: 'words,chars', mask: 'chars' });
  const subLines = SplitText.create('.hero .sub', { type: 'lines', mask: 'lines' });
  gsap.set([h1a.chars, h1b.chars], { yPercent: 110 });
  gsap.set(subLines.lines, { yPercent: 100 });
  gsap.set(['.hero .eyebrow', '.hero .ctas', 'nav', '.hint'], { autoAlpha: 0, y: 16 });

  // ---------- loader ----------
  const path = $('#lstar'), len = path.getTotalLength();
  gsap.set(path, { strokeDasharray: len, strokeDashoffset: len });
  gsap.set('#loader .word span', { yPercent: 110 });
  const cnt = { v: 0 };
  const intro = gsap.timeline({ defaults: { ease: 'expo.out' } })
    .to(path, { strokeDashoffset: 0, duration: 1.3, ease: 'power2.inOut' })
    .to(cnt, { v: 100, duration: 1.3, ease: 'power2.inOut', onUpdate: () => { $('#loader .count').textContent = String(Math.round(cnt.v)).padStart(3, '0'); } }, 0)
    .to('#loader .word span', { yPercent: 0, stagger: .05, duration: .9 }, .3)
    .to(path, { fill: '#E9C25A', duration: .4 }, 1.2)
    .to('#loader .in', { scale: .92, autoAlpha: 0, duration: .6, ease: 'power3.in' }, 1.7)
    .to(loader, { yPercent: -100, duration: 1.1, ease: 'expo.inOut' }, 2.0)
    .set(loader, { visibility: 'hidden' })
    .to(S, { intro: 1, duration: 2.2, ease: 'expo.out' }, 2.1)
    .to(h1a.chars, { yPercent: 0, stagger: .028, duration: 1.2 }, 2.35)
    .to(h1b.chars, { yPercent: 0, stagger: .028, duration: 1.2 }, 2.55)
    .to(subLines.lines, { yPercent: 0, stagger: .08, duration: 1 }, 2.9)
    .to(['nav', '.hero .eyebrow', '.hero .ctas', '.hint'], { autoAlpha: 1, y: 0, stagger: .08, duration: 1 }, 3.0);
  if (sessionStorage.getItem('oro-seen')) intro.progress(.42); // shorter on repeat visits
  try { sessionStorage.setItem('oro-seen', '1'); } catch (e) {}

  // ---------- 3D camera path through the page ----------
  const narrow = innerWidth < 820;
  gsap.timeline({ scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: 1 } })
    .to(S, { x: narrow ? 0 : 2.3, y: narrow ? .2 : -.1, scale: 1.15, halo: .7, spin: Math.PI * .9, tilt: .25, ease: 'none' });

  // ---------- pinned story ----------
  const chs = $$('.ch'), bubbles = ['.b1', '.b2', '.b3', '.b4'].map($);
  gsap.set(chs.slice(1), { autoAlpha: 0, y: 40 });
  gsap.set(bubbles, { autoAlpha: 0, y: 24, scale: .96 });
  const splitH = chs.map(c => SplitText.create(c.querySelector('h2'), { type: 'lines', mask: 'lines' }));
  const st = gsap.timeline({ scrollTrigger: { trigger: '.story', start: 'top top', end: '+=260%', pin: true, scrub: 1, anticipatePin: 1 } });
  gsap.from(splitH[0].lines, { yPercent: 100, stagger: .1, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: '.story', start: 'top 75%' } });
  st.to(bubbles[0], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, .2)
    .to(S, { x: narrow ? 0 : 2.15, y: narrow ? -1.2 : .1, z: -1.5, scale: .75, spin: Math.PI * 1.6, tilt: -.2, halo: .55, duration: 1.4, ease: 'power1.inOut' }, 0)
    .to(chs[0], { autoAlpha: 0, y: -40, duration: .3 }, 1.1)
    .to(chs[1], { autoAlpha: 1, y: 0, duration: .4 }, 1.45)
    .from(splitH[1].lines, { yPercent: 100, stagger: .1, duration: .5 }, 1.45)
    .to(bubbles[1], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 1.6)
    .to(S, { exposure: 1.15, halo: .8, duration: .5 }, 1.6)
    .to(bubbles[2], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 2.3)
    .to(chs[1], { autoAlpha: 0, y: -40, duration: .3 }, 2.5)
    .to(chs[2], { autoAlpha: 1, y: 0, duration: .4 }, 2.85)
    .from(splitH[2].lines, { yPercent: 100, stagger: .1, duration: .5 }, 2.85)
    .to(bubbles[3], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 3.0)
    .to(S, { exposure: 1.0, halo: .55, spin: Math.PI * 2.4, duration: 1.2 }, 2.8)
    .to({}, { duration: .5 });

  // ---------- velocity marquee ----------
  const r1 = $('.r1'), r2 = $('.r2');
  let x1 = 0, x2 = -r2.scrollWidth / 4, v = 0;
  ScrollTrigger.create({ trigger: '.marquee', start: 'top bottom', end: 'bottom top', onUpdate: self => { v = gsap.utils.clamp(-25, 25, self.getVelocity() / 120); } });
  gsap.ticker.add(() => {
    v *= .92; const base = 1.1;
    x1 -= base + Math.abs(v); x2 += base + Math.abs(v);
    const w1 = r1.scrollWidth / 2, w2 = r2.scrollWidth / 2;
    if (-x1 > w1) x1 += w1; if (x2 > 0) x2 -= w2;
    gsap.set(r1, { x: x1, skewX: -v * .6 }); gsap.set(r2, { x: x2, skewX: v * .6 });
  });
  gsap.timeline({ scrollTrigger: { trigger: '.marquee', start: 'top bottom', end: 'bottom top', scrub: 1 } })
    .to(S, { x: 0, y: narrow ? .4 : 0, z: 0, scale: .55, dust: 1.6, halo: .7, spin: Math.PI * 3, ease: 'none' });

  // ---------- offer ----------
  const num = $('.offer .num'), n = { v: 0 };
  ScrollTrigger.create({ trigger: '.offer', start: 'top 70%', once: true, onEnter: () => gsap.to(n, { v: 197, duration: 1.6, ease: 'expo.out', onUpdate: () => num.textContent = Math.round(n.v) }) });
  gsap.from('.offer li', { y: 30, autoAlpha: 0, stagger: .08, duration: .9, ease: 'expo.out', scrollTrigger: { trigger: '.offer ul', start: 'top 85%' } });
  gsap.timeline({ scrollTrigger: { trigger: '.offer', start: 'top bottom', end: 'bottom top', scrub: 1 } })
    .to(S, { x: narrow ? 0 : 2.6, y: narrow ? 1.8 : .9, scale: .45, halo: .5, ease: 'none' });

  // ---------- finale ----------
  const fh = SplitText.create('.final h2', { type: 'words', mask: 'words' });
  gsap.from(fh.words, { yPercent: 110, stagger: .06, duration: 1.2, ease: 'expo.out', scrollTrigger: { trigger: '.final', start: 'top 70%' } });
  gsap.timeline({ scrollTrigger: { trigger: '.final', start: 'top bottom', end: 'center center', scrub: 1 } })
    .to(S, { x: narrow ? 0 : 2.4, y: narrow ? 2.1 : .2, z: -2, scale: .9, halo: .8, exposure: 1.05, spin: Math.PI * 4, ease: 'none' });

  // ---------- cursor + magnetic buttons ----------
  if (!touch) {
    const c1 = $('.cur'), c2 = $('.cur2');
    const q1x = gsap.quickTo(c1, 'x', { duration: .12 }), q1y = gsap.quickTo(c1, 'y', { duration: .12 });
    const q2x = gsap.quickTo(c2, 'x', { duration: .45, ease: 'power3' }), q2y = gsap.quickTo(c2, 'y', { duration: .45, ease: 'power3' });
    addEventListener('pointermove', e => { q1x(e.clientX); q1y(e.clientY); q2x(e.clientX); q2y(e.clientY); }, { passive: true });
    $$('a, button').forEach(el => { el.addEventListener('pointerenter', () => c2.classList.add('big')); el.addEventListener('pointerleave', () => c2.classList.remove('big')); });
    $$('.btn').forEach(b => {
      const qx = gsap.quickTo(b, 'x', { duration: .5, ease: 'elastic.out(1,.4)' }), qy = gsap.quickTo(b, 'y', { duration: .5, ease: 'elastic.out(1,.4)' });
      b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); qx((e.clientX - r.left - r.width / 2) * .25); qy((e.clientY - r.top - r.height / 2) * .35); });
      b.addEventListener('pointerleave', () => { qx(0); qy(0); });
    });
  }
  $$('a').forEach(a => a.addEventListener('click', () => { try { window.posthog && posthog.capture('v2_click', { to: a.getAttribute('href'), lang: document.documentElement.lang }); } catch (e) {} }));
  addEventListener('load', () => ScrollTrigger.refresh());
})();
