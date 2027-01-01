// Everything that decorates a profile. SVG frames are drawn around an avatar of radius 42 centred at 60,60.
import { art, wreath, scatter } from './art.js';
const ring = (n, f) => Array.from({ length: n }, (_, i) => f(i, i / n * Math.PI * 2)).join('');
const petal = (x, y, r, c, s = 1) => `<path transform="translate(${x} ${y}) rotate(${r}) scale(${s})" d="M0-7C5-5 5 3 0 7-5 3-5-5 0-7Z" fill="${c}"/>`;
const P = (a, r) => [60 + Math.cos(a) * r, 60 + Math.sin(a) * r].map(x => +x.toFixed(1));
export const DECOS = {
  none: { name: 'None', price: 0 },
  orbit: { name: 'Orbit', price: 1.99, set: 'space', svg: `<g class="spin slow"><circle cx="60" cy="60" r="50" fill="none" stroke="#5a8bff" stroke-width="2.5" stroke-dasharray="70 18 6 18"/><circle cx="110" cy="60" r="6.5" fill="#ffc83d"/><circle cx="108" cy="58" r="2" fill="#fff3c9"/></g><g class="spin rev"><circle cx="60" cy="60" r="55" fill="none" stroke="#a9c2ff" stroke-width="1.2" stroke-dasharray="30 60"/><circle cx="60" cy="5" r="3.5" fill="#ff6b8b"/></g>` },
  halo: { name: 'Halo', price: 1.99, set: 'space', svg: `<g class="bob"><ellipse cx="60" cy="12" rx="30" ry="8" fill="none" stroke="#b07a00" stroke-width="5"/><ellipse cx="60" cy="11" rx="30" ry="8" fill="none" stroke="#ffd34d" stroke-width="4"/><path d="M36 7a30 8 0 0 1 16-3.500" stroke="#fff6d6" stroke-width="2" fill="none" stroke-linecap="round"/></g>` },
  bolt: { name: 'Live wire', price: 2.99, set: 'arcade', svg: `<g class="flick"><path d="M60 12 48 16 54 20 36 27 42 32 24 42 30 46 14 60 22 64 15 78" fill="none" stroke="#37d6ff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><path d="M60 108 72 104 66 100 84 93 78 88 96 78 90 74 106 60 98 56 105 42" fill="none" stroke="#37d6ff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/></g><path d="M88 4 74 24h10l-5 16 18-22H86Z" fill="#ffe14d" stroke="#1b1c22" stroke-width="2.500" stroke-linejoin="round"/>` },
  pixel: { name: 'High score', price: 2.99, set: 'arcade', svg: `<g class="spin step">${ring(20, (i, a) => { const [x, y] = P(a, 52); return `<rect x="${x - 4}" y="${y - 4}" width="8" height="8" fill="${['#ff4d6d', '#ffd23f', '#3ddc97', '#4d9dff'][i % 4]}"/>`; })}</g>` },
  crown: { name: 'Champion', price: 4.99, set: 'arcade', svg: `<g class="bob"><path d="M32 24 28-1 45 11 60-6 75 11 92-1 88 24Z" fill="#ffc83d" stroke="#9a6400" stroke-width="2.500" stroke-linejoin="round"/><path d="M33 18h54" stroke="#9a6400" stroke-width="2"/><circle cx="60" cy="10" r="4" fill="#ff3d5a"/><circle cx="44" cy="14" r="2.500" fill="#fff3c9"/><circle cx="76" cy="14" r="2.500" fill="#fff3c9"/></g>` },
  petals: { name: 'Blossom', price: 2.99, set: 'garden', svg: `<circle cx="60" cy="60" r="48" fill="none" stroke="#7a5236" stroke-width="3" stroke-dasharray="120 24"/><g class="sway">${[[24, 24], [98, 88], [14, 74], [84, 14]].map(([x, y], k) => ring(5, (i, a) => petal(+(x + Math.cos(a) * 7).toFixed(1), +(y + Math.sin(a) * 7).toFixed(1), i * 72 + 90, k % 2 ? '#ff8fb5' : '#ffb7d0', 1)) + `<circle cx="${x}" cy="${y}" r="3" fill="#ffd34d"/>`).join('')}</g>` },
  leaves: { name: 'Laurel', price: 1.99, set: 'garden', svg: `${[0, 1].map(s => ring(9, (i) => { const a = Math.PI / 2 + (s ? 1 : -1) * (.25 + i * .27), [x, y] = P(a, 50); return petal(x, y, a * 57.3 + (s ? 30 : 150), i % 2 ? '#2f9e5f' : '#54c47c', 1.15); })).join('')}` },
  ears: { name: 'Bun ears', price: 1.99, set: 'garden', svg: `<g class="bob"><path d="M30 24C18-4 26-14 36-8c8 5 12 16 12 24Z" fill="#fff" stroke="#d9c4cf" stroke-width="2"/><path d="M34 16c-6-14-4-19 0-17 4 3 7 10 8 15Z" fill="#ffb0c8"/><path d="M90 24c12-28 4-38-6-32-8 5-12 16-12 24Z" fill="#fff" stroke="#d9c4cf" stroke-width="2"/><path d="M86 16c6-14 4-19 0-17-4 3-7 10-8 15Z" fill="#ffb0c8"/></g>` },
  flame: { name: 'Ring of fire', price: 4.99, set: 'elements', svg: `<g class="flick">${ring(18, (i, a) => `<path transform="rotate(${i * 20} 60 60)" d="M52 16C50 ${4 - i % 3 * 5} 60 ${2 - i % 2 * 7} 59 ${-4 + i % 3 * 3} 68 2 71 9 67 17 62 21 56 20 52 16Z" fill="${['#ff4b1f', '#ff7a1a', '#ff5a1f'][i % 3]}"/>`)}</g>${ring(18, i => `<path transform="rotate(${i * 20} 60 60)" d="M56 17C56 11 60 10 60 6c5 4 5 8 3 12Z" fill="#ffd23f"/>`)}` },
  tide: { name: 'Water ring', price: 2.99, set: 'elements', svg: `<g class="spin slow"><path d="${'M' + Array.from({ length: 73 }, (_, i) => { const a = i / 72 * Math.PI * 2, r = 50 + Math.sin(a * 9) * 2.6; return P(a, r).join(' '); }).join('L')}Z" fill="none" stroke="#2aa7ff" stroke-width="6"/></g><g class="spin rev"><path d="${'M' + Array.from({ length: 73 }, (_, i) => { const a = i / 72 * Math.PI * 2, r = 52 + Math.sin(a * 7) * 2.4; return P(a, r).join(' '); }).join('L')}Z" fill="none" stroke="#a6e3ff" stroke-width="2.5"/></g><path class="bob" d="M96 20c7 9 7 15 0 16-7-1-7-7 0-16Z" fill="#6fcbff"/><path class="bob" d="M18 92c5 6 5 11 0 12-5-1-5-6 0-12Z" fill="#6fcbff"/>` },
  storm: { name: 'Rain cloud', price: 2.99, set: 'elements', svg: `<g stroke="#5fb4ff" stroke-width="3" stroke-linecap="round" class="tw"><path d="M22 34l-5 14M100 36l-5 14M14 60l-4 11M108 62l-4 11"/></g><g class="bob"><path d="M28 24c-12 0-14-15-2-17C29-5 46-9 54 0c9-9 27-5 29 6 14-1 17 17 3 18Z" fill="#eef3fa" stroke="#9fb2c9" stroke-width="2"/></g><path class="flick" d="M66 20l-9 13h7l-4 11 13-16h-8l6-8Z" fill="#ffd23f"/>` },
  hearts: { name: 'Lovestruck', price: 2.99, set: 'sweet', svg: `<g class="spin slow">${ring(7, (i, a) => { const [x, y] = P(a, 52); return `<path transform="translate(${x} ${y}) rotate(${a * 57.3 + 90}) scale(${i % 2 ? .8 : 1.15})" d="M0 7C-14-3-7-12 0-5 7-12 14-3 0 7Z" fill="${['#ff4f7e', '#ff8fb0', '#ffc2d3'][i % 3]}"/>`; })}</g>` },
  cat: { name: 'Cat ears', price: 1.99, set: 'sweet', svg: `<g class="sway"><path d="M20 38 22-2 50 17Z" fill="#33313d"/><path d="M27 26 28 9 41 18Z" fill="#ff9fb8"/><path d="M100 38 98-2 70 17Z" fill="#33313d"/><path d="M93 26 92 9 79 18Z" fill="#ff9fb8"/></g><g stroke="#33313d" stroke-width="2.5" stroke-linecap="round"><path d="M2 66 18 70M3 78 18 77M118 66 102 70M117 78 102 77"/></g>` },
  candy: { name: 'Candy swirl', price: 2.99, set: 'sweet', svg: `<g class="spin slow">${ring(16, i => `<path transform="rotate(${i * 22.5} 60 60)" d="M60 5A55 55 0 0 1 81 9L75 20A43 43 0 0 0 60 17Z" fill="${i % 2 ? '#fff' : '#ff5f8f'}"/>`)}</g>` },
  cans: { name: 'Headphones', price: 2.99, set: 'arcade', svg: `<path d="M12 62C8 2 112 2 108 62" fill="none" stroke="#23252e" stroke-width="9"/><path d="M15 58C13 9 107 9 105 58" fill="none" stroke="#4a4f60" stroke-width="2.500"/><rect x="1" y="48" width="18" height="36" rx="9" fill="#23252e"/><rect x="101" y="48" width="18" height="36" rx="9" fill="#23252e"/><rect class="tw" x="5" y="55" width="5" height="22" rx="2.500" fill="#35e0c2"/><rect class="tw" x="110" y="55" width="5" height="22" rx="2.500" fill="#35e0c2"/>` },
  glitch: { name: 'Signal lost', price: 2.99, set: 'arcade', svg: `<g class="flick"><circle cx="57" cy="60" r="48" fill="none" stroke="#00e5ff" stroke-width="3" stroke-dasharray="40 8 12 20"/><circle cx="63" cy="60" r="48" fill="none" stroke="#ff2d6f" stroke-width="3" stroke-dasharray="26 14 60 9"/><path d="M4 42h22v4H4ZM92 74h26v5H92ZM88 24h16v3H88ZM12 88h18v3H12Z" fill="#fff"/></g>` },
  rocket: { name: 'Lift-off', price: 3.99, set: 'space', svg: `<circle cx="60" cy="60" r="51" fill="none" stroke="#c8d3ff" stroke-width="1.500" stroke-dasharray="2 7"/><g class="spin"><g transform="translate(60 9) rotate(90)"><path d="M0-14C7-8 7 4 5 10H-5C-7 4-7-8 0-14Z" fill="#f4f6fb" stroke="#56608a" stroke-width="1.500"/><circle cy="-3" r="2.800" fill="#3f8cff"/><path d="M-5 5-11 12-5 11ZM5 5 11 12 5 11Z" fill="#ff4d5e"/><path d="M-3.500 11 0 24 3.500 11Z" fill="#ffb52e"/></g></g>` },
  moon: { name: 'Moon and stars', price: 2.99, set: 'space', svg: `<path class="bob" d="M90 2a19 19 0 1 0 22 28A16 16 0 0 1 90 2Z" fill="#ffe29a"/>${[[20, 20, 1.3], [8, 56, .8], [24, 102, 1], [66, 116, .7], [104, 92, 1.1]].map(([x, y, k], i) => `<path class="tw" style="animation-delay:${-i * .4}s" transform="translate(${x} ${y}) scale(${k})" d="M0-8Q0 0 8 0 0 0 0 8 0 0-8 0 0 0 0-8Z" fill="#fff"/>`).join('')}` },
  fern: { name: 'Butterflies', price: 3.99, set: 'garden', svg: `${[[18, 22, -24, '#5b8cff'], [102, 30, 28, '#ff8a3c'], [22, 98, -12, '#b56bff']].map(([x, y, r, c], i) => `<g transform="translate(${x} ${y}) rotate(${r})"><g class="tw" style="animation-delay:${-i * .6}s"><path d="M0 0C-16-16-20 2-4 4-16 8-8 18 0 5Z" fill="${c}"/><path d="M0 0C16-16 20 2 4 4 16 8 8 18 0 5Z" fill="${c}"/></g><path d="M0-4V9" stroke="#22242c" stroke-width="2" stroke-linecap="round"/></g>`).join('')}` },
  ice: { name: 'Ice crown', price: 4.99, set: 'winter', svg: `<g stroke="#eafaff" stroke-width="1.500" stroke-linejoin="round">${[-64, -40, -18, 0, 18, 40, 64].map((d, i) => { const h = [13, 19, 24, 30, 24, 19, 13][i]; return `<path transform="rotate(${d} 60 60)" d="M53 17 60 ${17 - h} 67 17 60 21Z" fill="${i % 2 ? '#8fdcff' : '#4fb9f5'}"/><path transform="rotate(${d} 60 60)" d="M60 ${17 - h} 60 21 67 17Z" fill="#c9f1ff" stroke="none"/>`; }).join('')}</g>` },
  lights: { name: 'String lights', price: 2.99, set: 'winter', svg: `<circle cx="60" cy="60" r="48" fill="none" stroke="#2e5d46" stroke-width="2.500"/>${ring(14, (i, a) => { const [x, y] = P(a, 51); return `<circle class="tw" style="animation-delay:${-i * .31}s" cx="${x}" cy="${y}" r="4.600" fill="${['#ff4d5e', '#ffd23f', '#3ddc97', '#4d9dff'][i % 4]}"/>`; })}` },
};
/** frames made of 3D emoji */
const split = t => Array.from(new Intl.Segmenter().segment(t), x => x.segment);
const EF = (name, set, price, e, o = {}) => ({ name, set, price, svg: wreath(split(e), o) });
Object.assign(DECOS, {
  streak: EF('On a streak', 'party', 1.99, '🔥', { n:12,s:20 }),
  stars: EF('Star student', 'party', 1.99, '⭐🌟', { n:10 }),
  party: EF('Birthday', 'party', 2.99, '🎈🎁🎂🎉', { n:12,s:21 }),
  champ: EF('Champion', 'party', 2.99, '🏆🥇', { n:5,how:'crown' }),
  crown: EF('Crowned', 'party', 3.99, '👑', { how:'corner' }),
  gems: EF('Gem ring', 'party', 2.99, '💎', { n:12,s:18,line:'#9fd8ff' }),
  gamer: EF('Player one', 'play', 2.99, '🎮🕹️👾', { n:9,s:23 }),
  robots: EF('Robots', 'play', 1.99, '🤖👾', { n:10 }),
  balls: EF('Kick-off', 'play', 1.99, '⚽🏀🏈', { n:9 }),
  music: EF('Encore', 'play', 1.99, '🎵🎧🎸', { n:9 }),
  racer: EF('Racer', 'play', 1.99, '🏎️🏁', { n:8,s:24 }),
  rockets: EF('Launch day', 'play', 2.99, '🚀🪐🌙', { n:9 }),
  cats: EF('Cat person', 'wild', 1.99, '🐱🐾', { n:10 }),
  puppy: EF('Good dog', 'wild', 1.99, '🐶🦴', { n:10 }),
  reef: EF('Reef', 'wild', 2.99, '🐠🐙🐚🐬', { n:12,s:20 }),
  dino: EF('Dino', 'wild', 2.99, '🦖🦕🥚', { n:9,s:24 }),
  foxes: EF('Foxes', 'wild', 1.99, '🦊🍁', { n:10 }),
  bugs: EF('Butterflies', 'wild', 2.99, '🦋', { n:9,s:22 }),
  dragon: EF('Dragon', 'wild', 3.99, '🐉🔥', { how:'corner',s:26 }),
  pizza: EF('Pizza party', 'food', 1.99, '🍕', { n:9,s:24 }),
  sushi: EF('Sushi', 'food', 1.99, '🍣🍙🥢', { n:9 }),
  fruit: EF('Fruit bowl', 'food', 1.99, '🍓🍋🍉🍇', { n:12,s:20 }),
  donuts: EF('Doughnuts', 'food', 2.99, '🍩', { n:9,s:23 }),
  boba: EF('Boba', 'food', 1.99, '🧋🍡', { n:8,s:24 }),
  pumpkin: EF('Pumpkins', 'spooky', 2.99, '🎃👻', { n:10 }),
  bats: EF('Night flight', 'spooky', 1.99, '🦇🌙', { n:10 }),
  bones: EF('Bone yard', 'spooky', 1.99, '💀🦴', { n:10 }),
  blossom2: EF('Flower crown', 'spring', 2.99, '🌸🌼🌺', { n:5,how:'crown',s:26 }),
  tulips: EF('Tulips', 'spring', 1.99, '🌷🌱', { n:10 }),
  rainbow: EF('Rainbow', 'spring', 2.99, '🌈☁️', { n:8,s:24 }),
  snow2: EF('Snowfall', 'spring', 1.99, '❄️⛄', { n:10 }),
});
/** colours painted into the letters of your name */
export const PLATES = {
  none: { name: 'None', price: 0 },
  aurora: { name: 'Aurora', price: 1.99, set: 'space', c: '#10b98e,#3f7bff,#9a5cff' },
  nebula: { name: 'Nebula', price: 2.99, set: 'space', c: '#6a4dff,#c04dff,#ff4f9a' },
  sunset: { name: 'Sunset', price: 1.99, set: 'space', c: '#ff4f7e,#ff7a3d,#f0a020' },
  carbon: { name: 'Chrome blue', price: 1.99, set: 'arcade', c: '#5f7fa8,#8fa6c4,#5f7fa8' },
  grid: { name: 'Arcade', price: 2.99, set: 'arcade', c: '#ff3da6,#a24dff,#16a8d8' },
  meadow: { name: 'Meadow', price: 1.99, set: 'garden', c: '#1fa35c,#7ab51d' },
  bloom: { name: 'Bloom', price: 2.99, set: 'garden', c: '#ff5f95,#ff8fb5,#e0509f' },
  frost: { name: 'Frost', price: 1.99, set: 'winter', c: '#2f9be0,#3fc1e8,#6f8cff' },
  magma: { name: 'Magma', price: 2.99, set: 'elements', c: '#e0301c,#ff6a1a,#f5a31c' },
  ocean: { name: 'Deep water', price: 2.99, set: 'elements', c: '#1467d8,#12a5c9,#17b8a0' },
  sugar: { name: 'Sugar rush', price: 1.99, set: 'sweet', c: '#ff5f8f,#c774ff,#ff8fb0' },
  candy2: { name: 'Candy', price: 1.99, set: 'food', c: '#ff4f8b,#ffb02e,#28c98b' },
  berry: { name: 'Berry', price: 1.99, set: 'food', c: '#d11f5b,#7a2bd1' },
  citrus: { name: 'Citrus', price: 1.99, set: 'food', c: '#f08a00,#8db600' },
  royal: { name: 'Royal', price: 1.99, set: 'party', c: '#d99a00,#f2c230,#c47d00' },
  confetti: { name: 'Confetti', price: 1.99, set: 'party', c: '#ff4d5e,#f5a31c,#1fb573,#2f7bff' },
  hero: { name: 'Hero', price: 1.99, set: 'play', c: '#e02b3a,#2f5dff' },
  toxic: { name: 'Toxic', price: 1.99, set: 'play', c: '#3fae1a,#9ad400' },
  vapor: { name: 'Vapour', price: 1.99, set: 'play', c: '#ff5fc4,#7a6bff,#2fb9e8' },
  lagoon: { name: 'Lagoon', price: 1.99, set: 'wild', c: '#0e9f8e,#2f8fff' },
  tiger: { name: 'Tiger', price: 1.99, set: 'wild', c: '#f07a12,#8a3a06,#f07a12' },
  ghost: { name: 'Ghost light', price: 1.99, set: 'spooky', c: '#7d6bd8,#4fb8a8' },
  pumpkin: { name: 'Pumpkin', price: 1.99, set: 'spooky', c: '#ee6a00,#7b2fb8' },
  cherry: { name: 'Cherry blossom', price: 1.99, set: 'spring', c: '#f0609a,#f59ac0' },
  sky: { name: 'Clear sky', price: 1.99, set: 'spring', c: '#2585f0,#5ab8ff' },
};
export const EFFECTS = {
  none: { name: 'None', price: 0 },
  sparkles: { name: 'Sparkles', price: 2.99, set: 'space', i: 'sparkle!' }, comets: { name: 'Shooting stars', price: 3.99, set: 'space', i: 'star!' }, bubbles: { name: 'Bubbles', price: 1.99, set: 'elements', i: 'circles-three-plus' }, embers: { name: 'Embers', price: 3.99, set: 'elements', i: 'lightning!' }, rain: { name: 'Downpour', price: 2.99, set: 'elements', i: 'drop!' },
  petals: { name: 'Falling petals', price: 2.99, set: 'garden', i: 'drop' }, fireflies: { name: 'Fireflies', price: 2.99, set: 'garden', i: 'sun!' }, lights: { name: 'Fairy lights', price: 2.99, set: 'winter', i: 'star' }, confetti: { name: 'Confetti', price: 1.99, set: 'arcade', i: 'film-strip!' }, matrix: { name: 'Data rain', price: 3.99, set: 'arcade', i: 'rows' }, love: { name: 'Floating hearts', price: 2.99, set: 'sweet', i: 'heart!' },
  e_hype: { name: 'Hype', price: 2.99, set: 'party', e: split('🔥⭐') },
  e_bday: { name: 'Party time', price: 2.99, set: 'party', e: split('🎉🎈🎂') },
  e_coins: { name: 'Money rain', price: 2.99, set: 'party', e: split('💰💵') },
  e_arcade: { name: 'Game night', price: 2.99, set: 'play', e: split('🎮👾🕹️') },
  e_goal: { name: 'Match day', price: 2.99, set: 'play', e: split('⚽🏆') },
  e_meow: { name: 'Cat rain', price: 2.99, set: 'wild', e: split('🐱🐾') },
  e_sea: { name: 'Under the sea', price: 2.99, set: 'wild', e: split('🐠🐙🐟') },
  e_butter: { name: 'Butterflies', price: 2.99, set: 'wild', e: split('🦋') },
  e_pizza: { name: 'Pizza rain', price: 2.99, set: 'food', e: split('🍕') },
  e_fruits: { name: 'Fruit salad', price: 2.99, set: 'food', e: split('🍓🍉🍋') },
  e_boo: { name: 'Haunted', price: 2.99, set: 'spooky', e: split('👻🎃') },
  e_bats: { name: 'Bats', price: 2.99, set: 'spooky', e: split('🦇') },
  e_snow: { name: 'Snow day', price: 2.99, set: 'spring', e: split('❄️') },
  e_bloom: { name: 'Spring rain', price: 2.99, set: 'spring', e: split('🌸🌼') },
};
const css = (name, v, x = {}) => ({ name, price: 0, css: 'background:' + v, ...x });
export const BANNERS = {
  sky: css('Sky', 'linear-gradient(180deg,#4aa3ff,#bfe3ff)'), dusk: css('Dusk', 'linear-gradient(180deg,#3b2f78,#ff9a73)'), field: css('Field', 'linear-gradient(180deg,#2fa873,#c6f08a)'), rose: css('Rose', 'linear-gradient(180deg,#ff6f9c,#ffd3c2)'),
  coral: { name: 'Coral', price: 0, css: 'background:#ff6a4d' }, ink: { name: 'Ink', price: 0, css: 'background:#1d2130' }, lemon: { name: 'Lemon', price: 0, css: 'background:#ffd23f' },
  tide: { name: 'Moving tide', price: 1.99, set: 'space', css: 'background:linear-gradient(120deg,#0b5cff,#19c2c9,#b8f5d8,#0b5cff);background-size:300% 100%', cls: 'flow' },
  ember: { name: 'Slow ember', price: 1.99, set: 'winter', css: 'background:linear-gradient(120deg,#3a1230,#ff5a3c,#ffc24d,#3a1230);background-size:300% 100%', cls: 'flow' },
  mint: css('Mint', 'linear-gradient(180deg,#4fd6b0,#d6f7e6)'), grape: css('Grape', 'linear-gradient(180deg,#5a3fd6,#c9b8ff)'), peach: css('Peach', 'linear-gradient(180deg,#ff9d76,#ffe2c9)'), noir: css('Noir', 'linear-gradient(180deg,#15161b,#3a3d48)'),
  p_game: { name: 'Game night', price: 1.99, set: 'play', css: scatter(split('🎮👾🕹️'), 'linear-gradient(135deg,#4527a8,#8a3fe0)') },
  p_space: { name: 'Outer space', price: 1.99, set: 'play', css: scatter(split('🚀🪐⭐'), 'linear-gradient(160deg,#111a4a,#3b3fa8)') },
  p_cat: { name: 'Cats', price: 1.99, set: 'wild', css: scatter(split('🐱🐾'), '#ffcf9e') },
  p_sea: { name: 'Reef', price: 1.99, set: 'wild', css: scatter(split('🐠🐙🐚'), 'linear-gradient(#37b6e8,#1273c4)') },
  p_pizza: { name: 'Pizza', price: 1.99, set: 'food', css: scatter(split('🍕'), '#ffb648') },
  p_fruit: { name: 'Fruit', price: 1.99, set: 'food', css: scatter(split('🍓🍋🍉'), '#ffe3ec') },
  p_party: { name: 'Party', price: 1.99, set: 'party', css: scatter(split('🎈🎉🎁'), '#ffd84d') },
  p_fire: { name: 'Fire', price: 1.99, set: 'party', css: scatter(split('🔥'), 'linear-gradient(#3b1230,#a82a1c)') },
  p_boo: { name: 'Haunted', price: 1.99, set: 'spooky', css: scatter(split('👻🎃🦇'), 'linear-gradient(#2a1a4d,#5a2f7d)') },
  p_bloom: { name: 'Blossom', price: 1.99, set: 'spring', css: scatter(split('🌸🌼🌷'), '#d9f2e1') },
};
export const THEMES = {
  default: { name: 'System', price: 0 },
  berry: { name: 'Berry', price: 0, v: ['#4a1030', '#63193f', '#ffeaf2', '#ff7fb0'] }, midnight: { name: 'Midnight', price: 0, v: ['#0b1330', '#16214a', '#e9eeff', '#6f9bff'] },
  ember: { name: 'Ember', price: 0, v: ['#3b1a12', '#55281b', '#fff0e6', '#ff9c5b'] }, moss: { name: 'Moss', price: 0, v: ['#12291f', '#1d3c2e', '#eafaf0', '#6fd99c'] },
  paper: { name: 'Paper', price: 0, v: ['#fff7e8', '#fffdf8', '#2b2218', '#d9652b'] }, sky: { name: 'Clear sky', price: 0, v: ['#dff0ff', '#ffffff', '#0d2440', '#1673e6'] },
  grape: { name: 'Grape', price: 0, v: ['#26164d', '#372468', '#f1ebff', '#a98bff'] }, ocean: { name: 'Ocean', price: 0, v: ['#06283d', '#0d3b57', '#e6f6ff', '#46c2ff'] }, coal: { name: 'Coal', price: 0, v: ['#16171b', '#24262d', '#f4f5f7', '#ffb648'] },
  mint: { name: 'Mint', price: 0, v: ['#e4f8ee', '#ffffff', '#0f3326', '#128a5e'] }, blush: { name: 'Blush', price: 0, v: ['#ffeaf0', '#ffffff', '#401525', '#d6336c'] }, lemon: { name: 'Lemon', price: 0, v: ['#fff8d6', '#fffef5', '#332a06', '#a06a00'] },
};
/** display name fonts */
export const FONTS = {
  clean: { name: 'Clean', css: '' }, bang: { name: 'Bang', css: "font-family:Bangers;font-weight:400;letter-spacing:.03em" }, mochi: { name: 'Mochi', css: "font-family:'Cherry Bomb One';font-weight:400" }, jelly: { name: 'Jelly', css: "font-family:Chicle;font-weight:400;font-size:1.06em" },
  future: { name: 'Future', css: "font-family:MuseoModerno;font-weight:800" }, castle: { name: 'Castle', css: "font-family:UnifrakturCook;font-weight:700;font-size:1.04em" }, pixel: { name: '8-bit', css: "font-family:'Pixelify Sans';font-weight:600" }, fang: { name: 'Fang', css: "font-family:'New Rocker';font-weight:400" },
  wide: { name: 'Billboard', css: "font-family:BioRhyme;font-weight:800;font-size:.86em" }, term: { name: 'Terminal', css: "font-family:VT323;font-weight:400;font-size:1.2em" }, riot: { name: 'Riot', css: "font-family:'Metal Mania';font-weight:400" }, diary: { name: 'Diary', css: "font-family:'Zilla Slab';font-weight:700" }, round: { name: 'Round', css: 'font-family:Fredoka;font-weight:600' },
};
/** display name effects and how many colours each takes */
export const NAMEFX = { solid: ['Solid', 1], gradient: ['Gradient', 2], neon: ['Neon', 1], toon: ['Toon', 1], pop: ['Pop', 1], gummy: ['Gummy', 1], prism: ['Prism', 5] };
export const PRISM = ['#ff5f6d', '#ffc371', '#47e6b1', '#3fa9ff', '#b56bff'];
export const SWATCH = ['#ffffff', '#ff4d5e', '#ff8a3c', '#ffc531', '#7ed957', '#1fc49a', '#35c9f0', '#3b82ff', '#7a5cff', '#c05cff', '#ff5fa8', '#8b93a7', '#1c1d24'];
/** whole-app colour themes: colours, angle, light or dark base */
export const APPTHEMES = { dawn: ['Dawn', ['#ffd9c2', '#ffe9f0', '#d6e6ff'], 160, 0], mintcup: ['Mint cup', ['#c9f5e0', '#f1fbe2'], 180, 0], lilac: ['Lilac', ['#e6dcff', '#ffe3f3'], 150, 0], lemonade: ['Lemonade', ['#fff2b8', '#ffd9c7'], 170, 0], tropic: ['Tropic', ['#06363f', '#0b5f5a', '#1e7a4c'], 160, 1], midnightblurple: ['Deep space', ['#0c0f2e', '#31206e', '#5a1f63'], 155, 1], embers: ['Embers', ['#1d0b0b', '#5b1a17', '#7a3a12'], 165, 1], reef: ['Reef', ['#04203f', '#0b4a78', '#0f7f8a'], 170, 1], forest: ['Forest', ['#0b1f17', '#1f4a31'], 180, 1], cherry: ['Cherry', ['#2b0718', '#6b1438'], 160, 1], dusk: ['City dusk', ['#151a3a', '#4b2a66', '#a14a5a'], 180, 1], steel: ['Steel', ['#14171d', '#2b3340'], 180, 1] };
export const SETS = {
  party: { name: 'Party', about: 'Balloons, crowns and a lot of fire.', c: '#8a3d06' },
  play: { name: 'Player one', about: 'Games, goals and rockets.', c: '#3c239c' },
  wild: { name: 'Wild', about: 'Cats, dogs, dinosaurs, one dragon.', c: '#0f5a55' },
  food: { name: 'Snack bar', about: 'Pizza first, then fruit.', c: '#a3222f' },
  spooky: { name: 'Spooky', about: 'For October, or all year.', c: '#33205c' },
  spring: { name: 'Seasons', about: 'Blossom, rainbows and snow.', c: '#1d5c8f' },
  elements: { name: 'Elements', about: 'Fire, water and weather.', c: '#8a2410' },
  sweet: { name: 'Sweet tooth', about: 'Hearts, ears and sugar.', c: '#a8285c' },
  winter: { name: 'Winter lights', about: 'Ice, string lights and a slow ember.', c: '#173a5e' },
  arcade: { name: 'Arcade', about: 'For people who check the leaderboard.', c: '#3a1456' },
  garden: { name: 'Garden', about: 'Petals, leaves, one pair of ears.', c: '#12503c' },
  space: { name: 'Orbit', about: 'Things that go round.', c: '#101d4a' },
};
export const KINDS = { deco: ['Avatar frame', DECOS], plate: ['Name colour', PLATES], effect: ['Profile effect', EFFECTS], banner: ['Banner', BANNERS] };
export const catalog = () => Object.entries(KINDS).flatMap(([kind, [label, all]]) => Object.entries(all).filter(([, x]) => x.price).map(([id, x]) => ({ kind, id, label, key: kind + ':' + id, ...x })));

/** Profile effect drawn on a canvas that covers the card. Stops itself when removed. */
export function runEffect(cv, type, still, mine) {
  const E = type === 'mine' ? mine?.e.filter(Boolean) || [] : EFFECTS[type]?.e, how = type === 'mine' ? mine?.how : 'fall', pics = E?.filter(u => art(u)).map(u => { const i = new Image(); i.src = art(u); return i; });
  const g = cv.getContext('2d'); let W, H, last = 0; const R = Math.random;
  const fit = () => { const d = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * d; cv.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); }; fit();
  const N = { sparkles: 26, bubbles: 18, petals: 20, lights: 22, confetti: 34, comets: 7, embers: 44, rain: 60, fireflies: 18, matrix: 16, love: 18 }[type] || (pics?.length ? 20 : 0); if (!N) return;
  const C = { petals: ['#ffb7d0', '#ff8fb5', '#ffd9e6'], confetti: ['#ff4d6d', '#ffd23f', '#3ddc97', '#4d9dff'], lights: ['#ffd97a', '#ffb6c9', '#a7e3ff', '#c9ffb0'] }[type] || ['#fff'];
  const A = Array.from({ length: N }, (_, i) => ({ x: R(), y: R(), r: R(), v: .5 + R(), p: R() * 7, c: C[i % C.length] }));
  const draw = t => {
    if (cv.clientWidth !== W || cv.clientHeight !== H) fit(); g.clearRect(0, 0, W, H);
    if (type === 'lights') { g.strokeStyle = '#0006'; g.lineWidth = 1.5; for (let row = 0; row < 2; row++) { g.beginPath(); for (let x = 0; x <= W; x += 6) { const y = 16 + row * 26 + Math.abs(Math.sin(x / W * Math.PI * (2 + row))) * 26; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } A.forEach((a, i) => { const row = i % 2, x = (Math.floor(i / 2) + .5) / (N / 2) * W, y = 20 + row * 26 + Math.abs(Math.sin(x / W * Math.PI * (2 + row))) * 26, k = .55 + .45 * Math.sin(t * 2 + a.p); g.globalAlpha = k * .35; g.fillStyle = a.c; g.beginPath(); g.arc(x, y, 11, 0, 7); g.fill(); g.globalAlpha = k; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }); g.globalAlpha = 1; return; }
    if (pics) { A.forEach((a, i) => { const im = pics[i % pics.length]; if (!im.complete || !im.naturalWidth) return; const z = 20 + a.r * 20, k = (a.y + t * .07 * a.v) % 1, y = how === 'rise' ? H + z - k * (H + z * 2) : how === 'float' ? a.y * H + Math.sin(t * .7 * a.v + a.p) * 16 : k * (H + z * 2) - z, x = a.x * W + Math.sin(t * .8 * a.v + a.p) * 14; g.save(); g.translate(x, y); g.rotate(Math.sin(t * .9 * a.v + a.p) * .35); g.globalAlpha = how === 'float' ? .55 + .45 * Math.sin(t * a.v + a.p) ** 2 : .95; g.drawImage(im, -z / 2, -z / 2, z, z); g.restore(); }); g.globalAlpha = 1; return; }
    for (const a of A) {
      if (type === 'sparkles') { const k = Math.max(0, Math.sin(t * 1.6 * a.v + a.p)), s = (4 + a.r * 9) * k, x = a.x * W, y = a.y * H; g.globalAlpha = k; g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x, y - s); g.quadraticCurveTo(x, y, x + s, y); g.quadraticCurveTo(x, y, x, y + s); g.quadraticCurveTo(x, y, x - s, y); g.quadraticCurveTo(x, y, x, y - s); g.fill(); }
      if (type === 'bubbles') { const y = H - ((a.y * H + t * 26 * a.v) % (H + 60)) + 30, x = a.x * W + Math.sin(t + a.p) * 12, s = 5 + a.r * 15; g.globalAlpha = .75; g.strokeStyle = '#fff'; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, s, 0, 7); g.stroke(); g.globalAlpha = .12; g.fillStyle = '#fff'; g.fill(); g.globalAlpha = .9; g.beginPath(); g.arc(x - s * .35, y - s * .35, s * .16, 0, 7); g.fill(); }
      if (type === 'petals' || type === 'confetti') { const y = ((a.y * H + t * 34 * a.v) % (H + 40)) - 20, x = a.x * W + Math.sin(t * .9 + a.p) * 26; g.save(); g.translate(x, y); g.rotate(t * a.v + a.p); g.scale(1, Math.cos(t * 1.7 * a.v + a.p)); g.globalAlpha = .95; g.fillStyle = a.c; g.beginPath(); if (type === 'petals') { g.moveTo(0, -8); g.bezierCurveTo(7, -5, 6, 5, 0, 8); g.bezierCurveTo(-6, 5, -7, -5, 0, -8); } else g.rect(-3.5, -6, 7, 12); g.fill(); g.restore(); }
      const X = a.x * W, Y = a.y * H;
      if (type === 'comets') { const k = (t * .28 * a.v + a.r) % 1, x = (a.x * 1.4 - .2) * W + k * W * .7, y = a.y * H * .6 + k * H * .35, l = g.createLinearGradient(x, y, x - 90, y - 45); g.globalAlpha = Math.sin(Math.min(1, k * 1.6) * Math.PI); l.addColorStop(0, '#fff'); l.addColorStop(1, '#9fc4ff00'); g.strokeStyle = l; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 90, y - 45); g.stroke(); }
      if (type === 'embers') { const k = (t * .16 * a.v + a.y) % 1; g.globalAlpha = (1 - k) * .95; g.fillStyle = k < .35 ? '#ffe28a' : k < .7 ? '#ff8a2b' : '#e0381b'; g.beginPath(); g.arc(X + Math.sin(t * 1.4 + a.p) * 16 * k, H - k * H * .95, 1 + a.r * 2.4 * (1 - k * .6), 0, 7); g.fill(); }
      if (type === 'rain') { const y = (Y + t * 620 * a.v) % (H + 40) - 20; g.globalAlpha = .5; g.strokeStyle = '#bfe0ff'; g.lineWidth = 1.3; g.beginPath(); g.moveTo(X, y); g.lineTo(X - 3, y + 16 * a.v); g.stroke(); }
      if (type === 'fireflies') { const x = X + Math.sin(t * .5 * a.v + a.p) * 34, y = Y + Math.cos(t * .4 * a.v + a.p * 2) * 26, r = 9, l = g.createRadialGradient(x, y, 0, x, y, r); g.globalAlpha = Math.max(0, Math.sin(t * 1.3 * a.v + a.p)); l.addColorStop(0, '#fff7b0'); l.addColorStop(.3, '#d9f24e'); l.addColorStop(1, '#d9f24e00'); g.fillStyle = l; g.fillRect(x - r, y - r, r * 2, r * 2); }
      if (type === 'matrix') { const i = A.indexOf(a), x = (i + .5) / N * W, y0 = (Y + t * 110 * a.v) % (H + 160); g.font = '600 13px VT323,monospace'; for (let j = 0; j < 9; j++) { g.globalAlpha = (1 - j / 9) * .85; g.fillStyle = j ? '#35f0a0' : '#eafff4'; g.fillText(String.fromCharCode(0x30A1 + (i * 7 + j * 13 + (t * 5 | 0)) % 80), x, y0 - j * 14); } }
      if (type === 'love') { const k = (t * .13 * a.v + a.y) % 1, y = H - k * (H + 40), s = .5 + a.r * .9; g.save(); g.translate(X + Math.sin(t + a.p) * 14, y); g.scale(s, s); g.globalAlpha = Math.min(1, (1 - k) * 2) * .9; g.fillStyle = ['#ff4f7e', '#ff8fb0', '#ffc2d3'][A.indexOf(a) % 3]; g.beginPath(); g.moveTo(0, 9); g.bezierCurveTo(-18, -4, -9, -15, 0, -6); g.bezierCurveTo(9, -15, 18, -4, 0, 9); g.fill(); g.restore(); }
    } g.globalAlpha = 1;
  };
  if (still) { draw(2); pics?.forEach(i => i.addEventListener('load', () => draw(2))); return; }
  (function f(n) { if (last && !cv.isConnected) return; last = n || 0; if (cv.isConnected && cv.offsetParent) draw((n || 0) / 1000); requestAnimationFrame(f); })();
}

const cube = (top, l, r, ink, sk = '') => `<g ${sk}><path d="M60 24 90 41 60 58 30 41Z" fill="${top}"/><path d="M30 41 60 58V94L30 77Z" fill="${l}"/><path d="M90 41 60 58V94L90 77Z" fill="${r}"/></g><g fill="${ink}" font-family="Figtree,sans-serif" font-weight="900" font-size="27" text-anchor="middle"><text transform="matrix(1 .567 0 1 45 77)">R</text><text transform="matrix(1 -.567 0 1 75 77)">B</text></g><path d="M52 36.500 70 41 56 46.500Z" fill="${ink}"/>`;
export const ICONS = {
  glass: { name: 'Classic', bg: ['#5b94ff', '#1f55ee'], body: cube('#ffffff', '#e3ecff', '#b9ceff', '#1d4fe0') },
  neon: { name: 'Dark', bg: ['#23252e', '#0b0c10'], body: cube('#3b3f4d', '#2a2d38', '#1d2028', '#ffffff', 'stroke="#7fb0ff" stroke-width="1.500" stroke-linejoin="round"') },
  gold: { name: 'Gold', bg: ['#3a2c10', '#171004'], body: cube('#ffe6a1', '#f4c04a', '#c98f1e', '#3a2605'), plan: 'plus' },
  sunset: { name: 'Sunset', bg: ['#ff7a4d', '#c8327a'], body: cube('#fff3e6', '#ffd9b8', '#ffb38a', '#b3265f'), plan: 'plus' },
  mint: { name: 'Mint', bg: ['#4fe0b0', '#0d8f74'], body: cube('#ffffff', '#dffbf0', '#aaf0d6', '#0b7a62'), plan: 'plus' },
  grape: { name: 'Grape', bg: ['#9a6bff', '#4a1fb8'], body: cube('#ffffff', '#ece3ff', '#cdb9ff', '#4a1fb8'), plan: 'plus' },
  mono: { name: 'Mono', bg: ['#ffffff', '#e6e8ee'], body: cube('#4a4e5c', '#24262e', '#0f1014', '#ffffff'), plan: 'plus' },
  ice: { name: 'Ice', bg: ['#ffffff', '#cfe9fa'], body: cube('#d8f3ff', '#7fcdf5', '#3c9fdd', '#ffffff') },
};
export const logo = (k = 'glass', s = 64, square) => { const i = ICONS[k] || ICONS.glass, id = 'lg' + k; return `<svg class="logo" width="${s}" height="${s}" viewBox="0 0 120 120" role="img" aria-label="RB App"><defs><linearGradient id="${id}" x2="0" y2="1"><stop stop-color="${i.bg[0]}"/><stop offset="1" stop-color="${i.bg[1]}"/></linearGradient></defs><rect width="120" height="120" rx="${square ? 0 : 29}" fill="url(#${id})"/>${square ? '' : '<rect x="1" y="1" width="118" height="118" rx="28" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'}${i.body}</svg>`; };
