import React from "react";
import { AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Bg, Block, Embers, INTER, Item3D, L, Player, RED, RED2, Reveal, Stage, TEKO, Tag, inout, ip, mc, pixel, snap } from "./kit";

const H: React.CSSProperties = { fontFamily: TEKO, fontWeight: 700, color: "#fff", textTransform: "uppercase", lineHeight: 0.86, margin: 0 };

/** Every scene leaves with a fast whip: blur + push */
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const useExit = (_dur: number) => ({}) as React.CSSProperties;

/* ============ 1. Cold open: sword + logo slam ============ */
export const Open: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const hit = 58;
  const shake = f >= hit && f < hit + 12 ? (random("sh" + f) - 0.5) * ip(f, [hit, hit + 14], [14, 0], inout) : 0;
  const cam = `translate3d(${shake}px, ${shake * 0.6}px, ${ip(f, [0, hit], [-500, 0])}px) rotateZ(${ip(f, [0, hit], [6, 0])}deg)`;
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow={`rgba(227,23,43,${ip(f, [hit - 4, hit + 30], [0.05, 0.3])})`} />
      <Embers n={70} seed="open" speed={1.4} />
      <Stage camera={cam}>
        {/* sword spins out of the dark, then flies behind the logo */}
        <L t={`translate3d(${ip(f, [hit, hit + 40], [0, 640])}px, ${ip(f, [hit, hit + 40], [0, -60])}px, ${ip(f, [0, hit - 6], [-1800, 120], snap) + ip(f, [hit, hit + 40], [0, -500])}px) rotateY(${ip(f, [0, hit - 4], [900, 25], snap) + ip(f, [hit, d], [0, 40], inout)}deg) rotateZ(-45deg)`}>
          <div style={{ opacity: ip(f, [0, 10], [0, 1]), filter: `blur(${ip(f, [hit, hit + 30], [0, 6])}px)` }}>
            <Item3D src={mc("item/diamond_sword")} size={420} depth={46} glow="rgba(120,255,255,.5)" />
          </div>
        </L>
        {/* logo */}
        <L t={`translateZ(${ip(f, [hit - 4, hit + 14], [420, 0], snap)}px)`}>
          <div style={{ opacity: ip(f, [hit - 4, hit + 4], [0, 1]), filter: `blur(${ip(f, [hit - 4, hit + 10], [16, 0])}px)`, textAlign: "center" }}>
            <Img src={staticFile("brand/logo.png")} style={{ width: 760, filter: "drop-shadow(0 0 60px rgba(227,23,43,.55))" }} />
            <Tag style={{ marginTop: 18, fontSize: 30, opacity: ip(f, [hit + 14, hit + 30], [0, 1]), letterSpacing: `${ip(f, [hit + 14, hit + 60], [0.6, 0.32])}em`, color: "#fff" }}>
              Cracked Minecraft PvP
            </Tag>
          </div>
        </L>
      </Stage>
      {/* red slash across the frame */}
      <div
        style={{
          position: "absolute",
          left: -200,
          right: -200,
          top: "50%",
          height: ip(f, [hit - 6, hit, hit + 10], [4, 26, 0], inout),
          background: `linear-gradient(90deg, transparent, ${RED2} 30%, #fff 50%, ${RED2} 70%, transparent)`,
          rotate: "-14deg",
          scale: `${ip(f, [hit - 8, hit - 1], [0, 1.2])} 1`,
          boxShadow: `0 0 60px ${RED}`,
          opacity: ip(f, [hit - 8, hit - 6, hit + 8, hit + 12], [0, 1, 1, 0], inout),
        }}
      />
    </AbsoluteFill>
  );
};

/* ============ 2. Version tunnel ============ */
const VERSIONS = ["1.8", "1.9", "1.12", "1.16", "1.17", "1.19", "1.20", "1.21"];
export const Versions: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const gap = 760;
  const travel = ip(f, [0, 120], [0, gap * (VERSIONS.length - 1) + 600], inout);
  const head = 112;
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow="rgba(227,23,43,.16)" y={50} />
      <Stage camera={`translateZ(${travel}px) rotateZ(${ip(f, [0, 120], [-4, 4], inout)}deg)`} perspective={900}>
        {VERSIONS.map((v, i) => {
          const side = i % 2 ? 1 : -1;
          const rel = travel - (i * gap + 300); // 0 = at the camera plane
          const fog = ip(rel, [-1500, -700, -150, 250], [0, 1, 1, 0], (x) => x);
          return (
            <L key={v} t={`translate3d(${side * 300}px, ${(i % 3) * 60 - 60}px, ${-i * gap - 300}px) rotateY(${-side * 18}deg)`}>
              <div style={{ ...H, fontSize: 330, opacity: (i === VERSIONS.length - 1 ? Math.max(fog, ip(rel, [-1900, -900], [0, 1], (x) => x)) : fog) * ip(f, [head - 2, head + 10], [1, 0], inout), color: i === VERSIONS.length - 1 ? RED : "#fff", textShadow: "0 0 50px rgba(227,23,43,.5)" }}>{v}</div>
            </L>
          );
        })}
        {/* tunnel walls of blocks */}
        {Array.from({ length: 26 }).map((_, i) => {
          const a = (i / 26) * Math.PI * 2;
          const z = -((i * 397) % (gap * VERSIONS.length)) - 200;
          const tex = ["obsidian", "crying_obsidian", "polished_blackstone_bricks", "deepslate_tiles"][i % 4];
          const near = travel + z; // 0 = camera plane
          if (near > -150) return null;
          return (
            <L key={i} style={{ opacity: ip(near, [-2600, -1600, -600, -200], [0, 1, 1, 0], (x) => x) }} t={`translate3d(${Math.cos(a) * 1150}px, ${Math.sin(a) * 700}px, ${z}px) rotateX(${i * 37}deg) rotateY(${i * 53 + f}deg)`}>
              <Block s={150} side={mc("block/" + tex)} />
            </L>
          );
        })}
      </Stage>
      {/* headline lands after the tunnel */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", background: `rgba(0,0,0,${ip(f, [head - 10, head + 6], [0, 0.72])})` }}>
        <div style={{ textAlign: "center", opacity: f >= head - 2 ? 1 : 0 }}>
          <Reveal at={head}>
            <h1 style={{ ...H, fontSize: 210 }}>One server.</h1>
          </Reveal>
          <Reveal at={head + 7}>
            <h1 style={{ ...H, fontSize: 210, color: RED }}>Every version.</h1>
          </Reveal>
          <div style={{ display: "flex", gap: 22, justifyContent: "center", marginTop: 34 }}>
            {["1.8 – 1.21", "Cracked", "Premium"].map((t, i) => (
              <div
                key={t}
                style={{
                  fontFamily: INTER,
                  fontWeight: 800,
                  fontSize: 38,
                  color: "#fff",
                  padding: "14px 34px",
                  border: "2px solid rgba(255,255,255,.22)",
                  background: i === 0 ? RED : "rgba(255,255,255,.06)",
                  borderRadius: 999,
                  opacity: ip(f, [head + 18 + i * 5, head + 28 + i * 5], [0, 1]),
                  translate: `0 ${ip(f, [head + 18 + i * 5, head + 30 + i * 5], [40, 0])}px`,
                }}
              >
                {t}
              </div>
            ))}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ============ 3. Kit ring with focus pulls ============ */
const KITS: [string, string][] = [
  ["sword", "Sword"],
  ["axe", "Axe"],
  ["mace", "Mace"],
  ["crystal", "Crystal"],
  ["uhc", "UHC"],
  ["pot", "Pot"],
  ["nethpot", "Neth Pot"],
  ["sumo", "Sumo"],
];
export const Kits: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const t0 = 26, step = 25;
  // continuous stop index: eases to each stop
  let pos = 0;
  for (let i = 1; i < KITS.length; i++) pos += ip(f, [t0 + i * step - 12, t0 + i * step], [0, 1], snap);
  // active kit is shown by crossfading names below
  const R = 560;
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow="rgba(227,23,43,.25)" y={72} />
      <Embers n={30} seed="kits" speed={0.6} />
      <Stage camera={`translateY(${ip(f, [0, 40], [260, 60])}px) translateZ(${ip(f, [0, 40], [-900, -380])}px) rotateX(${ip(f, [0, 40], [-38, -12])}deg)`}>
        {/* floor grid */}
        <L t="translateY(250px) rotateX(90deg)">
          <div
            style={{
              width: 3200,
              height: 3200,
              backgroundImage: `linear-gradient(rgba(227,23,43,.35) 2px, transparent 2px), linear-gradient(90deg, rgba(227,23,43,.35) 2px, transparent 2px)`,
              backgroundSize: "120px 120px",
              maskImage: "radial-gradient(circle, #000 10%, transparent 55%)",
            }}
          />
        </L>
        <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `rotateY(${-pos * 45}deg)` }}>
          {KITS.map(([k], i) => {
            const dist = Math.min(Math.abs(i - pos), KITS.length - Math.abs(i - pos));
            return (
              <L key={k} t={`rotateY(${i * 45}deg) translateZ(${R}px) rotateY(${pos * 45 - i * 45}deg) translateY(${Math.sin((f + i * 12) / 14) * 12}px)`}>
                <div
                  style={{
                    opacity: ip(f, [i * 3, i * 3 + 14], [0, 1]),
                    filter: `blur(${Math.min(dist * 5, 14)}px) brightness(${1 - Math.min(dist, 2) * 0.25})`,
                    scale: String(1 + Math.max(0, 1 - dist) * 0.5),
                  }}
                >
                  <Item3D src={staticFile(`kits/${k}.png`)} size={240} depth={30} glow={dist < 0.5 ? "rgba(227,23,43,.8)" : undefined} />
                </div>
              </L>
            );
          })}
        </div>
      </Stage>
      <div style={{ position: "absolute", left: 140, top: 130 }}>
        <Reveal at={6}>
          <Tag>Pick your fight</Tag>
        </Reveal>
        <Reveal at={10}>
          <h1 style={{ ...H, fontSize: 150 }}>
            <span style={{ color: RED }}>8</span> kits
          </h1>
        </Reveal>
      </div>
      {/* active kit name */}
      <div style={{ position: "absolute", bottom: 110, width: "100%", textAlign: "center" }}>
        <div style={{ position: "relative", height: 110, opacity: ip(f, [t0 - 6, t0 + 4], [0, 1]) }}>
          {KITS.map(([k, name], i) => (
            <div key={k} style={{ ...H, fontSize: 120, position: "absolute", width: "100%", opacity: Math.max(0, 1 - Math.abs(i - pos) * 2.2), translate: `0 ${(i - pos) * 70}px`, filter: `blur(${Math.min(10, Math.abs(i - pos) * 14)}px)` }}>
              {name}
            </div>
          ))}
        </div>
        <div style={{ display: "flex", gap: 14, justifyContent: "center", marginTop: 16 }}>
          {KITS.map((_, i) => (
            <div key={i} style={{ width: 14 + Math.max(0, 1 - Math.abs(i - pos)) * 32, height: 8, borderRadius: 9, background: Math.abs(i - pos) < 0.5 ? RED : "rgba(255,255,255,.25)" }} />
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ============ 4. Tier staircase ============ */
const TIERS = ["LT5", "HT5", "LT4", "HT4", "LT3", "HT3", "LT2", "HT2", "LT1", "HT1"];
export const Tiers: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const S = 130; // block size
  const start = 30, per = 20;
  const prog = ip(f, [start, start + per * (TIERS.length - 1)], [0, TIERS.length - 1], (t) => t);
  const idx = Math.floor(prog);
  const frac = prog - idx;
  const hop = Math.sin(Math.min(1, frac * 1.6) * Math.PI) * 70;
  const px = (idx + Math.min(1, frac * 1.6)) * S;
  const py = -(idx + Math.min(1, frac * 1.6)) * S * 0.62 - hop;
  const reached = Math.min(TIERS.length - 1, Math.round(prog));
  const done = f > start + per * (TIERS.length - 1);
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow="rgba(227,23,43,.2)" x={70} y={30} />
      <Stage
        camera={`translate3d(260px, 190px, ${ip(f, [0, d], [-760, -560], inout)}px) rotateX(-12deg) rotateY(${ip(f, [0, d], [30, 16], inout)}deg) translate3d(${-4.5 * S}px, ${2.9 * S}px, 0)`}
      >
        {TIERS.map((t, i) => {
          const on = i <= reached && f >= start - 4;
          return (
            <React.Fragment key={t}>
              {/* step column */}
              {Array.from({ length: Math.max(1, Math.round(i * 0.62) + 1) }).map((_, j) => (
                <L key={j} t={`translate3d(${i * S}px, ${-i * S * 0.62 + S / 2 + j * S}px, 0)`}>
                  <Block s={S} side={mc(j === 0 ? "block/polished_blackstone_bricks" : "block/deepslate_tiles")} />
                </L>
              ))}
              {/* tier label floats above the step */}
              <L t={`translate3d(${i * S}px, ${-i * S * 0.62 + S * 0.55}px, ${S * 0.75}px)`}>
                <div
                  style={{
                    ...H,
                    fontSize: i === TIERS.length - 1 ? 96 : 64,
                    padding: "4px 22px 0",
                    borderRadius: 12,
                    color: on ? "#fff" : "rgba(255,255,255,.35)",
                    background: on ? (i === TIERS.length - 1 ? RED : "rgba(227,23,43,.55)") : "rgba(255,255,255,.06)",
                    boxShadow: on && i === reached ? `0 0 60px ${RED}` : "none",
                  }}
                >
                  {t}
                </div>
              </L>
            </React.Fragment>
          );
        })}
        {/* the player */}
        <L t={`translate3d(${px}px, ${py - S * 0.0}px, 0) rotateY(${done ? ip(f, [start + per * 9, start + per * 9 + 20], [90, 20]) : 90}deg)`}>
          <Player S={9} item={mc("item/netherite_sword")} walk={done ? 0 : Math.sin(f / 3) * 30} swing={done ? ip(f, [start + per * 9 + 10, start + per * 9 + 18, start + per * 9 + 30], [0, 120, 20], inout) : Math.sin(f / 3) * -25} />
        </L>
      </Stage>
      <div style={{ position: "absolute", left: 140, top: 130 }}>
        <Reveal at={4}>
          <Tag>Ranked · Elo matchmaking</Tag>
        </Reveal>
        <Reveal at={9}>
          <h1 style={{ ...H, fontSize: 150 }}>Prove your</h1>
        </Reveal>
        <Reveal at={14}>
          <h1 style={{ ...H, fontSize: 150, color: RED }}>tier</h1>
        </Reveal>
      </div>
      <div style={{ position: "absolute", right: 120, bottom: 110, textAlign: "right", opacity: ip(f, [start + per * 9, start + per * 9 + 14], [0, 1]) }}>
        <Tag style={{ color: "#fff" }}>Official tier tests</Tag>
        <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 40, color: "rgba(255,255,255,.75)", marginTop: 10 }}>LT5 to HT1, in every kit</div>
      </div>
    </AbsoluteFill>
  );
};

/* ============ 5. Modes: four 3D cards ============ */
const MODES = [
  { t: "FFA", s: "Jump in. No queue.", art: "item/diamond_sword" },
  { t: "Parties", s: "Play with your friends.", art: "player" },
  { t: "Bots", s: "Practice any time.", art: "bot" },
  { t: "Kit editor", s: "Your layout, every kit.", art: "block" },
];
export const Modes: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow="rgba(227,23,43,.2)" y={80} />
      <Embers n={24} seed="modes" speed={0.5} color="#fff" />
      <Stage camera={`translate3d(${ip(f, [0, d], [90, -90], inout)}px, 60px, ${ip(f, [0, 40], [-700, -90], snap)}px) rotateY(${ip(f, [0, d], [-8, 8], inout)}deg) rotateX(-6deg)`}>
        {MODES.map((m, i) => {
          const a = 14 + i * 22;
          const x = (i - 1.5) * 440;
          return (
            <L key={m.t} t={`translate3d(${x}px, ${Math.abs(i - 1.5) * 40}px, ${-Math.abs(i - 1.5) * 120}px) rotateY(${ip(f, [a, a + 22], [-100, 0])}deg)`}>
              <div
                style={{
                  width: 390,
                  height: 560,
                  borderRadius: 34,
                  background: "linear-gradient(160deg, #1a1a1e, #0b0b0d 60%)",
                  border: "2px solid rgba(255,255,255,.12)",
                  boxShadow: "0 50px 90px rgba(0,0,0,.6), inset 0 1px 0 rgba(255,255,255,.1)",
                  opacity: ip(f, [a, a + 6], [0, 1]),
                  transformStyle: "preserve-3d",
                  position: "relative",
                  overflow: "visible",
                }}
              >
                <div style={{ position: "absolute", inset: 0, borderRadius: 34, background: `radial-gradient(circle at 50% 35%, rgba(227,23,43,.35), transparent 60%)` }} />
                <div style={{ position: "absolute", left: "50%", top: 210, transformStyle: "preserve-3d", transform: `translateY(-50px) translateZ(90px) rotateY(${Math.sin((f + i * 20) / 22) * 25}deg)` }}>
                  {m.art === "player" ? (
                    <div style={{ transformStyle: "preserve-3d", transform: "translateY(150px)" }}>
                      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: "translateX(-70px) rotateY(25deg)" }}>
                        <Player S={7} look={Math.sin(f / 15) * 20} />
                      </div>
                      <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: "translateX(70px) rotateY(-25deg)" }}>
                        <Player S={7} skin={mc("entity/alex")} look={Math.sin(f / 13) * -20} />
                      </div>
                    </div>
                  ) : m.art === "bot" ? (
                    <div style={{ transformStyle: "preserve-3d", transform: "translateY(150px) rotateY(-28deg)" }}>
                      <Player S={7.5} skin={staticFile("brand/bot-skin.png")} item={mc("item/netherite_sword")} look={Math.sin(f / 18) * 15} swing={ip((f + 6) % 40, [0, 8, 22], [0, 110, 0], inout)} walk={Math.sin(f / 7) * 12} />
                    </div>
                  ) : m.art === "block" ? (
                    <div style={{ transformStyle: "preserve-3d", transform: "rotateX(-20deg) rotateY(35deg)" }}>
                      <Block s={170} side={mc("block/crafting_table_front")} top={mc("block/crafting_table_top")} />
                    </div>
                  ) : (
                    <div style={{ transform: "translate(-150px,-150px)", transformStyle: "preserve-3d" }}>
                      <Item3D src={mc(m.art)} size={300} depth={36} />
                    </div>
                  )}
                </div>
                <div style={{ position: "absolute", left: 40, right: 40, bottom: 44, transform: "translateZ(40px)" }}>
                  <div style={{ ...H, fontSize: 72, whiteSpace: "nowrap" }}>{m.t}</div>
                  <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 30, color: "rgba(255,255,255,.72)", marginTop: 10 }}>{m.s}</div>
                </div>
              </div>
            </L>
          );
        })}
      </Stage>
      <div style={{ position: "absolute", left: 140, top: 130 }}>
        <Reveal at={2}>
          <Tag>Play your way</Tag>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

/* ============ 6. Website + client on a 3D screen ============ */
export const Web: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const swap = 118;
  const shot = (src: string, o: number) => (
    <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", objectPosition: "top", opacity: o }} />
  );
  return (
    <AbsoluteFill style={{ background: "#000", ...useExit(d) }}>
      <Bg glow="rgba(227,23,43,.28)" x={55} y={55} />
      <Stage camera={`translateZ(${ip(f, [0, d], [-520, -40], inout)}px) rotateY(${ip(f, [0, d], [-24, -4], inout)}deg) rotateX(${ip(f, [0, d], [14, 4], inout)}deg) translateX(${ip(f, [swap - 10, swap + 20], [20, -20], inout)}px)`}>
        <L t="translateX(300px)">
          <div
            style={{
              width: 1240,
              height: 776,
              borderRadius: 28,
              overflow: "hidden",
              position: "relative",
              border: "2px solid rgba(255,255,255,.16)",
              boxShadow: `0 60px 140px rgba(0,0,0,.8), 0 0 120px rgba(227,23,43,.25)`,
              filter: `blur(${ip(f, [0, 22], [14, 0])}px)`,
            }}
          >
            {shot("shots/home.png", 1)}
            {shot("shots/client.png", ip(f, [swap, swap + 12], [0, 1]))}
            {/* screen glare */}
            <div style={{ position: "absolute", inset: 0, background: `linear-gradient(115deg, transparent ${ip(f, [0, d], [10, 70])}%, rgba(255,255,255,.13) ${ip(f, [0, d], [18, 78])}%, transparent ${ip(f, [0, d], [28, 88])}%)` }} />
          </div>
        </L>
        {/* Discord pill floats in late */}
        <L t={`translate3d(520px, 300px, ${ip(f, [170, 190], [-200, 80], snap)}px)`}>
          <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 40, color: "#fff", padding: "18px 34px", whiteSpace: "nowrap", background: "#5865F2", borderRadius: 999, opacity: ip(f, [170, 180], [0, 1]), boxShadow: "0 20px 50px rgba(0,0,0,.6)" }}>
            Join the Discord
          </div>
        </L>
      </Stage>
      <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 820, background: "linear-gradient(90deg, rgba(0,0,0,.9), transparent)" }} />
      {[
        { tag: "Live tiers · Server status", title: "Track it live", a: 8, b: swap - 4, logo: false },
        { tag: "Free · Windows", title: "Matrex Client", a: swap + 4, b: 9999, logo: true },
      ].map((h) => (
        <div key={h.title} style={{ position: "absolute", left: 140, top: 540, transform: "translateY(-50%)", opacity: ip(f, [h.b, h.b + 10], [1, 0], inout), translate: `0 ${ip(f, [h.b, h.b + 12], [0, -60], inout)}px`, filter: `blur(${ip(f, [h.b, h.b + 12], [0, 10])}px)` }}>
          <Reveal at={h.a}>
            <Tag>{h.tag}</Tag>
          </Reveal>
          <Reveal at={h.a + 4}>
            <h1 style={{ ...H, fontSize: 104, whiteSpace: "nowrap", textShadow: "0 10px 40px #000" }}>{h.title}</h1>
          </Reveal>
          {h.logo ? (
            <Img src={staticFile("brand/matrex.png")} style={{ width: 300, marginTop: 28, opacity: ip(f, [h.a + 8, h.a + 18], [0, 1]), translate: `0 ${ip(f, [h.a + 8, h.a + 22], [40, 0])}px`, filter: "drop-shadow(0 20px 30px rgba(0,0,0,.7))" }} />
          ) : null}
        </div>
      ))}
    </AbsoluteFill>
  );
};

/* ============ 7. End card ============ */
export const End: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = useVideoConfig();
  const orbit = ["item/diamond_sword", "item/mace", "item/end_crystal", "item/golden_apple", "item/ender_pearl", "item/totem_of_undying", "item/splash_potion", "item/netherite_axe"];
  return (
    <AbsoluteFill style={{ background: "#000", opacity: ip(f, [d - 18, d], [1, 0], inout) }}>
      <Bg glow="rgba(227,23,43,.3)" y={50} />
      <Embers n={60} seed="end" speed={0.8} />
      <Stage camera={`translateZ(${ip(f, [0, d], [-300, 60], (t) => t)}px) rotateX(-10deg)`}>
        <div style={{ position: "absolute", transformStyle: "preserve-3d", transform: `translateZ(-1250px) rotateY(${f * 0.9}deg)` }}>
          {orbit.map((o, i) => (
            <L key={o} t={`rotateY(${i * 45}deg) translateZ(980px) translateY(${Math.sin((f + i * 30) / 20) * 50 - 160}px) rotateY(${-f * 0.9 - i * 45}deg)`}>
              <div style={{ filter: "blur(3px) brightness(.8)", opacity: ip(f, [i * 2, i * 2 + 12], [0, 0.9]) }}>
                <Item3D src={mc(o)} size={170} depth={20} />
              </div>
            </L>
          ))}
        </div>
        <L t={`translateY(-150px) translateZ(${ip(f, [0, 14], [400, 0])}px)`}>
          <div style={{ textAlign: "center", opacity: ip(f, [0, 8], [0, 1]) }}>
            <Img src={staticFile("brand/logo.png")} style={{ width: 520, filter: "drop-shadow(0 0 60px rgba(227,23,43,.55))" }} />
          </div>
        </L>
      </Stage>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 120 }}>
        <Reveal at={14}>
          <h1 style={{ ...H, fontSize: 150, letterSpacing: "0.02em" }}>
            Get in the <span style={{ color: RED }}>queue</span>
          </h1>
        </Reveal>
        <div style={{ display: "flex", gap: 26, marginTop: 30 }}>
          {[
            ["cmcpvp.netlify.app", RED],
            ["discord.gg/6UTcmJWDhM", "#5865F2"],
          ].map(([t, c], i) => (
            <div
              key={t}
              style={{
                fontFamily: INTER,
                fontWeight: 800,
                fontSize: 40,
                color: "#fff",
                padding: "16px 34px",
                borderRadius: 999,
                background: c,
                opacity: ip(f, [26 + i * 6, 36 + i * 6], [0, 1]),
                translate: `0 ${ip(f, [26 + i * 6, 38 + i * 6], [40, 0])}px`,
              }}
            >
              {t}
            </div>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export { interpolate, pixel };
