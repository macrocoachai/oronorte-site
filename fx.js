/* ORONORTE · interaction effects: 3D tilt + spotlight on cards, magnetic gold buttons.
   Uses event delegation, so cards re-rendered by language or billing switches keep the effect.
   Mouse/trackpad only (pointer: fine); nothing runs under prefers-reduced-motion. */
(function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(pointer: fine)').matches) return;
  const TILT = '.plan, .nt-phone, .ag';
  let cur = null, raf = 0;
  function reset(el) { el.classList.remove('fx-on'); el.style.setProperty('--rx', '0deg'); el.style.setProperty('--ry', '0deg'); }
  document.addEventListener('pointermove', e => {
    const el = e.target.closest && e.target.closest(TILT);
    if (cur && cur !== el) reset(cur);
    cur = el;
    const b = e.target.closest && e.target.closest('.btn.gold');
    document.querySelectorAll('.btn.gold.fx-mag').forEach(x => { if (x !== b) { x.style.transform = ''; x.classList.remove('fx-mag'); } });
    if (b) { const r = b.getBoundingClientRect(); b.classList.add('fx-mag');
      b.style.transform = `translate(${((e.clientX - r.left) / r.width - .5) * 8}px, ${((e.clientY - r.top) / r.height - .5) * 6}px)`; }
    if (!el) return;
    el.classList.add('fx-tilt');
    const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, big = r.width > 700 ? .35 : 1;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      el.style.setProperty('--rx', ((.5 - y) * 7 * big).toFixed(2) + 'deg');
      el.style.setProperty('--ry', ((x - .5) * 9 * big).toFixed(2) + 'deg');
      el.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
      el.style.setProperty('--my', (y * 100).toFixed(1) + '%');
      el.classList.add('fx-on');
    });
  }, { passive: true });
  document.addEventListener('pointerleave', () => { if (cur) reset(cur); cur = null; });
})();
