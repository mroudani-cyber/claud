// Pages that only work with the game server behind the site: the team, the ranks and the staff application form.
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
// the hosted site: everyone with a staff role on our Discord (assets/data.js), so it shows without the game server too
const discordTeam = box => {
  const data = window.CMDATA || {}, order = data.staff || [], is = p => order.filter(r => p.badges.includes(r));
  const list = (data.players || []).map(p => ({ ...p, is: is(p) })).filter(p => p.is.length).sort((a, b) => order.indexOf(a.is[0]) - order.indexOf(b.is[0]) || a.name.localeCompare(b.name));
  box.innerHTML = list.length ? `<div class="cards">${list.map(p => `<a class="plc" style="text-decoration:none" href="https://discord.com/users/${esc(p.id)}" target="_blank" rel="noopener">${face(p)}<span class="nm">${esc(p.name)}</span><span class="rktag" style="background:var(--r);color:#fff">${esc(p.is[0])}</span><span class="sub">${esc(p.is.slice(1).join(', ') || 'Message on Discord')}</span></a>`).join('')}</div>` : '<div class="emptybox">Nobody has a staff role yet.</div>';
};
const team = async () => {
  const box = $('#teamList');
  if (!window.CM_LIVE) { if (!teamWas) { teamWas = 'discord'; discordTeam(box); } return; }
  try {
    const list = await get('/api/staff'), now = JSON.stringify(list);
    if (now === teamWas) return; teamWas = now;
    list.sort((a, b) => b.rank.weight - a.rank.weight || a.name.localeCompare(b.name));
    box.innerHTML = list.length ? `<div class="cards">${list.map(m => `<div class="plc" data-name="${esc(m.name)}" tabindex="0" role="button">${head(m.name)}<span class="nm">${esc(m.name)}</span>${tag(m.rank)}<span class="sub"><i class="dot ${m.online ? 'on' : 'off'}"></i>${m.online ? 'In game now' : 'Not in game'}</span></div>`).join('')}</div>` : '<div class="emptybox">Nobody has a staff rank yet.</div>';
  } catch { if (!teamWas) box.innerHTML = `<div class="emptybox">${oops}</div>`; }
};

/* ---------- ranks ---------- */
let ranksWas = '';
const ranks = async () => {
  const box = $('#rankList');
  try {
    const r = await get('/api/ranks'), now = JSON.stringify(r);
    if (now === ranksWas) return; ranksWas = now;
    const link = r.storeLink || CM.discord;
    const sold = r.store.filter(k => k.price).sort((a, b) => a.weight - b.weight), earned = r.store.filter(k => !k.price);
    box.innerHTML = (sold.length ? `<div class="rkgrid">${sold.map(k => `<article class="rkcard"><header>${tag(k)}<b>${esc(k.price)}</b></header>${k.description ? `<p>${esc(k.description)}</p>` : ''}${k.perks.length ? `<ul>${k.perks.map(p => `<li><i data-lucide="check"></i><span>${esc(p)}</span></li>`).join('')}</ul>` : ''}<a class="btn r" href="${esc(link)}" target="_blank" rel="noopener">Get ${esc(k.label)}</a></article>`).join('')}</div>` : '<div class="emptybox">No ranks are for sale right now.</div>')
      + (earned.length ? `<div class="panel tour"><h3 class="h3">Not for sale</h3><p class="muted" style="margin:0">You get these for what you do on the server.</p><div class="erk">${earned.map(k => `<div>${tag(k)}${k.description ? `<span>${esc(k.description)}</span>` : ''}</div>`).join('')}</div></div>` : '');
    icons(box);
  } catch { if (!ranksWas) box.innerHTML = `<div class="emptybox">${oops}</div>`; }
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

/* ---------- the application form: one question at a time ---------- */
const DRAFT = 'cm_apply', CODE = 'cm_apply_code';
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { } } };
const KEY = new URLSearchParams(location.search).get('apply') || '';
let F = null, at = 0, dir = 1, D = { position: '', name: '', answers: {} }, sending = false;
try { D = { ...D, ...JSON.parse(store.get(DRAFT) || '{}') }; } catch { }
const keep = () => store.set(DRAFT, JSON.stringify(D));
const steps = () => {
  const s = [{ kind: 'position' }]; if (!F.you) s.push({ kind: 'name' });
  F.questions.filter(q => !q.for || !q.for.length || q.for.includes(D.position)).forEach(q => s.push({ kind: 'q', q }));
  return [...s, { kind: 'review' }];
};
const value = s => s.kind === 'position' ? D.position : s.kind === 'name' ? D.name : s.q ? D.answers[s.q.id] ?? '' : '';
const problem = s => {
  const v = value(s);
  if (s.kind === 'position') return F.positions.some(p => p.id === v && p.open) ? '' : 'Pick a position first.';
  if (s.kind === 'name') return /^[A-Za-z0-9_.]{3,17}$/.test(v) ? '' : 'Write it the way it shows in game.';
  if (s.kind !== 'q') return '';
  const q = s.q, empty = Array.isArray(v) ? !v.length : !String(v).trim();
  if (empty) return q.required ? (q.type === 'choice' || q.type === 'yesno' || q.type === 'many' ? 'Pick an answer.' : 'This one needs an answer.') : '';
  if (q.type === 'long' && String(v).trim().length < (q.min || 0)) return `A little more, please: ${String(v).trim().length} of ${q.min} letters.`;
  if (q.type === 'number' && !/^-?\d{1,9}$/.test(String(v).trim())) return 'Write a number.';
  return '';
};
const opt = (type, name, val, label, small, checked, off) => `<label class="op${off ? ' off' : ''}"><input type="${type}" name="${name}" value="${esc(val)}" ${checked ? 'checked' : ''} ${off ? 'disabled' : ''}><span class="mk"><i data-lucide="check"></i></span><span class="opt"><b>${esc(label)}</b>${small ? `<small>${esc(small)}</small>` : ''}</span></label>`;
const field = s => {
  const v = value(s);
  if (s.kind === 'position') return `<div class="ops two">${F.positions.map(p => opt('radio', 'v', p.id, p.name, p.open ? p.text : 'Closed right now', v === p.id, !p.open)).join('')}</div>`;
  if (s.kind === 'name') return `<input class="in" id="apV" value="${esc(v)}" maxlength="17" autocomplete="off" spellcheck="false" aria-labelledby="apQ" placeholder="Your name in game">`;
  const q = s.q;
  if (q.type === 'choice') return `<div class="ops">${q.options.map(o => opt('radio', 'v', o, o, '', v === o)).join('')}</div>`;
  if (q.type === 'yesno') return `<div class="ops two">${['Yes', 'No'].map(o => opt('radio', 'v', o, o, '', v === o)).join('')}</div>`;
  if (q.type === 'many') return `<div class="ops">${q.options.map(o => opt('checkbox', 'v', o, o, '', (v || []).includes(o))).join('')}</div>`;
  if (q.type === 'long') return `<textarea class="in" id="apV" rows="6" maxlength="2000" aria-labelledby="apQ" placeholder="Write as you talk">${esc(v)}</textarea>${q.min ? `<span class="cnt" id="apN"></span>` : ''}`;
  return `<input class="in" id="apV" value="${esc(v)}" maxlength="120" ${q.type === 'number' ? 'inputmode="numeric"' : ''} aria-labelledby="apQ" placeholder="Your answer">`;
};
const title = s => s.kind === 'position' ? 'What do you want to do?' : s.kind === 'name' ? 'What’s your Minecraft name?' : s.kind === 'review' ? 'Is everything right?' : s.q.label;
const help = s => s.kind === 'name' ? 'Type /apply in game instead and the form knows it’s you. Those applications are read first.' : s.kind === 'q' ? s.q.help : s.kind === 'review' ? 'Press a line to change it. After sending you can’t.' : '';
const count = s => { const n = $('#apN'); if (n) { const l = String(value(s)).trim().length; n.textContent = l < s.q.min ? `${l} of at least ${s.q.min} letters` : `${l} letters`; n.classList.toggle('ok', l >= s.q.min); } };
const draw = (msg = '') => {
  const box = $('#applyBox'), all = steps(); at = Math.min(at, all.length - 1); const s = all[at];
  const review = s.kind === 'review' ? `<div class="rv">${F.you ? `<div class="ln"><span>Minecraft name</span><b>${esc(F.you.name)}</b></div>` : ''}${all.slice(0, -1).map((x, i) => { const v = value(x), show = x.kind === 'position' ? (F.positions.find(p => p.id === v) || {}).name : Array.isArray(v) ? v.join(', ') : v; return `<button type="button" class="ln${problem(x) ? ' bad' : ''}" data-to="${i}"><span>${esc(x.kind === 'position' ? 'Position' : x.kind === 'name' ? 'Minecraft name' : x.q.label)}</span><b>${esc(show) || '<i>No answer</i>'}</b></button>`; }).join('')}</div>` : field(s);
  box.innerHTML = `<form class="apf" novalidate autocomplete="off"><div class="pg" role="progressbar" aria-valuemin="1" aria-valuemax="${all.length}" aria-valuenow="${at + 1}" aria-label="Step ${at + 1} of ${all.length}"><i style="width:${(at + 1) / all.length * 100}%"></i></div>
    <div class="st"><span>Step ${at + 1} of ${all.length}</span>${F.you ? `<span class="me">${head(F.you.name, 32)}${esc(F.you.name)}, confirmed in game</span>` : ''}</div>
    <fieldset><legend id="apQ">${esc(title(s))}</legend>${help(s) ? `<p class="hp">${esc(help(s))}</p>` : ''}${review}<p class="er" role="alert">${esc(msg)}</p></fieldset>
    <input name="website" tabindex="-1" aria-hidden="true" class="vh" autocomplete="off">
    <div class="ft">${at ? '<button type="button" class="btn g" id="apBack">Back</button>' : '<span></span>'}<button class="btn r" id="apNext">${s.kind === 'review' ? 'Send it' : s.kind === 'q' && !s.q.required && !String(value(s)).trim() ? 'Skip' : 'Next'}</button></div></form>`;
  icons(box);
  const f = $('form', box), next = $('#apNext', box), label = () => { if (s.kind === 'q' && !s.q.required) next.textContent = String(value(s)).trim() ? 'Next' : 'Skip'; };
  const put = v => { if (s.kind === 'position') D.position = v; else if (s.kind === 'name') D.name = v; else D.answers[s.q.id] = v; keep(); $('.er', box).textContent = ''; label(); };
  const inp = $('#apV', box);
  if (inp) { inp.addEventListener('input', () => { put(inp.value); s.kind === 'q' && count(s); }); s.kind === 'q' && count(s); if (matchMedia('(pointer: fine)').matches && dirMoved) inp.focus({ preventScroll: true }); }
  $$('input[name=v]', box).forEach(r => r.addEventListener('change', () => put(r.type === 'checkbox' ? $$('input[name=v]:checked', box).map(x => x.value) : r.value)));
  const go = n => { dir = n > at ? 1 : -1; at = n; dirMoved = true; draw(); const y = box.getBoundingClientRect().top; if (y < 70 || y > innerHeight * .6) scrollTo({ top: scrollY + y - 100, behavior: 'smooth' }); };
  $('#apBack', box)?.addEventListener('click', () => go(at - 1));
  $$('[data-to]', box).forEach(b => b.addEventListener('click', () => go(+b.dataset.to)));
  inp && inp.tagName === 'TEXTAREA' && inp.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) f.requestSubmit(); });
  f.addEventListener('submit', async e => {
    e.preventDefault();
    if (s.kind !== 'review') { const p = problem(s); if (p) { $('.er', box).textContent = p; (inp || $('input[name=v]', box))?.focus(); return; } return go(at + 1); }
    const bad = all.findIndex(x => problem(x)); if (bad >= 0) { go(bad); $('.er', $('#applyBox')).textContent = problem(all[bad]); return; }
    if (sending) return; sending = true; next.disabled = true; next.textContent = 'Sending…';
    try {
      const r = await (await fetch(CM.api + '/api/apply', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ position: D.position, name: D.name, key: KEY, answers: D.answers, website: f.website.value }) })).json();
      if (r.error) { const i = r.question ? all.findIndex(x => x.q && x.q.id === r.question) : -1; if (i >= 0) { go(i); $('.er', $('#applyBox')).textContent = r.error; } else draw(r.error); }
      else { store.set(CODE, r.code); store.set(DRAFT, null); D = { position: '', name: '', answers: {} }; at = 0; await apply(); }
    } catch { draw(oops + ' Your answers are kept.'); }
    sending = false;
  });
  if (dirMoved && window.gsap && !matchMedia('(prefers-reduced-motion: reduce)').matches) gsap.fromTo($('fieldset', box), { x: 26 * dir, opacity: 0 }, { x: 0, opacity: 1, duration: .32, ease: 'power3.out', clearProps: 'all' });
};
let dirMoved = false, fresh = false;
const day = t => new Date(t).toLocaleDateString([], { day: 'numeric', month: 'long' });
const status = m => {
  const say = { new: ['We have it', `Your application for <b>${esc(m.position)}</b> is in. A person reads it, then you get the answer in game and here.`], accepted: ['You’re in', `Welcome to the team as <b>${esc(m.position)}</b>. Say hi on our Discord, we’ll show you around.`], declined: ['Not this time', `We didn’t accept your application for <b>${esc(m.position)}</b>.${m.again ? ` You can apply again on ${day(m.again)}.` : ''}`] }[m.state];
  $('#applyBox').innerHTML = `<div class="apdone ${m.state}"><ol>${['Sent', 'Being read', 'Answered'].map((t, i) => `<li class="${i === 0 || m.state !== 'new' || i === 1 ? 'on' : ''}${m.state === 'new' && i === 1 ? ' now' : ''}">${t}</li>`).join('')}</ol><h2>${say[0]}</h2><p>${say[1]}</p>${m.note ? `<blockquote>${esc(m.note)}</blockquote>` : ''}
    ${m.state === 'new' && !m.confirmed ? `<p class="hp">Join the server as <b>${esc(m.name)}</b> and type <code>/apply</code> once. That proves the name is yours.</p>` : ''}
    <div class="ft"><a class="btn g" data-discord href="${esc(CM.discord)}" target="_blank" rel="noopener">Our Discord</a>${m.state !== 'new' && !m.again ? '<button class="btn r" id="apAgain">Apply again</button>' : ''}</div></div>`;
  $('#apAgain')?.addEventListener('click', () => { fresh = true; store.set(CODE, null); apply(); });
};
let formWas = '';
const apply = async () => {
  const box = $('#applyBox');
  try {
    const n = await get('/api/apply?key=' + encodeURIComponent(KEY) + '&code=' + encodeURIComponent(store.get(CODE) || '')), now = JSON.stringify(n);
    if (now === formWas && !fresh && box.firstElementChild && !box.querySelector('.emptybox')) return;
    formWas = now; F = n; $('#applyTitle').textContent = F.title; $('#applyIntro').textContent = F.intro;
    if (F.mine && !fresh && !(F.mine.state === 'declined' && !F.mine.again && !store.get(CODE))) return status(F.mine);
    if (!F.open || !F.positions.some(p => p.open)) { box.innerHTML = `<div class="emptybox"><b>Applications are closed</b><br>${esc(F.closed)}</div>`; return; }
    if (!F.positions.some(p => p.id === D.position && p.open)) D.position = '';
    // somebody is typing: keep what's on the screen, the new questions come with the next step
    if (box.contains(document.activeElement) && /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
    draw();
  } catch { if (!F) box.innerHTML = `<div class="emptybox">${oops}</div>`; }
};

// a page that is open keeps itself up to date
const PAGES = { team, ranks, apply, server: arena };
setInterval(() => { const v = window.APP && APP.view(); if (!document.hidden && PAGES[v]) PAGES[v](); }, 10000);
window.COMMUNITY = PAGES;
})();
