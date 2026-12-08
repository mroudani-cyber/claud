import React from "react";
import { AbsoluteFill, Composition, Sequence, staticFile, useVideoConfig } from "remotion";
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

export const Ad: React.FC = () => {
  const { fps } = useVideoConfig();
  let at = 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SCENES.map(({ id, C, len }) => {
        const from = at;
        at += len;
        return (
          <Sequence key={id} name={id} from={from} durationInFrames={len}>
            <C />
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
