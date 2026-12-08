/* Small interactions across the site:
   - ripple on every button, chip, tab and filter you press
   - primary buttons lean toward the pointer (magnetic)
   - section labels decode like a terminal when they scroll in
   - back-to-top button with a scroll progress ring */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const PRESS = '.btn, .fbtn, .mcbtn, .seg button, .tabs a, .sheet a, .kitc, .faq summary, .snav button, .me';

  // ripple
  document.addEventListener('pointerdown', e => {
    const el = e.target.closest(PRESS); if (!el || still) return;
    const r = el.getBoundingClientRect(), d = Math.max(r.width, r.height) * 2.2;
    const s = document.createElement('span'); s.className = 'rip';
    s.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX - r.left - d / 2}px;top:${e.clientY - r.top - d / 2}px`;
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
    el.appendChild(s); s.addEventListener('animationend', () => s.remove());
  });

  // magnetic primary buttons (uses the CSS translate property, so it never fights hover transforms)
  if (fine && !still) {
    let cur = null;
    document.addEventListener('pointermove', e => {
      const el = e.target.closest('.btn.r, .btn.discord, .mcbtn, .totop');
      if (cur && cur !== el) { cur.style.translate = ''; cur = null; }
      if (!el) return;
      const r = el.getBoundingClientRect(), x = (e.clientX - r.left - r.width / 2) / r.width, y = (e.clientY - r.top - r.height / 2) / r.height;
      el.style.translate = `${(x * 8).toFixed(1)}px ${(y * 6).toFixed(1)}px`; cur = el;
    }, { passive: true });
    document.addEventListener('pointerleave', () => { if (cur) cur.style.translate = ''; cur = null; });
  }

  // decoding section labels
  const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&*/<>';
  const decode = el => {
    if (el._dec || still) return; el._dec = true;
    const txt = el.textContent, n = txt.length; let f = 0;
    const tick = () => {
      el.textContent = [...txt].map((c, i) => c === ' ' || i < f / 2 ? c : GLYPHS[(Math.random() * GLYPHS.length) | 0]).join('');
      f++; if (f / 2 <= n) requestAnimationFrame(tick); else el.textContent = txt;
    };
    tick();
  };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { decode(e.target); io.unobserve(e.target); } }), { threshold: .6 });
  const watch = () => document.querySelectorAll('.view.on .eyebrow, footer h5').forEach(el => { if (!el._io && !el.closest('#stage')) { el._io = true; io.observe(el); } });
  addEventListener('hashchange', () => setTimeout(watch, 60)); addEventListener('load', watch); setTimeout(watch, 1200);

  // back to top + progress ring
  const top = document.getElementById('totop'), ring = document.getElementById('toring');
  if (top && ring) {
    const L = 2 * Math.PI * 20; ring.style.strokeDasharray = L;
    const upd = () => { const h = document.documentElement.scrollHeight - innerHeight, p = h > 0 ? scrollY / h : 0; ring.style.strokeDashoffset = L * (1 - p); top.classList.toggle('show', scrollY > innerHeight * .8); };
    addEventListener('scroll', upd, { passive: true }); upd();
    top.addEventListener('click', () => window.lenis ? lenis.scrollTo(0) : scrollTo({ top: 0, behavior: 'smooth' }));
  }
})();
