// Page transitions. A page never just cuts or fades: something on screen always carries you to the next one.
//   liquid   a liquid-glass drop grows out of the tab you pressed, then drains into the new tab
//   strips   red, white and black bands slide in from both sides and leave through the other side
//   expand   the button you pressed grows into a full red screen with the page name, then lifts away
//   explode  blocks build up from where you clicked, then blow apart like TNT
(() => {
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const FX = { home: 'explode', tiers: 'strips', leaderboard: 'expand', client: 'liquid', server: 'explode', news: 'strips', login: 'liquid' };
const NAMES = { home: 'Home', tiers: 'Tiers', leaderboard: 'Leaderboard', client: 'Client', server: 'Server', news: 'News', login: 'Login' };
const layer = document.createElement('div');
layer.id = 'xfer'; layer.setAttribute('aria-hidden', 'true');
layer.style.cssText = 'position:fixed;inset:0;z-index:9999;pointer-events:none;overflow:hidden';
document.body.appendChild(layer);
document.head.insertAdjacentHTML('beforeend', `<style>
#xfer .lq{position:absolute;border-radius:50%;background:radial-gradient(circle at 32% 28%,#ffffff30,#ff3b4e26 30%,#0c0c0ee8 62%);border:1px solid #ffffff45;box-shadow:inset 0 0 90px #ffffff22,inset 0 0 0 14px #ffffff0a,0 0 0 2px #e3172b55;backdrop-filter:blur(22px) saturate(1.8);-webkit-backdrop-filter:blur(22px) saturate(1.8)}
#xfer .goo{position:absolute;inset:0;filter:url(#xgoo)}#xfer .goo i{position:absolute;border-radius:50%;background:#E3172B}
#xfer .st{position:absolute;left:0;width:100%}
#xfer .ex{position:absolute;background:#E3172B;display:grid;place-items:center;overflow:hidden}
#xfer .ex b{font:700 clamp(80px,16vw,260px)/.8 Teko;text-transform:uppercase;color:#fff;white-space:nowrap}
#xfer .bk{position:absolute;border-radius:3px}
</style>`);
document.body.insertAdjacentHTML('beforeend', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="xgoo"><feGaussianBlur in="SourceGraphic" stdDeviation="14"/><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 26 -12"/></filter></svg>');

// where the user pressed, so transitions start from there
let origin = null;
addEventListener('pointerdown', e => { const a = e.target.closest('a[href^="#"],[data-tab]'); origin = a ? { x: e.clientX, y: e.clientY, el: a } : null; }, true);
const W = () => innerWidth, H = () => innerHeight;
const far = (x, y) => Math.hypot(Math.max(x, W() - x), Math.max(y, H() - y));
const tabEl = v => document.querySelector(`#tabs a[data-tab="${v}"]`) || document.querySelector(`[data-tab="${v}"]`);
const center = e => { if (!e) return { x: W() / 2, y: H() / 2 }; const r = e.getBoundingClientRect(); return r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : { x: W() / 2, y: H() / 2 }; };
const done = () => { layer.innerHTML = ''; };

const FXS = {
  liquid(o, to) {
    const R = far(o.x, o.y), d = layer.appendChild(document.createElement('div'));
    d.className = 'lq'; Object.assign(d.style, { width: R * 2 + 'px', height: R * 2 + 'px', left: o.x - R + 'px', top: o.y - R + 'px' });
    const goo = layer.appendChild(document.createElement('div')); goo.className = 'goo';
    const drops = Array.from({ length: 7 }, (_, i) => { const b = goo.appendChild(document.createElement('i')), s = 30 + i * 9; Object.assign(b.style, { width: s + 'px', height: s + 'px', left: o.x - s / 2 + 'px', top: o.y - s / 2 + 'px' }); return b; });
    return {
      cover: gsap.timeline()
        .fromTo(d, { scale: 0 }, { scale: 1, duration: .75, ease: 'expo.inOut' })
        .to(drops, { x: (i) => Math.cos(i * .9) * R * .5, y: (i) => Math.sin(i * .9) * R * .5, scale: 2.4, duration: .7, ease: 'power2.out', stagger: .03 }, 0)
        .to(drops, { opacity: 0, duration: .2 }, .55),
      reveal: () => { const t = center(tabEl(to)); return gsap.timeline()
        .to(d, { x: t.x - o.x, y: t.y - o.y, scale: 0, duration: .8, ease: 'expo.inOut' })
        .to(d, { borderRadius: '40%', duration: .4, yoyo: true, repeat: 1 }, 0); }
    };
  },
  strips(o) {
    const n = 9, cols = ['#E3172B', '#0c0c0e', '#ffffff', '#E3172B', '#9c0b18', '#0c0c0e', '#ffffff', '#E3172B', '#0c0c0e'];
    const s = cols.slice(0, n).map((c, i) => { const e = layer.appendChild(document.createElement('div')); e.className = 'st'; Object.assign(e.style, { top: (i * 100 / n) + '%', height: (100 / n + .4) + '%', background: c }); return e; });
    return {
      cover: gsap.timeline().fromTo(s, { xPercent: i => i % 2 ? 101 : -101 }, { xPercent: 0, duration: .55, ease: 'expo.inOut', stagger: { each: .04, from: o.y < H() / 2 ? 'start' : 'end' } }),
      reveal: () => gsap.timeline().to(s, { xPercent: i => i % 2 ? -101 : 101, duration: .6, ease: 'expo.inOut', stagger: { each: .04, from: 'center' } })
    };
  },
  expand(o, to) {
    const src = o.el && o.el.getBoundingClientRect().width ? o.el.getBoundingClientRect() : { left: o.x - 20, top: o.y - 20, width: 40, height: 40 };
    const e = layer.appendChild(document.createElement('div')); e.className = 'ex'; e.innerHTML = `<b>${NAMES[to] || ''}</b>`;
    Object.assign(e.style, { left: src.left + 'px', top: src.top + 'px', width: src.width + 'px', height: src.height + 'px', borderRadius: '12px' });
    const b = e.firstChild;
    return {
      cover: gsap.timeline().to(e, { left: 0, top: 0, width: W(), height: H(), borderRadius: 0, duration: .7, ease: 'expo.inOut' })
        .fromTo(b, { scale: .2, opacity: 0, y: 40 }, { scale: 1, opacity: 1, y: 0, duration: .5, ease: 'expo.out' }, .35),
      reveal: () => gsap.timeline().to(b, { yPercent: -120, opacity: 0, duration: .5, ease: 'expo.in' })
        .to(e, { clipPath: 'inset(0% 0% 100% 0%)', duration: .7, ease: 'expo.inOut' }, .15)
    };
  },
  explode(o) {
    const sz = W() > 860 ? 80 : 56, cols = Math.ceil(W() / sz), rows = Math.ceil(H() / sz), pal = ['#E3172B', '#c20e1e', '#9c0b18', '#0c0c0e', '#18181b', '#ff3b4e'];
    const frag = document.createDocumentFragment(), bs = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const e = document.createElement('i'); e.className = 'bk'; Object.assign(e.style, { left: c * sz + 'px', top: r * sz + 'px', width: sz + 1 + 'px', height: sz + 1 + 'px', background: pal[(r * 7 + c * 3) % pal.length] }); frag.appendChild(e); bs.push(e); }
    layer.appendChild(frag);
    const from = [Math.min(1, o.x / W()), Math.min(1, o.y / H())];
    return {
      cover: gsap.timeline().fromTo(bs, { scale: 0, rotation: 45 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(1.6)', stagger: { grid: [rows, cols], from, amount: .45 } }),
      reveal: () => { const cx = W() / 2, cy = H() / 2; return gsap.timeline()
        .to(bs, { x: i => { const b = bs[i]; return (b.offsetLeft - cx) * (1.2 + Math.random()); }, y: i => { const b = bs[i]; return (b.offsetTop - cy) * (1.2 + Math.random()) - 120; }, rotation: () => (Math.random() - .5) * 540, scale: .3, opacity: 0, duration: .9, ease: 'expo.out', stagger: { amount: .12, from: 'center', grid: [rows, cols] } }); }
    };
  }
};

let busy = false;
window.XFER = {
  run(route) {
    const to = location.hash.slice(1), cur = window.APP && APP.view && APP.view();
    if (still || !window.gsap || busy || !FX[to] || to === cur) { route(); return; }
    busy = true;
    const o = origin && origin.el && origin.el.getAttribute('href') === '#' + to ? origin : { ...center(tabEl(to)), el: tabEl(to) };
    origin = null;
    const fx = FXS[FX[to]](o, to);
    fx.cover.eventCallback('onComplete', () => {
      route();
      requestAnimationFrame(() => { const r = fx.reveal(); r.eventCallback('onComplete', () => { done(); busy = false; }); });
    });
  }
};
})();
