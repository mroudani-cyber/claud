/* Reveals: each thing arrives once, then stays put. Headlines rise out of a line mask, pictures open like a door. */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !window.gsap || !window.ScrollTrigger) { window.MOTION = { scan() { } }; return; }
  gsap.registerPlugin(ScrollTrigger, SplitText);
  const HEAD = '.page-head .h1, .sec-head .h2, .client .h2, .fin .mega, .mhead .h2', MEDIA = '.screen, .mapcard, .vidcard, .launcher', ROWS = '.podium, .stats, .steps, .kitgrid, .tierx, .rules, .srv, .teamgrid, .pings, .tools, .cols';
  const once = (el, vars, trig = el) => gsap.from(el, { ...vars, scrollTrigger: { trigger: trig, start: 'top 88%', once: true } });
  const scan = root => {
    if (!root) return;
    ScrollTrigger.getAll().forEach(t => t.trigger && !t.trigger.isConnected && t.kill());
    // headlines are tied to the scroll: lines climb out of their mask and the letters stretch open
    root.querySelectorAll(HEAD).forEach(h => { if (h._m) return; h._m = 1; document.fonts.ready.then(() => {
      if (h.getBoundingClientRect().top < innerHeight * .8 && scrollY < 50) { const s = SplitText.create(h, { type: 'lines', mask: 'lines', aria: 'none' }); gsap.from(s.lines, { yPercent: 105, duration: .95, ease: 'expo.out', stagger: .09, onComplete: () => s.revert() }); return; }
      const s = SplitText.create(h, { type: 'chars,words', aria: 'none' }), t = { trigger: h, start: 'top 98%', end: 'top 52%', scrub: .4 };
      gsap.from(s.chars, { yPercent: i => 60 + (i % 3) * 35, opacity: 0, ease: 'power2.out', stagger: .03, scrollTrigger: t });
    }); });
    // two columns of cards travel at different speeds
    root.querySelectorAll('.podium > *, .srv > *').forEach((c, i) => { if (c._p) return; c._p = 1; gsap.fromTo(c, { '--py': 34 + (i % 3) * 34 + 'px' }, { '--py': -(10 + (i % 3) * 14) + 'px', ease: 'none', scrollTrigger: { trigger: c.parentNode, start: 'top bottom', end: 'bottom top', scrub: .5 } }); });
    root.querySelectorAll(MEDIA).forEach(m => { if (m._m) return; m._m = 1; once(m, { clipPath: 'inset(48% 0% 48% 0%)', duration: 1.15, ease: 'expo.out', clearProps: 'clipPath' }); });
    root.querySelectorAll(ROWS).forEach(r => { if (r._m || !r.children.length) return; r._m = 1; once([...r.children].slice(0, 12), { y: 46, opacity: 0, duration: .75, ease: 'expo.out', stagger: .06, clearProps: 'transform,opacity' }, r); });
    root.querySelectorAll('[data-par]').forEach(p => { if (p._m) return; p._m = 1; gsap.fromTo(p, { yPercent: -7 }, { yPercent: 7, ease: 'none', scrollTrigger: { trigger: p.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } }); });
    // the arena behind a page title sinks and drifts slower than the page
    root.querySelectorAll('[data-hdr]').forEach(p => { if (p._m) return; p._m = 1; gsap.fromTo(p, { yPercent: 0, scale: 1.04 }, { yPercent: 22, scale: 1.16, ease: 'none', scrollTrigger: { trigger: p.parentNode, start: 'top top', end: 'bottom top', scrub: true } }); });
    // cards and rows further down rise with the scroll, each a little later than the one before
    root.querySelectorAll('.tx, .js, .fact, .col, .rules li, .faq details, .timeline .ncard, .feat, .plc, .panel').forEach((c, i) => { if (c._m) return; c._m = 1; if (c.getBoundingClientRect().top < innerHeight) return; gsap.from(c, { y: 70 + (i % 3) * 22, opacity: 0, ease: 'power2.out', scrollTrigger: { trigger: c, start: 'top 102%', end: 'top 76%', scrub: .5 } }); });
    root.querySelectorAll('.wall').forEach(w => { if (w._m) return; w._m = 1; ScrollTrigger.create({ trigger: w, start: 'top 80%', once: true, onEnter: () => w.classList.add('in') }); });
  };
  window.MOTION = { scan };
})();
