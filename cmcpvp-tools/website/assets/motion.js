/* Scroll motion for the whole site.
   Every UI element below the hero gets its own scrubbed animation tied to the scroll:
   it rises in from a soft blur with a small pop, sits sharp while in view, and
   blurs and lifts away as it leaves the top. Entry and exit run on separate CSS
   variables (see .mo in site.css), so the two never fight each other.
   Built on GSAP 3.13 ScrollTrigger + SplitText, smoothed by Lenis in app.js. */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !window.gsap || !window.ScrollTrigger) { window.MOTION = { scan() { } }; return; }
  gsap.registerPlugin(ScrollTrigger, window.SplitText ? SplitText : undefined);

  // What animates, and how. First match wins. Order goes from the most specific.
  const KINDS = [
    // big headlines: drop in large and blurry, settle sharp
    ['.page-head .h1, .sec-head .h2, .band .h1, .band .h2, .end .h1', { yi: 70, si: 1.12, bi: 22, ease: 'expo.out' }],
    // small labels and intros
    ['.eyebrow, .sec-head .lead, .sec-head > .btn, .sec-head > .snav, .page-head .lead, .note, .cta, .end p', { yi: 30, bi: 10 }],
    // panels and media: tilt up out of depth
    ['.launcher, .mapcard, .ipcard > .facts, .ipcard > .howto, .panel, .inv, .swiper, .ladder, .table .trow.th', { yi: 90, si: .86, bi: 18, rx: 14, ease: 'back.out(1.3)' }],
    // cards in rows: come in from alternating sides
    ['.wd, .stat, .pcard, .js, .feat, .step, .kitc, .tx, .plc, .col, .ncard, .fact, .rules li, .faq details, .band, .sampleflag', { yi: 60, si: .9, bi: 14, side: 36, ease: 'back.out(1.5)' }],
    // controls
    ['.tools > *, .filters, .ktabs, .search', { yi: 24, bi: 8 }],
    // table rows and ping rows slide in
    ['.trow:not(.th), .pings > div', { xi: -40, bi: 8 }],
    // footer
    ['footer .wrap > *', { yi: 40, bi: 12 }],
    // anything else worth moving
    ['.ipcard > .eyebrow, .ipcard > .ipv, .ipcard > div, .ipcard > p, .band > div > *, #loginBox > *', { yi: 36, bi: 12 }]
  ];
  const ALL = KINDS.map(k => k[0]).join(',');
  const live = new Map(); // element -> its triggers

  const splitLeads = root => {
    if (!window.SplitText) return;
    root.querySelectorAll('.page-head .lead, .sec-head .lead, .band .lead, .end p').forEach(p => {
      if (p._split || p.closest('#stage')) return;
      p._split = SplitText.create(p, { type: 'lines', linesClass: 'mline', aria: 'none' });
    });
  };

  const kindOf = el => { for (const [sel, v] of KINDS) if (el.matches(sel)) return v; return KINDS[1][1]; };

  const add = (el, i) => {
    const k = kindOf(el);
    const side = k.side ? (i % 2 ? 1 : -1) * k.side : 0;
    el.classList.add('mo');
    const from = { '--oi': 0, '--bi': k.bi + 'px', '--yi': k.yi + 'px', '--xi': (k.xi || side) + 'px', '--si': k.si || .96, '--rx': (k.rx || 0) + 'deg' };
    // entry: already on screen -> a timed pop-in; below the fold -> scrubbed with the scroll
    const r = el.getBoundingClientRect(), onScreen = r.top < innerHeight * .92 && r.bottom > 0;
    const tin = onScreen
      ? gsap.timeline({ delay: .08 + Math.min(i, 8) * .07 + (r.top / innerHeight) * .25, defaults: { duration: .9 } })
      : gsap.timeline({ scrollTrigger: { trigger: el, start: 'top bottom', end: 'clamp(top 72%)', scrub: .7 } });
    tin.fromTo(el, { '--oi': from['--oi'], '--bi': from['--bi'] }, { '--oi': 1, '--bi': '0px', ease: 'power2.out', duration: 1 }, 0)
       .fromTo(el, { '--yi': from['--yi'], '--xi': from['--xi'], '--si': from['--si'], '--rx': from['--rx'] }, { '--yi': '0px', '--xi': '0px', '--si': 1, '--rx': '0deg', ease: k.ease || 'power3.out', duration: 1 }, 0);
    // exit: soft blur and lift as it leaves the top of the screen
    const tout = gsap.fromTo(el, { '--oo': 1, '--bo': '0px', '--yo': '0px', '--so': 1 }, { '--oo': .55, '--bo': '4px', '--yo': '-24px', '--so': .985, ease: 'power1.in', scrollTrigger: { trigger: el, start: 'bottom 22%', end: 'bottom -4%', scrub: .7 } });
    live.set(el, [tin.scrollTrigger || tin, tout.scrollTrigger]);
  };

  const prune = () => live.forEach((ts, el) => { if (!el.isConnected) { ts.forEach(t => t && t.kill()); live.delete(el); } });

  const scan = root => {
    if (!root || document.documentElement.classList.contains('calm')) return;
    prune();
    splitLeads(root);
    const els = [...(root.matches && root.matches(ALL) ? [root] : []), ...root.querySelectorAll(ALL + ', .mline')];
    // one at a time, so a child is skipped once its parent already moves
    els.forEach(el => {
      if (live.has(el) || el._split || el.closest('#stage, .modal, .adcard') || (el.parentElement && el.parentElement.closest('.mo'))) return;
      add(el, [...el.parentElement.children].indexOf(el)); // sibling index: cards alternate sides
    });
    ScrollTrigger.refresh();
  };

  // normal mode: stop every scroll animation (the .calm CSS shows the elements as they are)
  const stop = () => { live.forEach(ts => ts.forEach(t => t && t.kill())); live.clear(); };
  window.MOTION = { scan, stop };
  addEventListener('load', () => { scan(document.querySelector('footer')); ScrollTrigger.refresh(); });
})();
