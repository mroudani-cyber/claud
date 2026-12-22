// The staff form. It needs no game server: a sent form goes to /apply/send, which Netlify forwards to the staff channel on Discord.
(() => {
const POSITIONS = [
  { id: 'helper', name: 'Helper', text: 'Answer questions, keep the chat friendly and pass reports on.' },
  { id: 'moderator', name: 'Trial Moderator', text: 'Check reports, watch suspicious players and act on cheaters.' },
  { id: 'tester', name: 'Tier Tester', text: 'Fight players in tier tests and give them a fair tier.' },
  { id: 'builder', name: 'Builder', text: 'Build arenas, lobbies and event maps with us.' }
];
// type: short, long, choice. min: least letters. for: only these positions. optional: may stay empty.
const QUESTIONS = [
  { id: 'discord', label: 'Your Discord name', help: 'We answer on Discord, so be a member of our server.', type: 'short' },
  { id: 'age', label: 'How old are you?', type: 'choice', options: ['Under 13', '13 to 15', '16 or 17', '18 or older'] },
  { id: 'timezone', label: 'Which country or time zone are you in?', help: 'So we know when you’re around.', type: 'short' },
  { id: 'time', label: 'How much time do you have for this each week?', type: 'choice', options: ['Up to 5 hours', '5 to 10 hours', '10 to 20 hours', 'More than 20 hours'] },
  { id: 'languages', label: 'Which languages do you speak?', type: 'short' },
  { id: 'before', label: 'Were you staff somewhere before?', help: 'Which server, which rank and why it ended. Leave it empty if this is your first time.', type: 'long', optional: true },
  { id: 'why', label: 'Why do you want to join, and why this position?', type: 'long', min: 80 },
  { id: 'cheater', label: 'A player says somebody is cheating, but you aren’t sure. What do you do?', type: 'long', min: 60, for: ['helper', 'moderator'] },
  { id: 'friend', label: 'A friend of yours breaks a rule in front of you. What do you do?', type: 'long', min: 40, for: ['helper', 'moderator'] },
  { id: 'kits', label: 'Which kits do you play well, and what are your tiers in them?', type: 'long', for: ['tester'] },
  { id: 'record', label: 'Can you record your screen while testing?', type: 'choice', options: ['Yes', 'No'], for: ['tester'] },
  { id: 'builds', label: 'Show us something you built', help: 'A link to pictures or a video.', type: 'short', for: ['builder'] }
];
const WAIT_DAYS = 14, MAX = 1000;   // Discord shows at most 1024 letters per answer

const box = document.getElementById('box'), $ = s => box.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const load = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const save = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch { } };
let D = { position: '', name: '', a: {}, ...load('cm_form') }, at = 0, sending = false;

const steps = () => [{ id: 'position', label: 'What do you want to do?', type: 'position' }, { id: 'name', label: 'What’s your Minecraft name?', type: 'name' },
  ...QUESTIONS.filter(q => !q.for || q.for.includes(D.position)), { id: 'review', label: 'Is everything right?', help: 'Press a line to change it. After sending you can’t.', type: 'review' }];
const val = s => s.type === 'position' ? D.position : s.type === 'name' ? D.name : D.a[s.id] || '';
const put = (s, v) => { if (s.type === 'position') D.position = v; else if (s.type === 'name') D.name = v; else D.a[s.id] = v; save('cm_form', D); };
const wrong = s => {
  const v = val(s).trim();
  if (s.type === 'review') return '';
  if (s.type === 'position') return POSITIONS.some(p => p.id === v) ? '' : 'Pick a position first.';
  if (s.type === 'name') return /^[A-Za-z0-9_.]{3,17}$/.test(v) ? '' : 'Write it the way it shows in game.';
  if (!v) return s.optional ? '' : s.type === 'choice' ? 'Pick an answer.' : 'This one needs an answer.';
  return s.min && v.length < s.min ? `A little more, please: ${v.length} of ${s.min} letters.` : '';
};
const tick = '<span class="mk"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg></span>';
const opt = (v, label, small, on) => `<label class="op"><input type="radio" name="v" value="${esc(v)}" ${on ? 'checked' : ''}>${tick}<span class="opt"><b>${esc(label)}</b>${small ? `<small>${esc(small)}</small>` : ''}</span></label>`;
const field = s => {
  const v = val(s);
  if (s.type === 'position') return `<div class="ops two">${POSITIONS.map(p => opt(p.id, p.name, p.text, v === p.id)).join('')}</div>`;
  if (s.type === 'choice') return `<div class="ops">${s.options.map(o => opt(o, o, '', v === o)).join('')}</div>`;
  if (s.type === 'long') return `<textarea class="in" id="v" rows="6" maxlength="${MAX}" aria-labelledby="q" placeholder="Write as you talk">${esc(v)}</textarea><span class="cnt" id="n"></span>`;
  if (s.type === 'review') return `<div class="rv">${steps().slice(0, -1).map((x, i) => `<button type="button" class="ln${wrong(x) ? ' bad' : ''}" data-to="${i}"><span>${esc(x.type === 'position' ? 'Position' : x.type === 'name' ? 'Minecraft name' : x.label)}</span><b>${esc(x.type === 'position' ? (POSITIONS.find(p => p.id === D.position) || {}).name : val(x)) || '<i>No answer</i>'}</b></button>`).join('')}</div>`;
  return `<input class="in" id="v" value="${esc(v)}" maxlength="${s.type === 'name' ? 17 : 200}" autocomplete="off" spellcheck="false" aria-labelledby="q" placeholder="${s.type === 'name' ? 'Your name in game' : 'Your answer'}">`;
};

function draw(msg = '', focus = false) {
  const all = steps(), s = all[at = Math.min(at, all.length - 1)], last = s.type === 'review';
  box.innerHTML = `<form class="apf" novalidate autocomplete="off"><div class="pg" role="progressbar" aria-valuemin="1" aria-valuemax="${all.length}" aria-valuenow="${at + 1}" aria-label="Progress"><i style="width:${(at + 1) / all.length * 100}%"></i></div>
    <div class="st"><span>Step ${at + 1} of ${all.length}</span></div>
    <fieldset><legend id="q">${esc(s.label)}</legend>${s.help ? `<p class="hp">${esc(s.help)}</p>` : ''}${field(s)}<p class="er" role="alert">${esc(msg)}</p></fieldset>
    <input name="website" tabindex="-1" aria-hidden="true" autocomplete="off" style="position:absolute;left:-9999px">
    <div class="ft">${at ? '<button type="button" class="btn g" id="back">Back</button>' : '<span></span>'}<button class="btn r" id="next">${last ? 'Send it' : 'Next'}</button></div></form>`;
  const form = $('form'), inp = $('#v'), next = $('#next');
  const label = () => { if (s.optional) next.textContent = val(s).trim() ? 'Next' : 'Skip'; const n = $('#n'); if (n) { const l = val(s).trim().length; n.textContent = s.min && l < s.min ? `${l} of at least ${s.min} letters` : `${l} of ${MAX} letters`; } };
  const go = n => { at = n; draw('', true); if (box.getBoundingClientRect().top < 0) box.scrollIntoView(); };
  label();
  if (inp) { inp.addEventListener('input', () => { put(s, inp.value); $('.er').textContent = ''; label(); }); if (focus && matchMedia('(pointer: fine)').matches) inp.focus({ preventScroll: true }); }
  box.querySelectorAll('input[name=v]').forEach(r => r.addEventListener('change', () => { put(s, r.value); $('.er').textContent = ''; }));
  $('#back')?.addEventListener('click', () => go(at - 1));
  box.querySelectorAll('[data-to]').forEach(b => b.addEventListener('click', () => go(+b.dataset.to)));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!last) { const w = wrong(s); if (w) { $('.er').textContent = w; (inp || $('input[name=v]')).focus(); return; } return go(at + 1); }
    const bad = all.findIndex(wrong); if (bad >= 0) { at = bad; return draw(wrong(all[bad]), true); }
    if (sending) return;
    sending = true; next.disabled = true; next.textContent = 'Sending…';
    try {
      if (!form.website.value) await send(all);   // only bots fill that one in
      save('cm_sent', { at: Date.now(), name: D.name.trim(), position: POSITIONS.find(p => p.id === D.position).name });
      save('cm_form', null); D = { position: '', name: '', a: {} }; at = 0; done(load('cm_sent'));
    } catch (err) { draw(err.message === '429' ? 'A lot of people are applying right now. Try again in a minute, your answers are kept.' : 'That didn’t go through. Your answers are kept, try again in a minute.'); }
    sending = false;
  });
}

// Sent in the shape of a Slack message, which Discord understands. No answer can ping anybody.
const clean = s => String(s).trim().replace(/@/g, '@\u200b').slice(0, 1020);
async function send(all) {
  const position = POSITIONS.find(p => p.id === D.position).name;
  const fields = all.filter(s => !['position', 'name', 'review'].includes(s.type)).map(s => ({ title: s.label, value: clean(val(s)) || 'No answer', short: s.type !== 'long' && s.id !== 'builds' }));
  const r = await fetch('/apply/send', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ attachments: [{ color: '#E3172B', fallback: 'New staff application',
    title: `${clean(D.name)} wants to be ${position}`, fields, footer: 'Sent from the website. The name isn’t checked.', ts: Math.floor(Date.now() / 1000) }] }) });
  if (!r.ok) throw new Error(r.status);
}

function done(m) {
  const again = m.at + WAIT_DAYS * 864e5;
  box.innerHTML = `<div class="apdone" role="status"><h2>We have it</h2><p>Your application for <b>${esc(m.position)}</b> as <b>${esc(m.name)}</b> is with our staff. They’ll write to you on Discord, so stay in our server and keep your messages open.</p>
    <p class="hp">You can apply again from ${new Date(again).toLocaleDateString([], { day: 'numeric', month: 'long' })}.</p><div class="ft"><a class="btn r" href="https://discord.gg/6UTcmJWDhM" target="_blank" rel="noopener">Open our Discord</a></div></div>`;
}
const sent = load('cm_sent');
sent && Date.now() - sent.at < WAIT_DAYS * 864e5 ? done(sent) : draw();
})();
