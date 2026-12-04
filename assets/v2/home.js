/* ORONORTE homepage opening: loader, kinetic hero, 3D jewel path, pinned 2:47 a.m. story, velocity marquee, cursor.
   Runs on top of the full page (tour, engine, team, pricing, FAQ...). Native scroll so every existing section keeps working.
   Reduced motion: no loader, no pin, still 3D frame, all text readable. */
(function () {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const touch = matchMedia('(hover: none), (pointer: coarse)').matches;
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const loader = $('#v-loader');
  const S = (window.ORO3D && window.ORO3D.state) || {};
  if (!window.gsap || !window.ScrollTrigger || !window.SplitText) { if (loader) loader.remove(); S.intro = 1; return; }
  gsap.registerPlugin(ScrollTrigger, SplitText);

  if (RM) { loader.remove(); S.intro = 1; return; }
  document.documentElement.classList.add('v-motion');

  const nav = $('#nav');
  const h1a = SplitText.create('.v-hero .ln1', { type: 'words,chars', mask: 'chars' });
  const h1b = SplitText.create('.v-hero .ln2', { type: 'words,chars', mask: 'chars' });
  const subL = SplitText.create('.v-sub', { type: 'lines', mask: 'lines' });
  gsap.set([h1a.chars, h1b.chars], { yPercent: 110 });
  gsap.set(subL.lines, { yPercent: 100 });
  gsap.set(['.v-hero .eyebrow', '.v-ctas', '.v-hint', nav], { autoAlpha: 0, y: 16 });

  const path = $('#v-lstar'), len = path.getTotalLength(), cnt = { v: 0 };
  gsap.set(path, { strokeDasharray: len, strokeDashoffset: len });
  gsap.set('#v-loader .word span', { yPercent: 110 });
  const intro = gsap.timeline({ defaults: { ease: 'expo.out' }, onComplete: () => { loader.remove(); h1a.revert(); h1b.revert(); subL.revert(); } })
    .to(path, { strokeDashoffset: 0, duration: 1.3, ease: 'power2.inOut' })
    .to(cnt, { v: 100, duration: 1.3, ease: 'power2.inOut', onUpdate: () => { $('#v-loader .count').textContent = String(Math.round(cnt.v)).padStart(3, '0'); } }, 0)
    .to('#v-loader .word span', { yPercent: 0, stagger: .05, duration: .9 }, .3)
    .to(path, { fill: '#E9C25A', duration: .4 }, 1.2)
    .to('#v-loader .in', { scale: .92, autoAlpha: 0, duration: .6, ease: 'power3.in' }, 1.7)
    .to(loader, { yPercent: -100, duration: 1.1, ease: 'expo.inOut' }, 2.0)
    .to(S, { intro: 1, duration: 2.2, ease: 'expo.out' }, 2.1)
    .to(h1a.chars, { yPercent: 0, stagger: .028, duration: 1.2 }, 2.35)
    .to(h1b.chars, { yPercent: 0, stagger: .028, duration: 1.2 }, 2.55)
    .to(subL.lines, { yPercent: 0, stagger: .08, duration: 1 }, 2.9)
    .to([nav, '.v-hero .eyebrow', '.v-ctas', '.v-hint'], { autoAlpha: 1, y: 0, stagger: .08, duration: 1, clearProps: 'transform' }, 3.0);
  let seen = false; try { seen = !!sessionStorage.getItem('oro-seen'); sessionStorage.setItem('oro-seen', '1'); } catch (e) {}
  if (seen || location.hash) intro.progress(location.hash ? 1 : .42);

  // 3D jewel path
  const narrow = innerWidth < 820;
  gsap.timeline({ scrollTrigger: { trigger: '.v-hero', start: 'top top', end: 'bottom top', scrub: 1 } })
    .to(S, { x: narrow ? 0 : 2.3, y: narrow ? .2 : -.1, scale: 1.15, halo: .7, spin: Math.PI * .9, tilt: .25, ease: 'none' });

  // story: pinned scroll scene on desktop; plain vertical reveal on phones (no pinning while thumb-scrolling)
  const chs = $$('.v-ch'), bubbles = ['.b1', '.b2', '.b3', '.b4'].map(s => $('.v-msgs ' + s));
  const sp = chs.map(c => SplitText.create(c.querySelector('h2'), { type: 'lines', mask: 'lines' }));
  if (narrow) {
    document.documentElement.classList.add('v-story-flat');
    chs.forEach((c, i) => gsap.from(sp[i].lines, { yPercent: 100, stagger: .1, duration: 1, ease: 'expo.out', scrollTrigger: { trigger: c, start: 'top 85%' } }));
    gsap.set(bubbles, { autoAlpha: 0, y: 24 });
    gsap.to(bubbles, { autoAlpha: 1, y: 0, stagger: .6, duration: .6, ease: 'expo.out', scrollTrigger: { trigger: '.v-phone', start: 'top 75%' } });
    gsap.timeline({ scrollTrigger: { trigger: '.v-story', start: 'top bottom', end: 'bottom top', scrub: 1 } })
      .to(S, { y: 1.9, scale: .6, halo: .45, spin: Math.PI * 2, ease: 'none' });
  } else {
  gsap.set(chs.slice(1), { autoAlpha: 0, y: 40 });
  gsap.set(bubbles, { autoAlpha: 0, y: 24, scale: .96 });
  gsap.from(sp[0].lines, { yPercent: 100, stagger: .1, duration: 1.1, ease: 'expo.out', scrollTrigger: { trigger: '.v-story', start: 'top 75%' } });
  gsap.timeline({ scrollTrigger: { trigger: '.v-story', start: 'top top', end: '+=260%', pin: true, scrub: 1, anticipatePin: 1 } })
    .to(bubbles[0], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, .2)
    .to(S, { x: 2.15, y: .1, z: -1.5, scale: .75, spin: Math.PI * 1.6, tilt: -.2, halo: .55, duration: 1.4, ease: 'power1.inOut' }, 0)
    .to(chs[0], { autoAlpha: 0, y: -40, duration: .3 }, 1.1)
    .to(chs[1], { autoAlpha: 1, y: 0, duration: .4 }, 1.45)
    .from(sp[1].lines, { yPercent: 100, stagger: .1, duration: .5 }, 1.45)
    .to(bubbles[1], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 1.6)
    .to(S, { exposure: 1.15, halo: .8, duration: .5 }, 1.6)
    .to(bubbles[2], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 2.3)
    .to(chs[1], { autoAlpha: 0, y: -40, duration: .3 }, 2.5)
    .to(chs[2], { autoAlpha: 1, y: 0, duration: .4 }, 2.85)
    .from(sp[2].lines, { yPercent: 100, stagger: .1, duration: .5 }, 2.85)
    .to(bubbles[3], { autoAlpha: 1, y: 0, scale: 1, duration: .4 }, 3.0)
    .to(S, { exposure: 1.0, halo: .55, spin: Math.PI * 2.4, duration: 1.2 }, 2.8)
    .to({}, { duration: .5 });
  }

  // marquee, then the jewel bows out so the rest of the page (engine, tour, team...) has the stage
  const r1 = $('.v-row.r1'), r2 = $('.v-row.r2');
  let x1 = 0, x2 = -r2.scrollWidth / 4, v = 0, live = false;
  ScrollTrigger.create({ trigger: '.v-marquee', start: 'top bottom', end: 'bottom top', onToggle: s => live = s.isActive, onUpdate: s => { v = gsap.utils.clamp(-25, 25, s.getVelocity() / 120); } });
  gsap.ticker.add(() => {
    if (!live) return;
    v *= .92; x1 -= 1.1 + Math.abs(v); x2 += 1.1 + Math.abs(v);
    const w1 = r1.scrollWidth / 2, w2 = r2.scrollWidth / 2;
    if (-x1 > w1) x1 += w1; if (x2 > 0) x2 -= w2;
    gsap.set(r1, { x: x1, skewX: -v * .6 }); gsap.set(r2, { x: x2, skewX: v * .6 });
  });
  gsap.timeline({ scrollTrigger: { trigger: '.v-marquee', start: 'top bottom', end: 'bottom top', scrub: 1 } })
    .to(S, { x: 0, y: narrow ? .4 : 0, z: 0, scale: .55, dust: 1.4, halo: .6, spin: Math.PI * 3, ease: 'none' });
  gsap.timeline({ scrollTrigger: { trigger: '.v-marquee', start: 'top 85%', end: 'top 25%', scrub: 1 } })
    .to(S, { intro: 0, dust: 0, halo: 0, ease: 'none' });

  // cursor + magnetic buttons (mouse only)
  if (!touch) {
    const c1 = $('.v-cur'), c2 = $('.v-cur2');
    const q1x = gsap.quickTo(c1, 'x', { duration: .12 }), q1y = gsap.quickTo(c1, 'y', { duration: .12 });
    const q2x = gsap.quickTo(c2, 'x', { duration: .45, ease: 'power3' }), q2y = gsap.quickTo(c2, 'y', { duration: .45, ease: 'power3' });
    addEventListener('pointermove', e => { document.documentElement.classList.add('v-cur-on'); q1x(e.clientX); q1y(e.clientY); q2x(e.clientX); q2y(e.clientY); }, { passive: true });
    document.addEventListener('pointerover', e => { c2.classList.toggle('big', !!(e.target.closest && e.target.closest('a,button,summary,[role=tab]'))); });
  }
  addEventListener('load', () => ScrollTrigger.refresh());
})();
