// DOM helpers, navigation stack, sheets, toasts and shared components.
import I from './icons.js';
import { S, save, isKid, has, media, PLANS } from './store.js';
import { EASE } from './fx.js';
import { DECOS, PLATES, FONTS, PRISM } from './cosmetics.js';

export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt()};`);
export const el = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
export const ic = (n, s = 24) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true">${I[n] || ''}</svg>`;
export const btn = (act, icon, label, cls = 'icon', s = 24) => `<button class="${cls}" data-a="${act}" aria-label="${esc(label)}">${ic(icon, s)}</button>`;
/** Delegated clicks: the nearest [data-a] picks the handler. */
export const acts = (root, map) => root.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (!b || !root.contains(b)) return; const f = map[b.dataset.a]; if (f) { e.stopPropagation(); f(b, e); } });
export const num = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace('.0', '') + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : n >= 1e3 ? (n / 1e3).toFixed(1).replace('.0', '') + 'K' : String(n);
export const clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export const ago = t => { const m = (Date.now() - t) / 6e4; return m < 1 ? 'now' : m < 60 ? `${m | 0}m` : m < 1440 ? `${m / 60 | 0}h` : `${m / 1440 | 0}d`; };
export const size = b => b > 1e9 ? (b / 1e9).toFixed(1) + ' GB' : b > 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.max(1, b / 1e3 | 0) + ' KB';
/** a tap you can feel; Android's own effects when inside the app */
export const buzz = (n = 8) => { try { const N = window.RBNative; N?.haptic ? N.haptic(n > 15 ? 2 : n > 9 ? 1 : 0) : navigator.vibrate?.(n); } catch {} };
export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

/* ---------- stored pictures ---------- */
const urls = new Map();
export async function srcOf(id) { if (!urls.has(id)) { const b = await media.get(id).catch(() => null); if (!b) return ''; urls.set(id, URL.createObjectURL(b)); } return urls.get(id); }
export const dropSrc = id => { const u = urls.get(id); u && URL.revokeObjectURL(u); urls.delete(id); return media.del(id).catch(() => {}); };
const fill = async n => { const id = n.dataset.m || n.dataset.bg, bg = !n.dataset.m; if (!id) return; delete n.dataset.m; delete n.dataset.bg; const u = await srcOf(id); if (!u) return n.closest('[data-v-id],.msg')?.classList.add('lost'); bg ? n.style.backgroundImage = `url(${u})` : n.src = u + (n.dataset.t || ''); };
export const fillMedia = root => { if (root.matches?.('[data-m],[data-bg]')) fill(root); root.querySelectorAll?.('[data-m],[data-bg]').forEach(fill); };
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => n.nodeType === 1 && fillMedia(n)))).observe(document.body, { childList: true, subtree: true });

/* ---------- avatar and name ---------- */
export const face = p => p.avatar ? `<img data-m="${p.avatar}" alt="">` : p.photo ? `<img src="${p.photo}" alt="">` : ic('user-circle!', 44);
export const av = (p, s = 44, o = {}) => { const d = DECOS[o.deco ?? p.deco]; return `<span class="av" style="--s:${s}px"><span class="av-i">${face(p)}</span>${d?.svg && s >= 34 ? `<svg class="deco" viewBox="0 0 120 120">${d.svg}</svg>` : ''}${o.status === false ? '' : `<i class="st ${p.status}"></i>`}</span>`; };
export const nm = (p, o = {}) => { const n = p.ns || {}, t = esc(p.name) || '&nbsp;', c = n.c || [], plain = !S.set.names; if (plain) return `<span class="nm">${t}</span>`; const k = o.flat ? 'solid' : n.fx || 'solid', vars = k === 'prism' ? PRISM.map((d, i) => `--c${i}:${c[i] || d}`).join(';') : k === 'gradient' ? `--c0:${c[0] || '#5b8cff'};--c1:${c[1] || '#ff5fa8'}` : c[0] ? `--c0:${c[0]}` : ''; return `<span class="nm fx-${k}${c[0] || k !== 'solid' ? '' : ' none-c'}" data-t="${t}" style="${FONTS[n.font]?.css || ''};${o.flat ? '' : vars}">${t}</span>`; };
export const plateBg = p => PLATES[p.plate]?.css ? `<i class="plate ${PLATES[p.plate].cls || ''}" style="${PLATES[p.plate].css}"></i>` : '';
/** you, as people in this hub see you */
export const meIn = h => ({ ...S.me, ...(h && has('ultra') ? S.hubMe[h] : null) });
export const emo = (id, cls = '') => { const e = S.emojis.find(x => x.id === id); return e ? `<img class="emo-c ${cls}" data-m="${e.id}" alt=":${esc(e.name)}:">` : '▫️'; };
export const emoji = t => t?.startsWith(':') ? emo(t.slice(1)) : esc(t || '');
/** **bold** *italic* __under__ ~~strike~~ `code` ||spoiler|| > quote, links, and :emoji: */
export function rich(t) {
  const keep = []; let h = esc(t).replace(/`([^`\n]+)`/g, (_, c) => { keep.push(`<code>${c}</code>`); return `\u0001${keep.length - 1}\u0001`; });
  h = h.replace(/&#60;:(\w+)&#62;/g, (_, id) => emo(id)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/__(.+?)__/g, '<u>$1</u>').replace(/\*(.+?)\*/g, '<i>$1</i>').replace(/~~(.+?)~~/g, '<s>$1</s>').replace(/\|\|(.+?)\|\|/g, '<button type="button" class="spoil" aria-label="Spoiler, tap to show"><span>$1</span></button>').replace(/(^|\n)&#62; ?([^\n]*)/g, '$1<q>$2</q>').replace(/(^|\n)# ([^\n]*)/g, '$1<strong class="h">$2</strong>').replace(/\bhttps?:\/\/[^\s<]+/g, u => `<a href="${u}" target="_blank" rel="noopener noreferrer">${u}</a>`);
  return h.replace(/\n/g, '<br>').replace(/\u0001(\d+)\u0001/g, (_, i) => keep[i]);
}
document.addEventListener('click', e => { const s = e.target.closest?.('.spoil'); if (s) { s.classList.add('open'); e.stopPropagation(); } }, true);
/** is this on your plan? if not, say so and offer the plans */
let onPlans = () => {}; export const setPlans = f => { onPlans = f; };
export const gate = (tier, what) => has(tier) || (toast(`${what} ${/s$/.test(what) ? 'come' : 'comes'} with ${PLANS[tier].name}`, 'crown', 'Plans', () => onPlans()), false);
export const tier = t => has(t) ? '' : `<em class="tier t-${t}">${t === 'plus' ? 'RB+' : 'Ultra'}</em>`;

export const STATUS = { online: 'Online', idle: 'Idle', dnd: 'Do not disturb', offline: 'Invisible' };

/* ---------- safety ---------- */
const BAD = /\b(fuck\w*|shit\w*|bitch\w*|cunt\w*|nigg\w*|fag\w*|porn\w*|nude\w*)\b/gi, PII = /(\+?\d[\d\s().-]{7,}\d)|([\w.+-]+@[\w-]+\.\w+)|(https?:\/\/\S+)/i;
export const clean = t => S.set.restricted || isKid() ? t.replace(BAD, w => '•'.repeat(w.length)) : t;
export function okToSend(t) { if (isKid() && PII.test(t)) { toast('Keep phone numbers, emails and links private', 'shield-check'); return false; } return true; }

/* ---------- toasts ---------- */
export function toast(msg, icon = 'check', act, fn) {
  const t = el(`<div class="toast" role="status">${ic(icon, 20)}<span>${esc(msg)}</span>${act ? `<button>${esc(act)}</button>` : ''}</div>`);
  $$('#toasts .toast').forEach(x => x.remove()); $('#toasts').append(t); const end = () => { t.classList.add('out'); setTimeout(() => t.remove(), 260); };
  if (act) $('button', t).onclick = () => { end(); fn(); }; setTimeout(end, act ? 4200 : 2400);
}

/* ---------- pages ---------- */
const stack = []; let base = null; const still = () => !S.set.motion;
export const top = () => stack.at(-1) || base;
export function setBase(s) { if (base === s) return; if (!stack.length) base?.hide?.(); base = s; if (!stack.length) s.show?.(); }
const SPRING = CSS.supports('transition-timing-function', 'linear(0,1)') ? EASE.smooth : 'cubic-bezier(.32,.72,0,1)', BOUNCE = CSS.supports('transition-timing-function', 'linear(0,1)') ? EASE.soft : SPRING;
const anim = (n, k, o) => { const a = n.animate(k, { duration: still() ? 1 : 560, easing: SPRING, fill: 'both', ...o, ...(still() ? { duration: 1 } : {}) }); return a.finished.then(() => a.cancel()).catch(() => {}); };
const rectOf = f => { const a = $('#app').getBoundingClientRect(), r = f?.isConnected && f.getBoundingClientRect(); if (!r || r.bottom < a.top || r.top > a.bottom) return null; return { t: r.top - a.top, l: r.left - a.left, r: a.right - r.right, b: a.bottom - r.bottom }; };
const inset = r => `inset(${Math.max(0, r.t)}px ${Math.max(0, r.r)}px ${Math.max(0, r.b)}px ${Math.max(0, r.l)}px round 18px)`, FULL = 'inset(0px 0px 0px 0px round 0px)';
export function push(s, o = {}) {
  const prev = top(), under = prev.el; prev.hide?.(); document.activeElement?.blur?.(); s.o = o; s.el.classList.add('page'); s.el.setAttribute('role', 'region'); stack.push(s); $('#pages').append(s.el); $('#app').classList.add('pushed');
  const r = rectOf(o.from); s.show?.();
  const p = r ? anim(s.el, [{ clipPath: inset(r), opacity: .4 }, { opacity: 1, offset: .3 }, { clipPath: FULL, opacity: 1 }], { duration: 600, easing: BOUNCE })
    : o.up ? anim(s.el, [{ transform: 'translateY(100%)' }, { transform: 'none' }])
    : Promise.all([anim(s.el, [{ transform: 'translateX(100%)' }, { transform: 'none' }]), anim(under, [{ transform: 'none', filter: 'none' }, { transform: 'translateX(-24%)', filter: 'brightness(.8)' }])]);
  return p.then(() => { if (top() === s) under.classList.add('under'); s.ready?.(); });
}
export async function pop() {
  if (stack.length === 0) return false; const s = stack.pop(), next = top(); next.el.classList.remove('under'); s.hide?.(); document.activeElement?.blur?.(); if (!stack.length) $('#app').classList.remove('pushed');
  const r = rectOf(s.o.from); next.show?.(); s.el.style.pointerEvents = 'none'; const x = s.dragX || 0;
  await (r && !x ? anim(s.el, [{ clipPath: FULL, opacity: 1 }, { opacity: 1, offset: .6 }, { clipPath: inset(r), opacity: 0 }], { duration: 380 }) : s.o.up && !x ? anim(s.el, [{ transform: 'none' }, { transform: 'translateY(100%)' }], { duration: 360 })
    : Promise.all([anim(s.el, [{ transform: `translateX(${x}px)` }, { transform: 'translateX(100%)' }], { duration: 340 }), anim(next.el, [{ transform: 'translateX(-24%)', filter: 'brightness(.8)' }, { transform: 'none', filter: 'none' }], { duration: 340 })]));
  s.el.remove(); s.gone?.(); return true;
}
export async function popAll() { while (stack.length > 1) { const s = stack.splice(-2, 1)[0]; s.el.remove(); s.gone?.(); } if (stack.length) await pop(); }
export function back() { if (sheets.length) { sheets.at(-1).close(); return true; } if (stack.length) { if (top().back?.()) return true; pop(); return true; } return false; }
// swipe from the left edge to go back
export function edgeSwipe() {
  let s, x0, y0, on; const a = $('#app');
  a.addEventListener('pointerdown', e => { const x = e.clientX - a.getBoundingClientRect().left; if (e.pointerType !== 'mouse' && x < 22 && stack.length && !sheets.length) { s = top(); x0 = e.clientX; y0 = e.clientY; on = false; } });
  addEventListener('pointermove', e => { if (!s) return; const d = e.clientX - x0; if (!on) { if (Math.abs(e.clientY - y0) > 14) return s = null; if (d < 8) return; on = true; } s.dragX = Math.max(0, d); s.el.style.transform = `translateX(${s.dragX}px)`; });
  const end = () => { if (!s) return; const p = s; s = null; p.el.style.transform = ''; if (on && p.dragX > 90) pop(); else if (on) { anim(p.el, [{ transform: `translateX(${p.dragX}px)` }, { transform: 'none' }]); p.dragX = 0; } }; addEventListener('pointerup', end); addEventListener('pointercancel', end);
}

/* ---------- sheets ---------- */
const sheets = [];
export function sheet(body, o = {}) {
  const prev = document.activeElement, w = el(`<div class="sheet-w ${o.cls || ''}"><div class="scrim"></div><section class="sheet" role="dialog" aria-modal="true" aria-label="${esc(o.title || 'Options')}" tabindex="-1"><header class="grab"><i></i>${o.title ? `<h2>${esc(o.title)}</h2>` : ''}</header></section></div>`), p = $('.sheet', w);
  p.append(body); $('#sheets').append(w); let shut = false;
  const api = { el: p, close() { if (shut) return; shut = true; sheets.splice(sheets.indexOf(api), 1); w.style.pointerEvents = 'none'; o.onClose?.(); const y = drag || 0; anim($('.scrim', w), [{ opacity: 1 }, { opacity: 0 }], { duration: 260 }); anim(p, [{ transform: `translateY(${y}px)` }, { transform: 'translateY(105%)' }], { duration: 300 }).then(() => w.remove()); prev?.isConnected && prev.focus?.({ preventScroll: true }); } };
  sheets.push(api); anim($('.scrim', w), [{ opacity: 0 }, { opacity: 1 }], { duration: 300 }); anim(p, [{ transform: 'translateY(100%)' }, { transform: 'none' }], { duration: 640, easing: BOUNCE }); p.focus({ preventScroll: true });
  $('.scrim', w).onclick = api.close; let drag = 0, y0 = null; const g = $('.grab', w);
  g.onpointerdown = e => { y0 = e.clientY; g.setPointerCapture(e.pointerId); }; g.onpointermove = e => { if (y0 === null) return; drag = Math.max(0, e.clientY - y0); p.style.transform = `translateY(${drag}px)`; o.onDrag?.(drag); };
  g.onpointerup = g.onpointercancel = () => { if (y0 === null) return; y0 = null; if (drag > 90) { p.style.transform = ''; return api.close(); } const d = drag; drag = 0; p.style.transform = ''; d && anim(p, [{ transform: `translateY(${d}px)` }, { transform: 'none' }]); o.onDrag?.(0); };
  return api;
}
export function menu(items, title) {
  const b = el(`<div class="menu">${items.filter(Boolean).map((x, i) => `<button data-i="${i}" class="${x.danger ? 'danger' : ''}">${ic(x.icon, 22)}<span>${esc(x.label)}${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</span>${x.on ? ic('check', 20) : ''}</button>`).join('')}</div>`), list = items.filter(Boolean);
  pill(b); const s = sheet(b, { title }); b.onclick = e => { const t = e.target.closest('[data-i]'); if (t) { s.close(); list[t.dataset.i].fn?.(); } }; return s;
}
export function ask({ title, text, ok = 'Done', danger, input, value = '', ph = '', max = 60 }) {
  return new Promise(res => { const b = el(`<form class="ask"><p>${esc(text || '')}</p>${input ? `<input id="ask-in" maxlength="${max}" value="${esc(value)}" placeholder="${esc(ph)}" aria-label="${esc(title)}" autocomplete="off">` : ''}<button class="btn ${danger ? 'bad' : ''}">${esc(ok)}</button><button type="button" class="btn ghost">Cancel</button></form>`); let out = null;
    const s = sheet(b, { title, onClose: () => res(out) }); $('.ghost', b).onclick = s.close; b.onsubmit = e => { e.preventDefault(); const v = input ? $('input', b).value.trim() : true; if (input && !v) return; out = v; s.close(); }; if (input) setTimeout(() => $('input', b).focus(), 80); });
}
export const head = (title, right = '', sub = '') => `<header class="bar">${btn('back', 'caret-left', 'Back')}<div class="bar-t"><h1>${esc(title)}</h1>${sub ? `<small>${esc(sub)}</small>` : ''}</div>${right}</header>`;
export const seg = (id, items, cur) => `<div class="seg" role="tablist" id="${id}" style="--n:${items.length};--i:${items.findIndex(x => x[0] === cur)}"><i></i>${items.map(([k, l]) => `<button role="tab" data-v="${k}" aria-selected="${k === cur}">${esc(l)}</button>`).join('')}</div>`;
export function onSeg(root, f) { root.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (!b) return; const a = $$('[data-v]', root); a.forEach(x => x.setAttribute('aria-selected', x === b)); root.style.setProperty('--i', a.indexOf(b)); f(b.dataset.v); }); }


/** one highlight that glides to whatever your finger is on */
export function pill(box, sel = 'button') {
  const p = el('<i class="glide"></i>'); box.prepend(p); const to = b => { if (!b || !box.contains(b)) return; const first = !p.classList.contains('on'); if (first) p.style.transition = 'none'; p.style.transform = `translate(${b.offsetLeft}px,${b.offsetTop}px)`; p.style.width = b.offsetWidth + 'px'; p.style.height = b.offsetHeight + 'px'; if (first) { p.offsetWidth; p.style.transition = ''; } p.classList.add('on'); };
  const at = e => document.elementFromPoint(e.clientX, e.clientY)?.closest(sel); let cur; box.addEventListener('pointermove', e => { const b = at(e); if (b && b !== cur && box.contains(b)) { cur = b; to(b); if (e.pointerType !== 'mouse') buzz(4); } }); box.addEventListener('pointerdown', e => to(cur = at(e))); box.addEventListener('pointerleave', () => { p.classList.remove('on'); cur = null; }); return to;
}
/** a button that opens into a menu and folds back into itself */
export function morph(from, items) {
  const a = $('#app').getBoundingClientRect(), r = from.getBoundingClientRect(), W = Math.min(264, a.width - 32), w = el(`<div class="morph"><div class="scrim clear"></div><div class="morph-b" role="menu" style="width:${W}px">${items.map((x, i) => `<button role="menuitem" data-i="${i}">${ic(x.icon, 24)}<span>${esc(x.label)}${x.sub ? `<small>${esc(x.sub)}</small>` : ''}</span></button>`).join('')}</div></div>`), b = $('.morph-b', w); $('#sheets').append(w); const H = b.offsetHeight, cx = r.left - a.left + r.width / 2, left = Math.max(16, Math.min(a.width - W - 16, cx - W / 2)), bottom = a.bottom - r.bottom; b.style.left = left + 'px'; b.style.bottom = bottom + 'px';
  const x = cx - left - r.width / 2, shut = `inset(${H - r.height}px ${W - x - r.width}px 0px ${x}px round ${r.height / 2.2}px)`, open = `inset(0px 0px 0px 0px round 30px)`; from.style.opacity = 0; buzz(12); pill(b); anim(b, [{ clipPath: shut }, { clipPath: open }], { duration: 620, easing: BOUNCE }); anim($('.scrim', w), [{ opacity: 0 }, { opacity: 1 }], { duration: 250 }); $$('button', b).forEach((q, i, l) => anim(q, [{ opacity: 0, transform: 'translateY(26px) scale(.9)', filter: 'blur(6px)' }, { opacity: 1, transform: 'none', filter: 'none' }], { duration: 480, delay: still() ? 0 : 40 + (l.length - i) * 32, easing: BOUNCE }));
  let done = false; const api = { close() { if (done) return Promise.resolve(); done = true; sheets.splice(sheets.indexOf(api), 1); w.style.pointerEvents = 'none'; $$('button', b).forEach(q => anim(q, [{ opacity: 1 }, { opacity: 0 }], { duration: 110 })); anim($('.scrim', w), [{ opacity: 1 }, { opacity: 0 }], { duration: 240 }); return anim(b, [{ clipPath: open }, { clipPath: shut }], { duration: 300, easing: 'cubic-bezier(.3,0,.1,1)' }).then(() => { from.style.opacity = ''; w.remove(); }); } }; sheets.push(api); $('.scrim', w).onclick = api.close; b.onclick = e => { const t = e.target.closest('[data-i]'); if (t) api.close().then(() => items[t.dataset.i].fn()); }; $('button', b).focus({ preventScroll: true });
}
