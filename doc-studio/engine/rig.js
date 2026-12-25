// Camera rig + easing. Pure functions of time: any frame can be rendered on its own.
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const ramp = (t, a, b) => clamp((t - a) / (b - a));

export function bezier(x1, y1, x2, y2) {
  const f = (a, b, s) => 3 * a * s * (1 - s) ** 2 + 3 * b * s * s * (1 - s) + s ** 3;
  return (u) => {
    if (u <= 0) return 0;
    if (u >= 1) return 1;
    let lo = 0, hi = 1;
    for (let i = 0; i < 22; i++) {
      const m = (lo + hi) / 2;
      f(x1, x2, m) < u ? (lo = m) : (hi = m);
    }
    return f(y1, y2, (lo + hi) / 2);
  };
}

// After Effects "Keyframe Velocity: speed 0, influence N%" on both keys.
export const influence = (a = 65, b = a) => bezier(a / 100, 0, 1 - b / 100, 1);
export const ease = {
  cam: influence(65),        // default camera move
  heavy: influence(80),      // big reveals
  out: bezier(0.16, 1, 0.3, 1), // elements arriving
  in: bezier(0.7, 0, 0.84, 0),  // elements leaving, push-throughs
  soft: influence(33),
  linear: (u) => u,
};

export function rng(seed = 1) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const wob = (t, k) =>
  Math.sin(t * 1.13 + k * 7.1) * 0.5 + Math.sin(t * 2.37 + k * 3.7) * 0.3 + Math.sin(t * 4.9 + k * 1.9) * 0.12;

/*
 * A pose: { pos:[x,y,z], rot:[tilt,pan,roll] deg, mm, focus, blur }
 *   mm    focal length on a 36mm-wide sensor (24 wide .. 85 tele)
 *   focus distance to the sharp plane
 *   blur  lens radius in world units (0 = everything sharp)
 *
 * moves: [{ at, to, pose, ease, settle }]
 * Moves ADD, like a chain of parented nulls: one may start before the last has
 * finished, which gives a curved path and no dead stops between shots.
 * `settle` is the share of the move left to glide out after `to`.
 */
export function rig(start, moves = [], { handheld = 0.012, tail = 2 } = {}) {
  const base = { rot: [0, 0, 0], mm: 50, focus: 10, blur: 0.05, ...start };
  const flat = (p) => [...p.pos, ...p.rot, p.mm, p.focus, p.blur];
  let prev = base;
  const steps = moves.map((m) => {
    const next = { ...prev, ...m.pose };
    const a = flat(prev), b = flat(next);
    prev = next;
    return { ...m, d: b.map((v, i) => v - a[i]), e: m.ease || ease.cam, settle: m.settle ?? 0.06 };
  });
  const b0 = flat(base);
  return (t) => {
    const v = b0.slice();
    for (const s of steps) {
      if (t <= s.at) continue;
      const main = s.e(ramp(t, s.at, s.to));
      const glide = ease.cam(ramp(t, s.at, s.to + tail));
      // focus and lens finish on time, only the body of the camera drifts
      for (let i = 0; i < 9; i++) v[i] += s.d[i] * (i < 6 ? lerp(main, glide, s.settle) : main);
    }
    const h = handheld;
    return {
      pos: [v[0] + wob(t, 1) * h * 2, v[1] + wob(t, 2) * h * 2, v[2]],
      rot: [v[3] + wob(t, 3) * h * 14, v[4] + wob(t, 4) * h * 14, v[5] + wob(t, 5) * h * 8],
      mm: v[6], focus: Math.max(0.1, v[7]), blur: Math.max(0, v[8]),
    };
  };
}
