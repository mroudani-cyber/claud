// The edit, as data. Picture (film.js) and sound (engine/sound.js) both read it.
export const FPS = 30, DURATION = 51;
export const S = { open: 0, expose: 7.5, game: 17.5, war: 25, data: 35, wall: 43 };
export const cues = [
  // [time, sound, options]
  [0, 'drone', { len: 17.5, note: 36, gain: .5 }],
  [.5, 'paper', {}], [1.0, 'whoosh', { len: 1.6, gain: .35 }],
  [3.05, 'tick', {}], [3.17, 'tick', {}], [3.29, 'tick', {}], [3.41, 'tick', {}], [3.56, 'hit', { gain: .55 }],
  [4.9, 'marker', { len: .5 }],
  [5.5, 'riser', { len: 2 }], [6.9, 'whoosh', { len: .8, gain: .8 }], [7.5, 'hit', { gain: 1 }],
  [8.1, 'shutter', {}], [9.4, 'whoosh', { len: 1.3, gain: .5 }], [10.55, 'paper', {}], [10.9, 'marker', { len: .7 }], [11.9, 'marker', { len: .5 }],
  [12.7, 'whoosh', { len: 1.4, gain: .5 }], [14.3, 'glitch', {}], [14.9, 'hit', { gain: .9 }], [15.05, 'pulse', { len: 2.2 }],
  [16.95, 'whoosh', { len: 1.1, gain: .9 }],
  [17.2, 'pad', { len: 8, chord: [48, 55, 60, 64, 67], gain: .5 }], [17.3, 'wind', { len: 7.5 }],
  [20.6, 'counter', { len: 1.9 }], [22.5, 'hit', { gain: .8 }],
  [24.1, 'ink', { len: 1.9 }], [24.6, 'drone', { len: 10.6, note: 33, gain: .6 }],
  [25.6, 'typing', { n: 11 }], [27, 'rumble', { len: 7.5 }],
  [28.1, 'march', { len: 6.4 }], [28.2, 'marker', { len: .9 }], [30.9, 'thud', {}], [31.05, 'thud', {}], [31.2, 'thud', {}], [31.35, 'thud', {}], [31.5, 'thud', {}],
  [32.6, 'hit', { gain: 1 }], [34.75, 'whoosh', { len: .5, gain: 1 }],
  [35, 'drone', { len: 8.5, note: 38, gain: .4 }], [35.3, 'climb', { len: 5.4 }],
  [36.0, 'tick', {}], [40.7, 'hit', { gain: 1 }], [41.6, 'riser', { len: 1.6 }],
  [43.1, 'pad', { len: 8, chord: [36, 48, 55, 58, 63, 67], gain: .7 }], [43.1, 'whoosh', { len: 2.4, gain: .5 }],
  [46.6, 'tick', {}], [46.75, 'tick', {}], [46.9, 'tick', {}], [47.05, 'hit', { gain: 1 }],
];
