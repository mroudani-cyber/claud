// The whole site: rankings, server, news, team, client. Data comes from the CMCPvP server (/api) and data.js; nothing is made up.
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const T = 'https://assets.mcasset.cloud/1.21.11/assets/minecraft/textures/', D = window.CMDATA || {};
const norm = n => String(n || '').toLowerCase().replace(/[^a-z0-9_]/g, '');

/* ---------- the real items */
const ITEM = { sword: 'diamond_sword', axe: 'diamond_axe', mace: 'mace', crystal: 'end_crystal', uhc: 'golden_apple', nethpot: 'netherite_helmet', sumo: 'stick', spear_mace: 'netherite_spear', diasmp: 'diamond_chestplate', smp: 'ender_pearl', cart: 'tnt_minecart', creeper: 'creeper_spawn_egg', bow: 'bow', trident: 'trident', nodebuff: 'blaze_powder', builduhc: 'lava_bucket', combo: 'pufferfish', gapple: 'golden_apple' };
const TINT = { pot: ['splash_potion', 'potion_overlay', '#f82423'], boxing: ['leather_chestplate', 'leather_chestplate', '#d3202f'] };   // the game colours these two while it draws them
const img = p => `<img class="it" src="${p.startsWith('assets') ? p : T + p + '.png'}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">`;
const item = id => {
  const t = TINT[id], k = CM.kits.find(x => x.id === id);
  if (t) { const u = `url(${T}item/${t[1]}.png)`; return `<span class="it tint"><img class="it" src="${T}item/${t[0]}.png" alt="" onerror="this.style.visibility='hidden'"><b style="background-image:${u};background-color:${t[2]};-webkit-mask-image:${u};mask-image:${u}"></b></span>`; }
  if (id === 'shield' || id === 'customsmp') return img(`assets/items/${id}.png`);
  return ITEM[id] ? img('item/' + ITEM[id]) : `<img class="it" src="${k && k.icon ? CM.texture(k.icon) : T + 'item/iron_sword.png'}" alt="" onerror="this.style.visibility='hidden'">`;
};
$$('.b.go').forEach(b => { if (!b.querySelector('span')) b.innerHTML = '<span>' + b.innerHTML + '</span>'; });
$$('[data-i]').forEach(e => e.innerHTML = img(e.dataset.i));

/* ---------- small things */
const NAV = [['rankings', 'Rankings', 'item/diamond_sword'], ['server', 'Server', 'item/compass_00'], ['news', 'News', 'item/writable_book'], ['team', 'Team', 'item/name_tag'], ['client', 'Client', 'item/spyglass']];
$('#nav').innerHTML = NAV.map(([v, n]) => `<a class="b" href="#${v}" data-v="${v}">${n}</a>`).join('');
$('#hot').innerHTML = NAV.map(([v, n, i]) => `<a href="#${v}" data-v="${v}">${img(i)}${n.replace("Rankings", "Ranks")}</a>`).join('');
$$('[data-discord]').forEach(e => e.href = CM.discord);
$('#cby').textContent = CM.client.by; $('#cdl').href = $('#addl').href = CM.client.download; $('#cdc').href = CM.client.discord; $('#cvid').href = 'https://www.youtube.com/watch?v=' + CM.client.video;
let tt; const toast = (html, ms, x) => { const t = $('#toast'); clearTimeout(tt); t.hidden = true; void t.offsetWidth; t.innerHTML = html + (x ? '<button class="x" aria-label="Close">×</button>' : ''); t.hidden = false; if (ms) tt = setTimeout(() => t.hidden = true, ms); };
$('#toast').addEventListener('click', e => { if (e.target.closest('a,button')) $('#toast').hidden = true; });
$$('[data-addr]').forEach(b => { b.querySelector('span').textContent = CM.ip ? 'Copy the IP' : 'Get the IP'; b.addEventListener('click', async () => {
  if (!CM.ip) return void window.open(CM.discord, '_blank', 'noopener');
  try { await navigator.clipboard.writeText(CM.ip); } catch { } toast(`${img('item/name_tag')}<span><b>Address copied</b>${esc(CM.ip)}</span>`, 3500); }); });
const get = async p => { const c = new AbortController(), t = setTimeout(() => c.abort(), 8000); try { const r = await fetch(p, { signal: c.signal }); if (!r.ok) throw 0; return await r.json(); } finally { clearTimeout(t); } };

/* ---------- rankings */
const points = t => t ? (16 - CM.tiers.indexOf(t)) * 10 : 0, tag = t => t ? `<span class="t t${t[2]}">${t}</span>` : '<span class="t">–</span>';
const label = t => { const l = t && t.index >= 0 && t.label ? String(t.label).toUpperCase().replace(/\s+/g, '') : ''; return CM.tiers.includes(l) ? l : null; };
const kitName = id => (CM.kits.find(k => k.id === id) || { name: id }).name;
let P = [], ready = false, kit = '', was = '';
const load = async () => {
  if (!CM.api) return;
  try {
    const kd = await get(CM.api + '/api/kits'), ks = (Array.isArray(kd) ? kd : kd.kits || []).map(k => ({ api: k.id, id: (CM.kits.find(c => norm(c.id) === norm(k.id) || norm(c.name) === norm(k.name)) || { id: norm(k.id) }).id }));
    const all = await get(CM.api + '/api/boards'), now = JSON.stringify(all); if (now === was) return; was = now;
    const m = new Map();
    ks.forEach(k => { const b = all[k.api] || []; (Array.isArray(b) ? b : b.entries || b.players || []).forEach(e => {
      if (!e || !e.name) return; const g = m.get(norm(e.name)) || { name: e.name, kits: {}, tier: null, elo: 0 }, t = label(e.tier);
      g.kits[k.id] = { tier: t, elo: +e.elo || 0, wins: +e.wins || 0, losses: +e.losses || 0 };
      if (t && (!g.tier || points(t) > points(g.tier))) g.tier = t; g.elo = Math.max(g.elo, +e.elo || 0); m.set(norm(e.name), g); }); });
    P = [...m.values()]; ready = true; rows();
  } catch { }
};
const head = (n, s = 64) => `<img class="hd" src="https://mc-heads.net/avatar/${encodeURIComponent(n)}/${s}" alt="" loading="lazy" onerror="this.onerror=null;this.src='https://mc-heads.net/avatar/MHF_Steve/${s}'">`;
const ranked = () => P.filter(g => kit ? g.kits[kit] && g.kits[kit].tier : g.tier).sort(kit ? (a, b) => points(b.kits[kit].tier) - points(a.kits[kit].tier) || b.kits[kit].elo - a.kits[kit].elo : (a, b) => points(b.tier) - points(a.tier) || b.elo - a.elo || a.name.localeCompare(b.name));
const rows = () => {
  $('#title').textContent = kit ? kitName(kit) : 'Overall';
  const all = ranked().map((g, i) => ({ g, i })), q = norm($('#q').value), l = all.filter(x => !q || norm(x.g.name).includes(q)).slice(0, 100);
  $('#q').hidden = !P.length;
  if (!l.length) { $('#rows').innerHTML = `<div class="none"><div class="em" aria-hidden="true">${'<i class="slot"></i>'.repeat(18)}</div><p>${q && all.length ? 'No ranked player with that name.' : !CM.open && !P.length ? 'The servers aren’t open yet. Rankings start with the first ranked fight.' : ready ? 'No one is ranked here yet.' : 'The game server isn’t answering. Rankings come back when it does.'}</p></div>`; return; }
  $('#rows').innerHTML = `<div class="th"><span>#</span><span></span><span>Player</span><span></span><span>Tier</span><span>${kit ? 'Elo' : 'Points'}</span></div><div>${l.map(({ g, i }) => { const e = kit ? g.kits[kit] : g; return `<button class="row" data-p="${esc(g.name)}"><span class="n">${i + 1}</span>${head(g.name)}<span class="nm">${esc(g.name)}</span><span class="ks">${Object.keys(g.kits).filter(k => g.kits[k].tier).slice(0, 8).map(item).join('')}</span>${tag(e.tier)}<span class="p">${kit ? e.elo : points(g.tier)}</span></button>`; }).join('')}</div>`;
};
$('#tabs').innerHTML = [{ id: '', name: 'Overall' }, ...CM.kits].map(k => `<button class="slot${k.id ? '' : ' on'}" role="tab" data-k="${k.id}" title="${esc(k.name)}" aria-label="${esc(k.name)}" aria-selected="${!k.id}">${k.id ? item(k.id) : img('item/nether_star')}</button>`).join('');
const pick = k => { kit = k; $$('#tabs button').forEach(b => { const on = b.dataset.k === k; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); }); rows(); };
$('#tabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick(b.dataset.k); });
$('#q').addEventListener('input', rows);
$('#tiers').innerHTML = `<table class="tt">${[1, 2, 3, 4, 5].map(n => `<tr>${['HT', 'MT', 'LT'].map(r => `<td>${tag(r + n)}${points(r + n)}</td>`).join('')}</tr>`).join('')}</table><p style="margin-top:12px">High, Mid and Low of tiers 1 to 5. Overall uses your best kit.</p>`;
$('#rows').addEventListener('click', e => { const b = e.target.closest('[data-p]'); if (!b) return; const g = P.find(x => x.name === b.dataset.p); if (!g) return; const d = $('#pl');
  d.innerHTML = `<div class="gui"><button class="x" data-x aria-label="Close">×</button><div class="pp"><div class="bd"><img src="https://mc-heads.net/body/${encodeURIComponent(g.name)}/250" alt="" onerror="this.onerror=null;this.src='https://mc-heads.net/body/MHF_Steve/250'"></div><div><h2>${esc(g.name)}</h2><p>${tag(g.tier)} ${points(g.tier)} points</p><ul>${Object.entries(g.kits).sort((a, c) => points(c[1].tier) - points(a[1].tier)).map(([k, v]) => `<li><i class="slot">${item(k)}</i><span>${v.tier || 'Unranked'}, ${v.elo} elo<small>${v.wins} won, ${v.losses} lost</small></span></li>`).join('')}</ul></div></div></div>`; d.showModal(); });
$$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-x]')) d.close(); }));

/* ---------- server */
const NET = {}; let up = null;
const bars = ms => ms == null ? 0 : ms < 60 ? 5 : ms < 110 ? 4 : ms < 160 ? 3 : ms < 220 ? 2 : 1, sig = n => `<img src="${T}gui/sprites/icon/${n ? 'ping_' + n : 'ping_unknown'}.png" alt="" onerror="this.style.visibility='hidden'">`;
const line = (s, name) => { const n = NET[s.id] || {}, on = n.up; return `<img class="ic" src="assets/brand/icon-192.png" alt=""><div><b>${esc(name)}</b><p>${s.motd}</p></div><span class="st">${on ? `${n.online || 0} online` : CM.open ? 'Offline' : 'Opening soon'}${sig(on ? 5 : 0)}</span>`; };
const servers = () => { $('#list').innerHTML = CM.servers.map(s => `<div>${line({ ...s, motd: s.place === s.name ? 'Ranked and casual duels' : esc(s.place) + ', ranked and casual duels' }, 'CMCPVP ' + s.name)}</div>`).join('');
  const on = Object.values(NET).filter(n => n.up); $('#entry').innerHTML = `<img class="ic" src="assets/brand/icon-192.png" alt=""><div><b>CMCPVP</b><p>Minecraft PvP practice, 1.8 to 1.21, cracked and premium</p></div><span class="st">${on.length ? on.reduce((a, n) => a + (n.online || 0), 0) + ' online' : CM.open ? 'Offline' : 'Opening soon'}${sig(on.length ? 5 : 0)}</span>`; };
const REG = { 'Europe': [50, 10], 'North America': [40, -98], 'South America': [-15, -60], 'Middle East': [27, 45], 'Africa': [5, 15], 'Asia': [35, 105], 'Oceania': [-25, 134] }, rad = x => x * Math.PI / 180;
const km = (a, b) => 6371 * Math.acos(Math.min(1, Math.sin(rad(a[0])) * Math.sin(rad(b[0])) + Math.cos(rad(a[0])) * Math.cos(rad(b[0])) * Math.cos(rad(a[1] - b[1]))));
$('#ping').innerHTML = Object.entries(REG).map(([n, c]) => { const [ms, s] = CM.servers.map(s => [Math.round(km(c, [s.lat, s.lon]) * .014 + 12), s]).sort((a, b) => a[0] - b[0])[0]; return [ms, `<tr><td>${n}</td><td>${esc(s.place)}</td><td>${ms} ms${sig(bars(ms))}</td></tr>`]; }).sort((a, b) => a[0] - b[0]).map(x => x[1]).join('');
const status = async () => { try { const n = await get(CM.api + '/api/network'); (n.regions || []).forEach(r => NET[r.id] = r); } catch { try { const s = await get(CM.status); NET.eu = { up: !!s.online, online: s.players?.online || 0 }; } catch { } } servers(); };
if (CM.rules && CM.rules.length) $('#rules').innerHTML = CM.rules.slice(0, 7).map(r => `<li>${esc(r.title)}</li>`).join('');
$('#kits').innerHTML = CM.kits.map(k => `<button class="slot" data-k="${k.id}" aria-label="${esc(k.name)}">${item(k.id)}</button>`).join('');
const tip = id => { const k = CM.kits.find(x => x.id === id); $$('#kits .slot').forEach(b => b.classList.toggle('on', b.dataset.k === id)); $('#kitname').innerHTML = `${esc(k.name)}<small>${esc(k.tag)}</small>`; }; tip(CM.kits[0].id);
['mouseover', 'focusin', 'click'].forEach(ev => $('#kits').addEventListener(ev, e => { const b = e.target.closest('.slot'); if (b) tip(b.dataset.k); }));
$('#goal').textContent = CM.goal;
const members = n => { $('#xpn').textContent = n + ' / ' + CM.goal; const bar = $('.xp div'); bar.style.setProperty('--xw', (bar.clientWidth || 440) + 'px'); $('#xpb').style.width = Math.min(100, n / CM.goal * 100) + '%'; };
let mem = (D.players || []).length + 1;

/* ---------- news and team */
const tidy = s => String(s || '').replace(/[\u200b-\u200f\u2060-\u2064\ufeff]/g, '').replace(/<[@#:a][^>\s]*>?|<\d{6,}>?/g, 'our Discord').replace(/https?:\/\/\S+/g, '').replace(/^\s*@\S+( Ping)?\s*/i, '').replace(/@(\w+) Ping/g, 'the $1 role').replace(/^[\s\-•*]+/, '').replace(/\s+/g, ' ').trim();
const cap = s => s && s[0].toUpperCase() + s.slice(1), day = d => new Date(d + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
$('#news').innerHTML = [...(CM.news || []), ...(D.news || [])].filter(n => !(CM.hideNews || []).some(x => x.test(n.title))).map(n => ({ ...n, title: cap(tidy(n.title)), body: cap(tidy(n.body)) })).filter(n => n.body || n.title.split(' ').length > 1).sort((a, b) => String(b.date).localeCompare(a.date)).map(n => `<article class="gui post"><time>${esc(day(n.date))}</time>${n.title.length > 70 ? `<p>${esc(n.title)}</p>` : `<h2>${esc(n.title)}</h2>`}${n.body ? `<p>${esc(n.body)}</p>` : ''}</article>`).join('') || '<div class="gui">No posts yet.</div>';
const team = async () => {
  let l; try { l = await get(CM.api + '/api/staff'); if (!Array.isArray(l)) throw 0; l.sort((a, b) => b.rank.weight - a.rank.weight); }
  catch { const o = D.staff || []; l = (D.players || []).map(p => ({ ...p, is: o.find(r => p.badges.includes(r)) })).filter(p => p.is).sort((a, b) => o.indexOf(a.is) - o.indexOf(b.is)).map(p => ({ ...p, rank: { label: p.is } })); }
  $('#team').innerHTML = l.map(m => { const r = cap(String(m.rank.label).toLowerCase()), i = m.id ? (m.avatar ? `https://cdn.discordapp.com/avatars/${m.id}/${m.avatar}.png?size=128` : `https://cdn.discordapp.com/embed/avatars/${Number(BigInt(m.id) >> 22n) % 6}.png`) : `https://mc-heads.net/avatar/${encodeURIComponent(m.name)}/96`; const x = `<img src="${i}" alt="" onerror="this.style.visibility='hidden'"><b>${esc(m.name)}</b><span>${esc(r)}</span>`; return m.id ? `<a class="gui" href="https://discord.com/users/${esc(m.id)}" target="_blank" rel="noopener">${x}</a>` : `<div class="gui m">${x}</div>`; }).join('');
};

/* ---------- pages, and the Matrex ads: a window once per visit, then a toast */
const OLD = { home: 'rankings', tiers: 'rankings', leaderboard: 'rankings', login: 'rankings' }; let cur = '';
const show = () => { let v = location.hash.slice(1); v = OLD[v] || v; if (!$(`.view[data-view="${CSS.escape(v)}"]`)) v = 'rankings'; if (v === cur) return; cur = v;
  $$('.view').forEach(s => s.hidden = s.dataset.view !== v); $$('[data-v]').forEach(a => { a.classList.toggle('on', a.dataset.v === v); a.dataset.v === v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  document.title = (NAV.find(n => n[0] === v) || [0, 'Apply'])[1] + ' | CMCPVP'; scrollTo(0, 0); if (v === 'server') members(mem); if (v === 'team') team(); if (v === 'apply') APPLY.open($('#form')); };
addEventListener('hashchange', show); show();
const S = sessionStorage, later = (fn, ms) => setTimeout(() => ['client', 'apply'].includes(cur) || document.hidden || $('dialog[open]') ? later(fn, 5000) : fn(), ms);
const small = ms => S.getItem('cm_adc') || later(() => { S.setItem('cm_adc', 1); toast('<a href="#client"><img src="assets/brand/matrex.png" alt=""></a><a href="#client"><b>Matrex Client</b>Free client for Windows</a>', 15000, true); }, ms);
$('#ad').addEventListener('close', () => small(9000)); if (S.getItem('cm_ad')) small(6000); else later(() => { S.setItem('cm_ad', 1); $('#ad').showModal(); }, 14000);

rows(); servers(); load(); status(); get('/dinv').then(d => { if (d.approximate_member_count) { mem = d.approximate_member_count; if (cur === 'server') members(mem); } }).catch(() => { });
setInterval(() => { if (document.hidden) return; load(); status(); if (cur === 'apply') APPLY.open($('#form')); if (cur === 'team') team(); }, 30000);
})();
