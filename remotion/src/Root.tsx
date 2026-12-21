import React from "react";
import { Composition } from "remotion";
import { FrameCraftComp, MotionSpecProps } from "./FrameCraftComp";

const defaultSpec16x9: MotionSpecProps = {
  showSafeZones: false,
  spec: {
    title: "FrameCraft Local Studio",
    canvas: { aspect: "16:9", width: 1920, height: 1080, fps: 30, duration_s: 6.2 },
    captions: [
      {
        id: "cap_01",
        text: "MEET FRAMECRAFT LOCALLY",
        start: 0.1,
        end: 1.5,
        words: [
          { word: "MEET", start: 0.1, end: 0.45 },
          { word: "FRAMECRAFT", start: 0.48, end: 1.0 },
          { word: "LOCALLY", start: 1.02, end: 1.5 },
        ],
        bbox: { x: 400, y: 820, width: 1120, height: 110 },
      },
    ],
    overlays: [
      {
        id: "ov_lower_third",
        type: "lower_third",
        start: 0.25,
        end: 3.0,
        bbox: { x: 108, y: 685, width: 680, height: 112 },
        params: {
          title: "FrameCraft Local Studio",
          subtitle: "RTX PRO 5000 · PPLX 27B · 0 Cloud Credits",
          accent_hex: "#A78BFA",
        },
      },
      {
        id: "ov_glass_stat",
        type: "glass_stat_callout",
        start: 1.8,
        end: 4.5,
        bbox: { x: 1432, y: 78, width: 380, height: 96 },
        params: { label: "LOCAL VRAM", value: "24 GB", accent_hex: "#76B900" },
      },
    ],
  },
};

const defaultSpec9x16: MotionSpecProps = {
  showSafeZones: true,
  spec: {
    ...defaultSpec16x9.spec,
    canvas: { aspect: "9:16", width: 1080, height: 1920, fps: 30, duration_s: 6.2 },
    captions: [
      {
        ...defaultSpec16x9.spec.captions[0],
        bbox: { x: 110, y: 1260, width: 780, height: 140 },
      },
    ],
    overlays: [
      {
        ...defaultSpec16x9.spec.overlays[0],
        bbox: { x: 72, y: 278, width: 760, height: 112 },
      },
      {
        ...defaultSpec16x9.spec.overlays[1],
        bbox: { x: 72, y: 410, width: 420, height: 96 },
      },
    ],
  },
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="FrameCraftYouTube"
        component={FrameCraftComp}
        durationInFrames={186}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={defaultSpec16x9}
      />
      <Composition
        id="FrameCraftReels"
        component={FrameCraftComp}
        durationInFrames={186}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={defaultSpec9x16}
      />
    </>
  );
};
