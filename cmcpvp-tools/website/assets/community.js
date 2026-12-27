// Pages that only work with the game server behind the site: the team, what is being played and the application form.
// They stay hidden on a copy of the site that isn't linked to a server (see CM.api in cm.js).
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const on = !!CM.api;
document.documentElement.classList.toggle('linked', on);
if (!on) { window.COMMUNITY = {}; return; }
const get = async path => { const r = await fetch(CM.api + path, { cache: 'no-store' }); if (!r.ok) throw new Error(r.status); return r.json(); };
const head = (name, size = 96) => `<span class="ava mc"><img src="https://mc-heads.net/avatar/${encodeURIComponent(name)}/${size}" alt="" loading="lazy" onerror="this.src='https://mc-heads.net/avatar/MHF_Steve/${size}'"></span>`;
const icons = root => window.lucide && lucide.createIcons({ nodes: root ? [root] : undefined });
// a rank colour that stays readable: dark text on light colours, white on dark ones
const ink = c => { const m = /^#?([0-9a-f]{6})$/i.exec(c || ''); if (!m) return '#fff'; const n = parseInt(m[1], 16), f = v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; const l = .2126 * f(n >> 16) + .7152 * f(n >> 8 & 255) + .0722 * f(n & 255); return 1.05 / (l + .05) >= (l + .05) / .053 ? '#fff' : '#0a0a0a'; };
const tag = r => `<span class="rktag" style="background:${esc(r.from)};color:${ink(r.from)}">${esc(r.label)}</span>`;
const oops = 'The game server didn’t answer. Try again in a minute.';

/* ---------- the team ---------- */
let teamWas = '';
const face = p => { const def = `https://cdn.discordapp.com/embed/avatars/${Number(BigInt(p.id) >> 22n) % 6}.png`; return `<span class="ava"><img src="${p.avatar ? `https://cdn.discordapp.com/avatars/${p.id}/${p.avatar}.png?size=128` : def}" alt="" loading="lazy" onerror="this.onerror=null;this.src='${def}'"></span>`; };
// everyone with a staff role on our Discord, read live: who loses the role is gone from here within a minute
const cards = list => list.length ? `<div class="cards">${list.map(m => m.id
  ? `<a class="plc" style="text-decoration:none" href="https://discord.com/users/${esc(m.id)}" target="_blank" rel="noopener">${face(m)}<span class="nm">${esc(m.name)}</span>${tag(m.rank)}<span class="sub">${m.ign ? `<i class="dot ${m.online ? 'on' : 'off'}"></i>${m.online ? 'In game now as' : 'In game:'} ${esc(m.ign)}` : 'Message on Discord'}</span></a>`
  : `<div class="plc" data-name="${esc(m.name)}" tabindex="0" role="button">${head(m.name)}<span class="nm">${esc(m.name)}</span>${tag(m.rank)}<span class="sub"><i class="dot ${m.online ? 'on' : 'off'}"></i>${m.online ? 'In game now' : 'Not in game'}</span></div>`).join('')}</div>` : '<div class="emptybox">Nobody has a staff role yet.</div>';
// the list this site was built with, only while the game server is off
const saved = () => { const d = window.CMDATA || {}, order = d.staff || [], cols = d.staffColors || {}; return (d.players || []).map(p => ({ ...p, is: order.find(r => p.badges.includes(r)) })).filter(p => p.is).sort((a, b) => order.indexOf(a.is) - order.indexOf(b.is)).map(p => ({ ...p, ign: '', rank: { label: p.is.toUpperCase(), from: cols[p.is] || '#E3172B', weight: 0 } })); };
const team = async () => {
  let list;
  try { list = await get('/api/staff'); if (!Array.isArray(list)) throw 0; } catch { if (teamWas) return; list = saved(); }
  const now = JSON.stringify(list);
  if (now === teamWas) return; teamWas = now;
  list.sort((a, b) => b.rank.weight - a.rank.weight || a.name.localeCompare(b.name));
  $('#teamList').innerHTML = cards(list);
};

/* ---------- what is happening on the server: fights, results, tournament ---------- */
let arenaWas = '';
const ago = t => { const m = Math.max(0, Date.now() - t) / 60000; return m < 1 ? 'just now' : m < 60 ? `${m | 0} min ago` : m < 1440 ? `${m / 60 | 0} h ago` : `${m / 1440 | 0} d ago`; };
const arena = async () => {
  const box = $('#arenaNow'); if (!box) return;
  try {
    const [l, e] = await Promise.all([get('/api/live'), get('/api/events').catch(() => ({}))]);
    const c = e && e.current, past = (e && e.past) || [], key = JSON.stringify([l.matches, l.feed, c, past, l.queued]);
    if (key === arenaWas) return; arenaWas = key;
    const side = (s, win) => `<span class="fs${win ? ' w' : ''}">${head(s.head, 48)}<span>${esc(s.name)}</span></span>`;
    const fights = l.matches.map(m => `<li class="fight"><span class="kt">${esc(m.kit)}<small>${m.ranked ? 'Ranked' : 'Casual'}, first to ${m.firstTo}</small></span>${side(m.a, m.a.score > m.b.score)}<b>${m.a.score} : ${m.b.score}</b>${side(m.b, m.b.score > m.a.score)}</li>`).join('');
    const feed = l.feed.slice(0, 8).map(f => f.type === 'match' ? `<li><b>${esc(f.winner)}</b> beat <b>${esc(f.loser)}</b>${f.score && f.score !== '0-0' ? ' ' + esc(f.score) : ''}<small>${esc(f.kit)}, ${ago(f.at)}</small></li>` : `<li><b>${esc(f.player)}</b> reached <b>${esc(f.tier)}</b><small>${esc(f.kit)}, ${ago(f.at)}</small></li>`).join('');
    const bracket = c && (c.rounds || []).length ? `<div class="bracket">${c.rounds.map(r => `<div><h4>${esc(r.name)}</h4>${r.pairs.map(p => `<div class="pair${p.live ? ' live' : ''}"><span class="${p.winner && p.winner === p.a ? 'w' : ''}">${esc(p.a || 'Free')}<b>${p.scoreA ?? ''}</b></span><span class="${p.winner && p.winner === p.b ? 'w' : ''}">${esc(p.b || 'Free')}<b>${p.b ? p.scoreB ?? '' : ''}</b></span></div>`).join('')}</div>`).join('')}</div>` : '';
    box.innerHTML = `<div class="nowgrid"><div class="panel"><h3 class="h3">Fighting now</h3>${fights ? `<ul class="fights">${fights}</ul>` : `<p class="muted">No fight is running.${l.queued ? ` ${l.queued} in the queue.` : ' Queue up and be the first.'}</p>`}</div>
      <div class="panel"><h3 class="h3">Last results</h3>${feed ? `<ul class="feed">${feed}</ul>` : '<p class="muted">No fights yet.</p>'}</div></div>
      ${c ? `<div class="panel tour"><h3 class="h3">${esc(c.name)}</h3><p class="muted">${esc(c.kit)}, ${esc(c.format)}, first to ${c.firstTo}. ${c.players} of ${c.max} players. ${esc(c.status)}${c.prize ? ` Prize: ${esc(c.prize)}.` : ''}</p>${bracket}</div>` : ''}
      ${past.length ? `<div class="panel tour"><h3 class="h3">Past champions</h3><ul class="feed">${past.slice(0, 6).map(h => `<li><b>${esc(h.winner)}</b> won ${esc(h.name)}<small>${esc(h.kit)}, against ${esc(h.runnerUp)} in the final, ${new Date(h.at).toLocaleDateString([], { day: 'numeric', month: 'short' })}</small></li>`).join('')}</ul></div>` : ''}`;
  } catch { if (!arenaWas) box.innerHTML = `<div class="emptybox">${oops}</div>`; }
};

// a page that is open keeps itself up to date
const PAGES = { team, apply: () => APPLY.open($('#applyBox')), server: arena };
setInterval(() => { const v = window.APP && APP.view(); if (!document.hidden && PAGES[v]) PAGES[v](); }, 10000);
window.COMMUNITY = PAGES;
})();
