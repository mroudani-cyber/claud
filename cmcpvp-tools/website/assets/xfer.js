// Page transitions, iPhone style. Pressing a tab opens the page out of that tab like an app
// opening from its icon: the page grows from the tab's exact spot and shape into the full
// screen, its corners rounding off as it lands, while the edges of the screen stay blurred
// and clear only as it settles. The old page sinks back and blurs away first.
(() => {
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NAMES = { home: 1, tiers: 1, leaderboard: 1, client: 1, server: 1, news: 1, login: 1 };
const IOS = 'cubic-bezier(.32,.72,0,1)';   // the curve iOS uses for app launches

document.head.insertAdjacentHTML('beforeend', `<style>
#xedge{position:fixed;inset:0;z-index:60;pointer-events:none;opacity:0}
#xedge i{position:absolute;inset:0;display:block}
#xedge i:nth-child(1){backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);mask:radial-gradient(120% 110% at 50% 50%,transparent 52%,#000 74%);-webkit-mask:radial-gradient(120% 110% at 50% 50%,transparent 52%,#000 74%)}
#xedge i:nth-child(2){backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);mask:radial-gradient(120% 110% at 50% 50%,transparent 64%,#000 86%);-webkit-mask:radial-gradient(120% 110% at 50% 50%,transparent 64%,#000 86%)}
#xedge i:nth-child(3){backdrop-filter:blur(24px);-webkit-backdrop-filter:blur(24px);mask:radial-gradient(120% 110% at 50% 50%,transparent 76%,#000 96%);-webkit-mask:radial-gradient(120% 110% at 50% 50%,transparent 76%,#000 96%)}
main.xf{will-change:transform,clip-path,filter,opacity}
</style>`);
const edge = document.createElement('div');
edge.id = 'xedge'; edge.setAttribute('aria-hidden', 'true'); edge.innerHTML = '<i></i><i></i><i></i>';
document.body.appendChild(edge);

// remember where the press happened, before a menu sheet closes and moves things
let from = null;
addEventListener('pointerdown', e => {
  const a = e.target.closest('a[href^="#"]');
  from = a ? { r: a.getBoundingClientRect(), rad: parseFloat(getComputedStyle(a).borderTopLeftRadius) || 12 } : null;
}, true);
const visible = e => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight; };
const tabRect = v => {
  const t = [...document.querySelectorAll(`[data-tab="${v}"]`)].find(visible);
  if (t) return { r: t.getBoundingClientRect(), rad: parseFloat(getComputedStyle(t).borderTopLeftRadius) || 12 };
  const w = Math.min(innerWidth * .3, 160), h = w * .6;   // no tab on screen: open from the middle
  return { r: new DOMRect((innerWidth - w) / 2, (innerHeight - h) / 2, w, h), rad: 22 };
};

let anims = [], busy = false;
const stop = () => { anims.forEach(a => a.cancel()); anims = []; };

window.XFER = {
  run(route) {
    const to = location.hash.slice(1), cur = window.APP && APP.view && APP.view();
    const main = document.querySelector('main');
    if (still || !main || !main.animate || !NAMES[to] || to === cur) { route(); return; }
    if (busy) { stop(); route(); settle(); return; }
    busy = true;
    const src = from || tabRect(to); from = null;
    main.classList.add('xf');

    // 1. the page you are leaving sinks back and blurs out
    const oy = scrollY + innerHeight / 2;
    const out = main.animate([
      { transform: 'scale(1)', filter: 'blur(0px)', opacity: 1, transformOrigin: `50% ${oy}px` },
      { transform: 'scale(.93)', filter: 'blur(8px)', opacity: 0, transformOrigin: `50% ${oy}px` }
    ], { duration: 200, easing: 'cubic-bezier(.4,0,1,1)', fill: 'forwards' });
    const ein = edge.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, fill: 'forwards' });
    anims = [out, ein];

    out.onfinish = () => {
      stop();
      route();
      // 2. the new page opens out of the tab
      const m = main.getBoundingClientRect(), r = src.r;
      const T = r.top - m.top, L = r.left - m.left, R = m.width - (r.right - m.left), B = m.height - (r.bottom - m.top);
      const vb = Math.max(0, m.height - (innerHeight - m.top));   // clip to the screen at the end, not the whole page
      const cx = r.left + r.width / 2 - m.left, cy = r.top + r.height / 2 - m.top;
      const k = Math.max(.35, Math.min(.85, r.width / innerWidth + .45));
      const open = main.animate([
        { clipPath: `inset(${T}px ${R}px ${B}px ${L}px round ${src.rad}px)`, transform: `scale(${k})`, filter: 'blur(10px)', opacity: .35, transformOrigin: `${cx}px ${cy}px` },
        { clipPath: `inset(0px 0px ${vb}px 0px round 34px)`, transform: 'scale(1)', filter: 'blur(0px)', opacity: 1, transformOrigin: `${cx}px ${cy}px`, offset: .82 },
        { clipPath: `inset(0px 0px ${vb}px 0px round 0px)`, transform: 'scale(1)', filter: 'blur(0px)', opacity: 1, transformOrigin: `${cx}px ${cy}px` }
      ], { duration: 640, easing: IOS });
      const eout = edge.animate([{ opacity: 1 }, { opacity: 1, offset: .35 }, { opacity: 0 }], { duration: 640, easing: 'ease-out', fill: 'forwards' });
      anims = [open, eout];
      open.onfinish = () => { stop(); settle(); };
    };
    function settle() {
      main.classList.remove('xf'); edge.style.opacity = 0; busy = false;
      if (window.ScrollTrigger) ScrollTrigger.refresh();
    }
  }
};
})();
