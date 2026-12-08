// Page transitions. The element you pressed (a tab, a button, a link) grows out of its own
// exact position and shape until it fills the screen in black, carrying its label, which
// becomes the page title. Under it the page changes, then it shrinks back into the tab of
// the page you are now on. Nothing appears out of nowhere.
(() => {
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NAMES = { home: 'Home', tiers: 'Tiers', leaderboard: 'Leaderboard', client: 'Client', server: 'Server', news: 'News', login: 'Login' };
const layer = document.createElement('div');
layer.id = 'xfer'; layer.setAttribute('aria-hidden', 'true');
layer.style.cssText = 'position:fixed;inset:0;z-index:9999;pointer-events:none;overflow:hidden';
document.body.appendChild(layer);
// soft blur around the edges of the screen while a page opens, like iOS
const edge = document.createElement('div');
edge.id = 'xedge'; edge.setAttribute('aria-hidden', 'true'); edge.innerHTML = '<i></i><i></i><i></i>';
edge.style.cssText = 'position:fixed;inset:0;z-index:10000;pointer-events:none;opacity:0';
document.body.appendChild(edge);
document.head.insertAdjacentHTML('beforeend', `<style>
#xfer .gr{position:absolute;overflow:hidden;display:grid;place-items:center;box-shadow:0 0 0 1px #E3172B}
#xfer .gr .lb{display:flex;align-items:center;gap:.35em;white-space:nowrap;transform-origin:50% 50%}
#xfer .gr .lb svg{width:1em;height:1em}
#xedge i{position:absolute;inset:0;display:block}
#xedge i:nth-child(1){backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px);mask:radial-gradient(125% 115% at 50% 50%,transparent 50%,#000 72%);-webkit-mask:radial-gradient(125% 115% at 50% 50%,transparent 50%,#000 72%)}
#xedge i:nth-child(2){backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);mask:radial-gradient(125% 115% at 50% 50%,transparent 62%,#000 84%);-webkit-mask:radial-gradient(125% 115% at 50% 50%,transparent 62%,#000 84%)}
#xedge i:nth-child(3){backdrop-filter:blur(28px);-webkit-backdrop-filter:blur(28px);mask:radial-gradient(125% 115% at 50% 50%,transparent 74%,#000 96%);-webkit-mask:radial-gradient(125% 115% at 50% 50%,transparent 74%,#000 96%)}
#xfer .gr{filter:drop-shadow(0 0 28px #000)}
</style>`);

let origin = null;
addEventListener('pointerdown', e => { const a = e.target.closest('a[href^="#"]'); origin = a || null; }, true);
const W = () => innerWidth, H = () => innerHeight;
const visible = e => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < H(); };
const tabFor = v => [...document.querySelectorAll(`[data-tab="${v}"]`)].find(visible) || document.querySelector('#burger');

// the label only: no press ripples, badges or anything else that sits inside the tab
const clean = el => { const c = el.cloneNode(true); c.querySelectorAll('.rip, small, .ind, [aria-hidden="true"]:not(svg)').forEach(x => x.remove()); return c.innerHTML; };
// a copy of the element, sitting exactly on top of it
const twin = src => {
  const r = src.getBoundingClientRect(), cs = getComputedStyle(src);
  const bg = cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' ? cs.backgroundColor : '#E3172B';
  const g = layer.appendChild(document.createElement('div')); g.className = 'gr';
  Object.assign(g.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px', borderRadius: cs.borderRadius === '0px' ? '10px' : cs.borderRadius, background: bg, color: cs.color });
  const lb = g.appendChild(document.createElement('div')); lb.className = 'lb';
  lb.innerHTML = clean(src); lb.style.font = cs.font; lb.style.color = '#fff';
  return { g, lb, r };
};

let busy = false;
window.XFER = {
  run(route) {
    const to = location.hash.slice(1), cur = window.APP && APP.view && APP.view();
    if (still || !window.gsap || busy || !NAMES[to] || to === cur) { route(); return; }
    busy = true;
    const src = origin && visible(origin) ? origin : tabFor(to); origin = null;
    if (!src) { route(); busy = false; return; }
    const { g, lb, r } = twin(src);
    const big = Math.min(W() * .7 / Math.max(lb.offsetWidth, 1), H() * .3 / Math.max(lb.offsetHeight, 1), 9);
    gsap.timeline({ onComplete: swap })
      .to(src, { opacity: 0, duration: .01 }, 0)
      .to(g, { left: 0, top: 0, width: W(), height: H(), borderRadius: 0, backgroundColor: '#000', boxShadow: '0 0 0 0px #E3172B', duration: .58, ease: 'expo.inOut' }, 0)
      .to(lb, { scale: big, duration: .58, ease: 'expo.inOut' }, 0)
      .to(lb, { color: '#fff', duration: .25 }, .3)
      .to(edge, { opacity: 1, duration: .35, ease: 'power2.out' }, 0);
    function swap() {
      gsap.set(src, { opacity: 1 });
      route();
      requestAnimationFrame(() => {
        const dst = tabFor(to), d = dst ? dst.getBoundingClientRect() : r, dcs = dst ? getComputedStyle(dst) : null;
        if (dst) { gsap.set(dst, { opacity: 0 }); lb.innerHTML = clean(dst); lb.style.font = dcs.font; }
        gsap.timeline({ onComplete() { if (dst) gsap.set(dst, { opacity: 1 }); layer.innerHTML = ''; edge.style.opacity = 0; busy = false; } })
          .to(g, { left: d.left, top: d.top, width: d.width, height: d.height, borderRadius: dcs ? dcs.borderRadius : 10, backgroundColor: dcs && dcs.backgroundColor !== 'rgba(0, 0, 0, 0)' ? dcs.backgroundColor : '#E3172B', boxShadow: '0 0 0 1px #E3172B', duration: .62, ease: 'expo.inOut' }, .02)
          .to(lb, { scale: 1, duration: .62, ease: 'expo.inOut' }, .02)
          .to(edge, { opacity: 0, duration: .45, ease: 'power2.inOut' }, .17);
      });
    }
  }
};
})();
