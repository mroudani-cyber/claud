// The application form: staff (Trial Moderator or Helper) or media. The page /apply/ shows it, and so does #apply on the copy the server hosts.
// The game server takes the answers and does the rest. When it's off, a staff form goes to /apply/send, which Netlify forwards to Discord.
window.APPLY = (() => {
const GROUPS = [
  { id: 'staff', name: 'Staff', text: 'Help us run the server as Trial Moderator or Helper.' },
  { id: 'media', name: 'Media', text: 'You make YouTube or TikTok videos about us. No waiting: your video is checked by itself.' }
];
const STAFF = ['helper', 'moderator'];
// what is asked when the game server can't be reached; the server sends its own list otherwise (application-form.json in the plugin)
const OWN = {
  positions: [
    { id: 'moderator', group: 'staff', name: 'Trial Moderator', text: 'Check reports, watch suspicious players and act on cheaters.', open: true },
    { id: 'helper', group: 'staff', name: 'Helper', text: 'Answer questions, keep the chat friendly and pass reports on.', open: true }
  ],
  questions: [
    { id: 'discord', label: 'Your Discord username', help: 'Join our Discord first. Your username is under your name on your profile.', type: 'short', required: true },
    { id: 'age', label: 'How old are you?', type: 'choice', options: ['Under 13', '13 to 15', '16 or 17', '18 or older'], required: true },
    { id: 'timezone', label: 'Which country or time zone are you in?', help: 'So we know when you’re around.', type: 'short', required: true },
    { id: 'time', label: 'How much time do you have for this each week?', type: 'choice', options: ['Up to 5 hours', '5 to 10 hours', '10 to 20 hours', 'More than 20 hours'], required: true },
    { id: 'languages', label: 'Which languages do you speak?', type: 'short', required: true },
    { id: 'before', label: 'Were you staff somewhere before?', help: 'Which server, which rank and why it ended. Leave it empty if this is your first time.', type: 'long' },
    { id: 'why', label: 'Why do you want to join, and why this position?', type: 'long', min: 80, required: true },
    { id: 'cheater', label: 'A player says somebody is cheating, but you aren’t sure. What do you do?', type: 'long', min: 60, required: true, for: STAFF },
    { id: 'friend', label: 'A friend of yours breaks a rule in front of you. What do you do?', type: 'long', min: 40, required: true, for: STAFF }
  ]
};
const DISCORD = 'https://discord.gg/6UTcmJWDhM', WAIT_DAYS = 14, MAX = 1000;   // Discord shows at most 1024 letters per answer
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const load = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const save = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch { } };
const KEY = new URLSearchParams(location.search).get('apply') || '';
const tick = '<span class="mk"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></span>';

let box, F = null, live = false, at = 0, sending = false, CH = null, fresh = false, seen = '';
let D = { group: '', position: '', name: '', a: {}, ...load('cm_form') };
const $ = s => box.querySelector(s);
const call = async (path, body, ms = 9000) => {
  const c = new AbortController(), t = setTimeout(() => c.abort(), ms);
  try {
    const r = await fetch(path, { cache: 'no-store', signal: c.signal, ...(body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}) });
    if (!r.ok) throw new Error(r.status);
    return await r.json();
  } finally { clearTimeout(t); }
};

/* ---------- the steps ---------- */
const group = p => p.group || 'staff';
const open = () => F.positions.filter(p => p.open);
const steps = () => [
  { id: 'group', label: 'What are you applying for?', type: 'group' },
  ...(D.group === 'staff' ? [{ id: 'position', label: 'Which one fits you?', type: 'position' }] : []),
  ...(F.you ? [] : [{ id: 'name', label: 'What’s your Minecraft name?', help: 'Write it the way it shows in game.', type: 'name' }]),
  ...F.questions.filter(q => !(q.for || []).length || q.for.includes(D.position)),
  { id: 'review', label: 'Is everything right?', help: 'Press a line to change it. After sending you can’t.', type: 'review' }
];
const val = s => s.type === 'group' ? D.group : s.type === 'position' ? D.position : s.type === 'name' ? D.name : D.a[s.id] ?? '';
const show = s => { const v = val(s); return s.type === 'group' ? (GROUPS.find(g => g.id === v) || {}).name : s.type === 'position' ? (F.positions.find(p => p.id === v) || {}).name : Array.isArray(v) ? v.join(', ') : v; };
const put = (s, v) => {
  if (s.type === 'group') { D.group = v; D.position = v === 'media' ? 'media' : D.position === 'media' ? '' : D.position; }
  else if (s.type === 'position') D.position = v; else if (s.type === 'name') D.name = v; else D.a[s.id] = v;
  if (s.id === 'discord' || s.id === 'channel') CH = null;
  save('cm_form', D);
};
const wrong = s => {
  const v = Array.isArray(val(s)) ? val(s).join('') : String(val(s)).trim();
  if (s.type === 'review') return '';
  if (s.type === 'group') return v ? '' : 'Pick one first.';
  if (s.type === 'position') return open().some(p => p.id === v) ? '' : 'Pick one first.';
  if (s.type === 'name') return /^[A-Za-z0-9_.]{3,17}$/.test(v) ? '' : 'Write it the way it shows in game.';
  if (!v) return !s.required ? '' : ['choice', 'yesno', 'many'].includes(s.type) ? 'Pick an answer.' : 'This one needs an answer.';
  if (s.type === 'number' && !/^-?\d{1,9}$/.test(v)) return 'Write a number.';
  return s.type === 'long' && s.min && v.length < s.min ? `A little more, please: ${v.length} of ${s.min} letters.` : '';
};
const opt = (v, label, small, on, kind = 'radio', off) => `<label class="op${off ? ' off' : ''}"><input type="${kind}" name="v" value="${esc(v)}" ${on ? 'checked' : ''} ${off ? 'disabled' : ''}>${tick}<span class="opt"><b>${esc(label)}</b>${small ? `<small>${esc(small)}</small>` : ''}</span></label>`;
const field = s => {
  const v = val(s);
  if (s.type === 'group') return `<div class="ops two">${GROUPS.map(g => { const shut = !open().some(p => group(p) === g.id); return opt(g.id, g.name, shut ? (g.id === 'media' && !live ? 'The game server is off right now. Try again in a few minutes.' : 'Closed right now') : g.text, v === g.id, 'radio', shut); }).join('')}</div>`;
  if (s.type === 'position') return `<div class="ops two">${F.positions.filter(p => group(p) === 'staff').map(p => opt(p.id, p.name, p.open ? p.text : 'Closed right now', v === p.id, 'radio', !p.open)).join('')}</div>`;
  if (s.type === 'choice' || s.type === 'yesno') return `<div class="ops">${(s.options || ['Yes', 'No']).map(o => opt(o, o, '', v === o)).join('')}</div>`;
  if (s.type === 'many') return `<div class="ops">${s.options.map(o => opt(o, o, '', (v || []).includes(o), 'checkbox')).join('')}</div>`;
  if (s.type === 'long') return `<textarea class="in" id="v" rows="6" maxlength="${MAX}" aria-labelledby="q" placeholder="Write as you talk">${esc(v)}</textarea><span class="cnt" id="n"></span>`;
  if (s.type === 'channel') return `<input class="in" id="v" type="url" inputmode="url" value="${esc(v)}" maxlength="200" autocomplete="off" spellcheck="false" aria-labelledby="q" placeholder="youtube.com/@yourname"><div id="ch" aria-live="polite">${CH ? channel(CH) : ''}</div>`;
  if (s.type === 'review') return `<div class="rv">${F.you ? `<div class="ln"><span>Minecraft name</span><b>${esc(F.you.name)}</b></div>` : ''}${steps().slice(0, -1).map((x, i) => `<button type="button" class="ln${wrong(x) ? ' bad' : ''}" data-to="${i}"><span>${esc(x.type === 'group' ? 'Applying for' : x.type === 'position' ? 'Position' : x.type === 'name' ? 'Minecraft name' : x.label)}</span><b>${esc(show(x)) || '<i>No answer</i>'}</b></button>`).join('')}</div>`;
  return `<input class="in" id="v" value="${esc(v)}" maxlength="${s.type === 'name' ? 17 : 200}" ${s.type === 'number' ? 'inputmode="numeric"' : ''} autocomplete="off" spellcheck="false" aria-labelledby="q" placeholder="${s.type === 'name' ? 'Your name in game' : 'Your answer'}">`;
};

/* ---------- a channel and its proof ---------- */
const count = n => n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : Number(n).toLocaleString('en');
const channel = c => `<div class="chc"><div class="chh"><img src="${esc(c.image)}" alt="" referrerpolicy="no-referrer"><div><b>${esc(c.name)}</b><a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.site)}</a></div>
    <dl><div><dt>${c.site === 'TikTok' ? 'Followers' : 'Subscribers'}</dt><dd>${esc(c.subscribers)}</dd></div><div><dt>Videos</dt><dd>${esc(c.uploads)}</dd></div></dl></div>
  ${c.videos.length ? `<ul class="chv">${[...c.videos].sort((a, b) => b.ours - a.ours).slice(0, 3).map(v => `<li class="${v.url === c.proof ? 'ok' : ''}"><a href="${esc(v.url)}" target="_blank" rel="noopener"><img src="${esc(v.image)}" alt="" loading="lazy" referrerpolicy="no-referrer"><span>${esc(v.title)}</span></a><small>${count(v.views)} views${v.url === c.proof ? ', this is your proof' : v.ours ? ', about us' : ''}</small></li>`).join('')}</ul>` : ''}
  ${c.proof ? '<p class="chp ok"><b>Your video is found and it’s yours.</b> Send the form and you get the Media role straight away.</p>'
    : `<div class="chp"><b>Last thing: your video about CMCPVP</b><p>${c.videos.some(v => v.ours) ? 'We see a video about us. Put this line in its description, so we know the channel is yours:' : 'Upload one, with this line in the description:'}</p>
      <button type="button" class="btn g" id="cp" data-line="CMCPVP ${esc(c.code)}"><span>CMCPVP ${esc(c.code)}</span><small>Copy</small></button><p>${c.site === 'TikTok' ? 'Then put the link of that video above and check again.' : 'Then check again.'} You can also send the form now: YouTube channels are looked at every 15 minutes for two weeks.</p></div>`}</div>`;
const wire = () => $('#cp')?.addEventListener('click', async e => { const b = e.currentTarget, s = b.querySelector('small'); try { await navigator.clipboard.writeText(b.dataset.line); s.textContent = 'Copied'; } catch { s.textContent = 'Hold the text to copy'; } setTimeout(() => s.textContent = 'Copy', 1800); });
const look = async () => { const c = await call('/api/media', { url: D.a.channel, discord: D.a.discord }, 25000); if (c.error) throw Object.assign(new Error('said'), { said: c.error }); CH = c; };

/* ---------- drawing ---------- */
function draw(msg = '', focus = false) {
  const all = steps(), s = all[at = Math.min(at, all.length - 1)], last = s.type === 'review', chan = s.type === 'channel';
  box.innerHTML = `<form class="apf" novalidate autocomplete="off"><div class="pg" role="progressbar" aria-valuemin="1" aria-valuemax="${all.length}" aria-valuenow="${at + 1}" aria-label="Progress"><i style="width:${(at + 1) / all.length * 100}%"></i></div>
    <div class="st"><span>Step ${at + 1} of ${all.length}</span>${F.you ? `<span class="me">${esc(F.you.name)}, confirmed in game</span>` : ''}</div>
    <fieldset><legend id="q">${esc(s.label)}</legend>${s.help ? `<p class="hp">${esc(s.help)}</p>` : ''}${field(s)}<p class="er" role="alert">${esc(msg)}</p></fieldset>
    <input name="website" tabindex="-1" aria-hidden="true" autocomplete="off" style="position:absolute;left:-9999px">
    <div class="ft">${at ? '<button type="button" class="btn g" id="back">Back</button>' : '<span></span>'}<span class="ftr">${chan && CH && !CH.proof ? '<button type="button" class="btn g" id="again">Check again</button>' : ''}<button class="btn r" id="next">${last ? 'Send it' : chan && !CH ? 'Find my channel' : 'Next'}</button></span></div></form>`;
  const form = $('form'), inp = $('#v'), next = $('#next');
  const label = () => { if (!s.required && ['short', 'long'].includes(s.type)) next.textContent = String(val(s)).trim() ? 'Next' : 'Skip'; const n = $('#n'); if (n) { const l = String(val(s)).trim().length; n.textContent = s.min && l < s.min ? `${l} of at least ${s.min} letters` : `${l} of ${MAX} letters`; } };
  const go = n => { at = n; draw('', true); if (box.getBoundingClientRect().top < 0) box.scrollIntoView(); };
  const busy = (b, t) => { sending = true; b.disabled = true; b.textContent = t; };
  label(); wire();
  if (inp) { inp.addEventListener('input', () => { const had = CH; put(s, inp.value); $('.er').textContent = ''; label(); if (chan && had) { $('#ch').innerHTML = ''; $('#again')?.remove(); next.textContent = 'Find my channel'; } }); if (focus && matchMedia('(pointer: fine)').matches) inp.focus({ preventScroll: true }); }
  box.querySelectorAll('input[name=v]').forEach(r => r.addEventListener('change', () => { put(s, r.type === 'checkbox' ? [...box.querySelectorAll('input[name=v]:checked')].map(x => x.value) : r.value); $('.er').textContent = ''; }));
  $('#back')?.addEventListener('click', () => go(at - 1));
  box.querySelectorAll('[data-to]').forEach(b => b.addEventListener('click', () => go(+b.dataset.to)));
  const find = async b => {
    if (sending) return;
    busy(b, 'Looking…'); let m = '';
    try { await look(); } catch (e) { m = e.said || 'That took too long. Try again.'; }
    sending = false; draw(m);
  };
  $('#again')?.addEventListener('click', e => find(e.currentTarget));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (sending) return;
    if (!last) {
      const w = wrong(s); if (w) { $('.er').textContent = w; (inp || $('input[name=v]')).focus(); return; }
      return chan && !CH ? find(next) : go(at + 1);
    }
    const bad = all.findIndex(wrong); if (bad >= 0) { at = bad; return draw(wrong(all[bad]), true); }
    busy(next, 'Sending…'); let m = '';
    try {
      if (form.website.value) m = '';   // only bots fill that one in
      else if (live) {
        const r = await call('/api/apply', { position: D.position, name: D.name, key: KEY, answers: D.a }, 30000);
        if (r.error) { const i = all.findIndex(x => x.id === r.question); if (i >= 0) at = i; throw Object.assign(new Error('said'), { said: r.error }); }
        save('cm_apply_code', r.code); save('cm_form', null); D = { group: '', position: '', name: '', a: {} }; CH = null; at = 0; sending = false; fresh = false; return start(true);
      } else {
        await send(all);
        save('cm_sent', { at: Date.now(), name: D.name.trim(), position: show(all[1]) });
        save('cm_form', null); D = { group: '', position: '', name: '', a: {} }; at = 0; sending = false; return sent(load('cm_sent'));
      }
    } catch (err) { m = err.said || (err.message === '429' ? 'A lot of people are applying right now. Try again in a minute, your answers are kept.' : 'That didn’t go through. Your answers are kept, try again in a minute.'); }
    sending = false; draw(m);
  });
}

// Without the game server: sent in the shape of a Slack message, which Discord understands. No answer can ping anybody.
const clean = s => String(s).trim().replace(/@/g, '@\u200b').slice(0, 1020);
async function send(all) {
  const fields = all.filter(s => F.questions.includes(s)).map(s => ({ title: s.label, value: clean(val(s)) || 'No answer', short: s.type !== 'long' }));
  const r = await fetch('/apply/send', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ attachments: [{ color: '#E3172B', fallback: 'New staff application',
    title: `${clean(D.name)} applied for ${show(all[1])}`, fields, footer: 'Sent while the game server was off, so there are no buttons. The name isn’t checked.', ts: Math.floor(Date.now() / 1000) }] }) });
  if (!r.ok) throw new Error(r.status);
}

const day = t => new Date(t).toLocaleDateString([], { day: 'numeric', month: 'long' });
const link = `<a class="btn g" href="${DISCORD}" target="_blank" rel="noopener">Open our Discord</a>`;
function sent(m) {
  box.innerHTML = `<div class="apdone" role="status"><h2>We have it</h2><p>Your application for <b>${esc(m.position)}</b> as <b>${esc(m.name)}</b> is with our staff. They’ll write to you on Discord, so stay in our server and keep your messages open.</p>
    <p class="hp">You can apply again from ${day(m.at + WAIT_DAYS * 864e5)}.</p><div class="ft">${link}</div></div>`;
}
function status(m) {
  const media = m.positionId === 'media';
  const say = {
    new: ['We have it', media ? 'We’re waiting for your video. As soon as it’s up with your line in the description, you get the Media role by itself.' : `Your application for <b>${esc(m.position)}</b> is in. A person reads it, then you get the answer in game and here.`],
    accepted: ['You’re in', media ? 'You have the <b>Media</b> role on our Discord. Thank you for the video!' : `Welcome to the team as <b>${esc(m.position)}</b>. You have the role on our Discord.`],
    declined: ['Not this time', `We didn’t accept your application for <b>${esc(m.position)}</b>.${m.again ? ` You can apply again on ${day(m.again)}.` : ''}`]
  }[m.state];
  const inGame = m.state === 'accepted' ? '<p class="hp">Not showing in game yet? Type <code>/link</code> on the server once and your rank follows your Discord roles.</p>' : m.state === 'new' && !m.confirmed && !media ? `<p class="hp">Join the server as <b>${esc(m.name)}</b> and type <code>/apply</code> once. That proves the name is yours.</p>` : '';
  box.innerHTML = `<div class="apdone ${m.state}"><ol>${['Sent', media ? 'Video check' : 'Being read', media ? 'Role given' : 'Answered'].map((t, i) => `<li class="${i < 2 || m.state !== 'new' ? 'on' : ''}${m.state === 'new' && i === 1 ? ' now' : ''}">${t}</li>`).join('')}</ol><h2>${say[0]}</h2><p>${say[1]}</p>
    ${media && m.state === 'new' && m.code ? `<div class="chc"><div class="chp"><button type="button" class="btn g" id="cp" data-line="CMCPVP ${esc(m.code)}"><span>CMCPVP ${esc(m.code)}</span><small>Copy</small></button></div></div>` : ''}${m.note ? `<blockquote>${esc(m.note)}</blockquote>` : ''}${inGame}
    <div class="ft">${link}${m.state !== 'new' && !m.again ? '<button class="btn r" id="anew">Apply again</button>' : ''}</div></div>`;
  wire();
  $('#anew')?.addEventListener('click', () => { fresh = true; save('cm_apply_code', null); draw(); });
}

/* ---------- opening it, and keeping an open page up to date ---------- */
async function start(force) {
  if (!box) return;
  let n = null;
  try { n = await call('/api/apply?key=' + encodeURIComponent(KEY) + '&code=' + encodeURIComponent(load('cm_apply_code') || ''), null, 6000); } catch { }
  if (n && !(Array.isArray(n.positions) && n.positions.some(p => p.group))) n = null;   // a server that isn't updated yet
  const now = JSON.stringify(n);
  if (!force && (now === seen && F || F && (sending || at > 0 || D.group))) return;
  seen = now; live = !!n; F = n || OWN;
  if (n && n.mine && !fresh && !(n.mine.state === 'declined' && !n.mine.again)) return status(n.mine);
  const s = load('cm_sent'); if (!live && s && Date.now() - s.at < WAIT_DAYS * 864e5) return sent(s);
  if (n && (!n.open || !open().length)) { box.innerHTML = `<div class="emptybox"><b>Applications are closed</b><br>${esc(n.closed)}</div>`; return; }
  if (D.position && !open().some(p => p.id === D.position)) { D.position = ''; D.group = ''; }
  draw();
}
return { open(el) { if (box !== el) { box = el; F = null; } return start(false); } };
})();
{ const b = document.getElementById('box'); if (b) { APPLY.open(b); setInterval(() => document.hidden || APPLY.open(b), 20000); } }
