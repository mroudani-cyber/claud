import React from "react";
import { Easing, Img, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/fonts";

// fonts are bundled in public/fonts so renders never depend on the network
for (const [family, w] of [["Teko", "500"], ["Teko", "600"], ["Teko", "700"], ["Inter", "500"], ["Inter", "700"], ["Inter", "800"]]) {
  loadFont({ family, url: staticFile(`fonts/${family}-${w}.ttf`), weight: w });
}
export const TEKO = "Teko";
export const INTER = "Inter";

export const RED = "#E3172B";
export const RED2 = "#FF3B4E";
export const BLACK = "#060607";
export const MUTED = "#A1A1AA";

export const snap = Easing.bezier(0.16, 1, 0.3, 1);
export const whip = Easing.bezier(0.7, 0, 0.2, 1);
export const inout = Easing.bezier(0.65, 0, 0.35, 1);

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
/** clamped interpolate */
export const ip = (f: number, i: number[], o: number[], easing = snap) =>
  interpolate(f, i, o, { ...C, easing });

export const mc = (p: string) => staticFile(`mc/${p}.png`);
export const pixel: React.CSSProperties = { imageRendering: "pixelated" };

/* ---------- 3D stage: perspective + a camera wrapper ---------- */
export const Stage: React.FC<{
  camera: string;
  perspective?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ camera, perspective = 1400, children, style }) => (
  <div style={{ position: "absolute", inset: 0, perspective, perspectiveOrigin: "50% 50%", overflow: "hidden", ...style }}>
    <div style={{ position: "absolute", left: "50%", top: "50%", transformStyle: "preserve-3d", transform: camera }}>
      {children}
    </div>
  </div>
);

/** A layer placed in 3D space, centred on its point */
export const L: React.FC<{ t: string; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, children, style }) => (
  <div style={{ position: "absolute", left: 0, top: 0, transformStyle: "preserve-3d", transform: `${t}`, ...style }}>
    <div style={{ transform: "translate(-50%, -50%)", transformStyle: "preserve-3d" }}>{children}</div>
  </div>
);

/* ---------- a pixel item extruded into a thick 3D object ---------- */
export const Item3D: React.FC<{ src: string; size: number; depth?: number; glow?: string }> = ({ src, size, depth = 26, glow }) => {
  const n = 10;
  return (
    <div style={{ width: size, height: size, position: "relative", transformStyle: "preserve-3d" }}>
      {glow ? <div style={{ position: "absolute", inset: "-20%", borderRadius: "50%", background: `radial-gradient(circle, ${glow}, transparent 65%)`, transform: `translateZ(${-depth}px)` }} /> : null}
      {Array.from({ length: n }).map((_, i) => {
        const z = (i / (n - 1) - 0.5) * depth;
        const edge = i !== 0 && i !== n - 1;
        return (
          <Img
            key={i}
            src={src}
            style={{
              ...pixel,
              position: "absolute",
              inset: 0,
              width: size,
              height: size,
              transform: `translateZ(${z}px)`,
              filter: edge ? "brightness(0.42)" : undefined,
            }}
          />
        );
      })}
    </div>
  );
};

/* ---------- textured cube (block) ---------- */
/** lite: skip back and bottom faces (never seen from the cameras used), half the 3D layers */
export const Block: React.FC<{ s: number; side: string; top?: string; tint?: string; lite?: boolean }> = ({ s, side, top, tint, lite }) => {
  const face = (t: string, src: string, shade: number) => (
    <div
      style={{
        position: "absolute",
        width: s,
        height: s,
        left: -s / 2,
        top: -s / 2,
        transform: t,
        backfaceVisibility: "hidden",
        filter: `brightness(${shade})`,
      }}
    >
      <Img src={src} style={{ ...pixel, position: "absolute", inset: 0, width: "100%", height: "100%" }} />
      {tint ? <div style={{ position: "absolute", inset: 0, background: tint, mixBlendMode: "multiply" }} /> : null}
    </div>
  );
  const tp = top ?? side;
  return (
    <div style={{ position: "relative", transformStyle: "preserve-3d" }}>
      {face(`translateZ(${s / 2}px)`, side, 0.82)}
      {lite ? null : face(`rotateY(180deg) translateZ(${s / 2}px)`, side, 0.6)}
      {face(`rotateY(90deg) translateZ(${s / 2}px)`, side, 0.66)}
      {face(`rotateY(-90deg) translateZ(${s / 2}px)`, side, 0.74)}
      {face(`rotateX(90deg) translateZ(${s / 2}px)`, tp, 1)}
      {lite ? null : face(`rotateX(-90deg) translateZ(${s / 2}px)`, tp, 0.45)}
    </div>
  );
};

/* ---------- Minecraft player from a 64x64 skin, in CSS 3D ---------- */
const Box: React.FC<{ u: number; v: number; w: number; h: number; d: number; S: number; skin: string; t?: string }> = ({ u, v, w, h, d, S, skin, t = "" }) => {
  const f = (fu: number, fv: number, fw: number, fh: number, tr: string, shade: number) => (
    <div
      style={{
        position: "absolute",
        width: fw * S,
        height: fh * S,
        left: (-fw * S) / 2,
        top: (-fh * S) / 2,
        transform: tr,
        backfaceVisibility: "hidden",
        overflow: "hidden",
        filter: `brightness(${shade})`,
      }}
    >
      <Img src={skin} style={{ ...pixel, position: "absolute", left: -fu * S, top: -fv * S, width: 64 * S, height: 64 * S, maxWidth: "none" }} />
    </div>
  );
  return (
    <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: t }}>
      {f(u + d, v + d, w, h, `translateZ(${(d * S) / 2}px)`, 0.95)}
      {f(u + 2 * d + w, v + d, w, h, `rotateY(180deg) translateZ(${(d * S) / 2}px)`, 0.55)}
      {f(u, v + d, d, h, `rotateY(-90deg) translateZ(${(w * S) / 2}px)`, 0.72)}
      {f(u + d + w, v + d, d, h, `rotateY(90deg) translateZ(${(w * S) / 2}px)`, 0.72)}
      {f(u + d, v, w, d, `rotateX(90deg) translateZ(${(h * S) / 2}px)`, 1.05)}
      {f(u + d + w, v, w, d, `rotateX(-90deg) translateZ(${(h * S) / 2}px)`, 0.4)}
    </div>
  );
};

/** Player standing with feet at the origin. swing: arm swing in deg. item: held item src. */
export const Player: React.FC<{ S?: number; skin?: string; swing?: number; walk?: number; item?: string; look?: number }> = ({
  S = 10,
  skin = mc("entity/steve"),
  swing = 0,
  walk = 0,
  item,
  look = 0,
}) => {
  const y = (px: number) => px * S;
  return (
    <div style={{ position: "absolute", transformStyle: "preserve-3d" }}>
      {/* legs, pivot at hip (y=-12) */}
      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translate3d(${y(-2)}px, ${y(-12)}px, 0) rotateX(${walk}deg)` }}>
        <Box u={0} v={16} w={4} h={12} d={4} S={S} skin={skin} t={`translateY(${y(6)}px)`} />
      </div>
      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translate3d(${y(2)}px, ${y(-12)}px, 0) rotateX(${-walk}deg)` }}>
        <Box u={16} v={48} w={4} h={12} d={4} S={S} skin={skin} t={`translateY(${y(6)}px)`} />
      </div>
      {/* body */}
      <Box u={16} v={16} w={8} h={12} d={4} S={S} skin={skin} t={`translateY(${y(-18)}px)`} />
      {/* right arm (viewer's left) with item, pivot at shoulder */}
      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translate3d(${y(-6)}px, ${y(-22)}px, 0) rotateX(${-swing}deg)` }}>
        <Box u={40} v={16} w={4} h={12} d={4} S={S} skin={skin} t={`translateY(${y(4)}px)`} />
        {item ? (
          <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translate3d(${y(-7)}px, ${y(2)}px, ${y(2)}px) rotateY(90deg) rotateZ(-45deg)` }}>
            <Item3D src={item} size={y(14)} depth={S * 1.4} />
          </div>
        ) : null}
      </div>
      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translate3d(${y(6)}px, ${y(-22)}px, 0) rotateX(${walk * 0.8}deg)` }}>
        <Box u={32} v={48} w={4} h={12} d={4} S={S} skin={skin} t={`translateY(${y(4)}px)`} />
      </div>
      {/* head, pivot at neck */}
      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translateY(${y(-24)}px) rotateY(${look}deg)` }}>
        <Box u={0} v={0} w={8} h={8} d={8} S={S} skin={skin} t={`translateY(${y(-4)}px)`} />
      </div>
    </div>
  );
};

/* ---------- embers / particles ---------- */
export const Embers: React.FC<{ n?: number; seed?: string; color?: string; speed?: number }> = ({ n = 60, seed = "e", color = RED2, speed = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const x = random(seed + i) * 1920;
        const s = 2 + random(seed + "s" + i) * 5;
        const v = (0.6 + random(seed + "v" + i) * 1.8) * speed;
        const y = 1120 - ((f * v + random(seed + "y" + i) * 1200) % 1240);
        const sway = Math.sin(f / 30 + i) * 18;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x + sway,
              top: y,
              width: s,
              height: s,
              background: i % 5 === 0 ? "#fff" : color,
              opacity: (0.25 + random(seed + "o" + i) * 0.5) * (0.75 + 0.25 * Math.sin(f / 9 + i)),
              borderRadius: s,
              boxShadow: `0 0 ${s * 3}px ${color}`,
            }}
          />
        );
      })}
    </div>
  );
};

/* ---------- finishing: grain, vignette ---------- */
export const Finish: React.FC = () => {
  return (
    <>
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.75) 100%)", pointerEvents: "none" }} />
      <Img
        src={"data:image/svg+xml;utf8," + encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' width='1920' height='1080'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(#n)'/></svg>")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.06, pointerEvents: "none" }}
      />
    </>
  );
};

/** Small caps label */
export const Tag: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: "0.2em", textTransform: "uppercase", color: RED2, ...style }}>{children}</div>
);

/** Masked line reveal for headlines */
export const Reveal: React.FC<{ at: number; children: React.ReactNode; dur?: number; style?: React.CSSProperties }> = ({ at, children, dur = 16, style }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ overflow: "hidden", paddingTop: 6, ...style }}>
      <div style={{ translate: `0 ${ip(f, [at, at + dur], [110, 0])}%`, filter: `blur(${ip(f, [at, at + dur], [10, 0])}px)` }}>{children}</div>
    </div>
  );
};

export const Bg: React.FC<{ glow?: string; x?: number; y?: number }> = ({ glow = "rgba(227,23,43,.22)", x = 50, y = 60 }) => (
  <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at ${x}% ${y}%, ${glow}, transparent 55%), ${BLACK}` }} />
);
