import React from "react";
import { AbsoluteFill, Composition, Easing, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { End, Kits, Modes, Open, Tiers, Versions, Web } from "./scenes";
import { Finish } from "./kit";
import timing from "../public/audio/timing.json";

/** Scene lengths in frames (30 fps). Voice lines start a few frames into each scene. */
export const SCENES = [
  { id: "open", C: Open, len: 135 },
  { id: "versions", C: Versions, len: 195 },
  { id: "kits", C: Kits, len: 270 },
  { id: "tiers", C: Tiers, len: 300 },
  { id: "modes", C: Modes, len: 240 },
  { id: "web", C: Web, len: 240 },
  { id: "end", C: End, len: 240 },
] as const;
const TOTAL = SCENES.reduce((a, s) => a + s.len, 0);
const OV = 18; // frames each scene overlaps the next

/**
 * Scene hand-over. The outgoing scene lifts away and recedes (up, smaller, out of focus),
 * the incoming one rises from below and settles into focus, so the eye follows motion
 * from one scene into the next instead of a cut.
 */
const SceneT: React.FC<{ enter: boolean; exit: boolean; dur: number; children: React.ReactNode }> = ({ enter, exit, dur, children }) => {
  const f = useCurrentFrame();
  const inP = enter ? interpolate(f, [0, OV], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }) : 1;
  const outP = exit ? interpolate(f, [dur - OV, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.65, 0, 0.35, 1) }) : 0;
  return (
    <AbsoluteFill
      style={{
        opacity: Math.min(inP, 1 - outP),
        translate: `0 ${(1 - inP) * 140 - outP * 110}px`,
        scale: String((0.92 + 0.08 * inP) * (1 - 0.1 * outP)),
        filter: inP < 1 || outP > 0 ? `blur(${(1 - inP) * 12 + outP * 10}px)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

export const Ad: React.FC = () => {
  const { fps } = useVideoConfig();
  let at = 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SCENES.map(({ id, C, len }) => {
        const from = at;
        at += len;
        const last = id === "end";
        return (
          <Sequence key={id} name={id} from={from} durationInFrames={len + (last ? 0 : OV)}>
            <SceneT enter={from > 0} exit={!last} dur={len + (last ? 0 : OV)}>
              <C />
            </SceneT>
          </Sequence>
        );
      })}
      <Finish />
      <Audio src={staticFile("audio/music.wav")} volume={0.55} />
      <Audio src={staticFile("audio/sfx.wav")} volume={0.9} />
      {timing.vo.map((v: { file: string; start: number }) => (
        <Sequence key={v.file} name={`vo ${v.file}`} from={Math.round(v.start * fps)}>
          <Audio src={staticFile(`audio/${v.file}`)} volume={1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export const MyComposition = () => (
  <Composition id="CMCPVPAd" component={Ad} durationInFrames={TOTAL} fps={30} width={1920} height={1080} />
);
