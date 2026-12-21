import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface WordTiming {
  word: string;
  start: number;
  end: number;
}

export interface CaptionChunk {
  id: string;
  text: string;
  start: number;
  end: number;
  words: WordTiming[];
  bbox: { x: number; y: number; width: number; height: number };
}

export interface OverlayItem {
  id: string;
  type: string;
  start: number;
  end: number;
  bbox?: { x: number; y: number; width: number; height: number } | null;
  params: Record<string, string | number>;
}

export interface MotionSpecProps {
  showSafeZones?: boolean;
  spec: {
    title: string;
    canvas: { aspect: string; width: number; height: number; fps: number; duration_s: number };
    captions: CaptionChunk[];
    overlays: OverlayItem[];
  };
}

export const FrameCraftComp: React.FC<MotionSpecProps> = ({ spec, showSafeZones = false }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const progressPct = Math.min(100, Math.max(0, (frame / Math.max(1, durationInFrames)) * 100));

  const activeCaption = spec.captions.find((c) => t >= c.start && t <= c.end);
  const lowerThird = spec.overlays.find(
    (o) => o.type === "lower_third" && t >= o.start && t <= o.end && o.bbox
  );
  const statCallout = spec.overlays.find(
    (o) => o.type === "glass_stat_callout" && t >= o.start && t <= o.end && o.bbox
  );

  const isReels = spec.canvas.aspect === "9:16";

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#050505",
        fontFamily: "Inter, -apple-system, BlinkMacSystemFont, sans-serif",
        color: "#F4F4F6",
      }}
    >
      {/* Top Safe Progress Bar */}
      <div
        style={{
          position: "absolute",
          left: isReels ? 60 : 96,
          top: isReels ? 250 : 54,
          width: isReels ? 880 : 1728,
          height: 8,
          backgroundColor: "#1E1E26",
          borderRadius: 4,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            backgroundColor: "#A78BFA",
          }}
        />
      </div>

      {/* Lower Third Motion Graphic */}
      {lowerThird && lowerThird.bbox && (
        <div
          style={{
            position: "absolute",
            left: lowerThird.bbox.x,
            top: lowerThird.bbox.y,
            width: lowerThird.bbox.width,
            height: lowerThird.bbox.height,
            backgroundColor: "rgba(11, 11, 14, 0.9)",
            border: "1px solid #1E1E26",
            borderLeft: `6px solid ${String(lowerThird.params.accent_hex || "#A78BFA")}`,
            borderRadius: 10,
            padding: "16px 24px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            opacity: interpolate(t - lowerThird.start, [0, 0.2], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <div style={{ fontSize: 32, fontWeight: 700, color: "#FFFFFF" }}>
            {String(lowerThird.params.title || spec.title)}
          </div>
          <div style={{ fontSize: 20, color: "#C4B5FD", marginTop: 4 }}>
            {String(lowerThird.params.subtitle || "")}
          </div>
        </div>
      )}

      {/* Glass Stat Callout */}
      {statCallout && statCallout.bbox && (
        <div
          style={{
            position: "absolute",
            left: statCallout.bbox.x,
            top: statCallout.bbox.y,
            width: statCallout.bbox.width,
            height: statCallout.bbox.height,
            backgroundColor: "rgba(11, 11, 14, 0.88)",
            border: "1px solid #1E1E26",
            borderTop: `4px solid ${String(statCallout.params.accent_hex || "#76B900")}`,
            borderRadius: 10,
            padding: "12px 20px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
          }}
        >
          <div style={{ fontSize: 16, letterSpacing: "0.08em", color: "#A1A1AA" }}>
            {String(statCallout.params.label || "METRIC")}
          </div>
          <div style={{ fontSize: 34, fontWeight: 700, color: "#76B900" }}>
            {String(statCallout.params.value || "")}
          </div>
        </div>
      )}

      {/* Kinetic Word-Synced Captions */}
      {activeCaption && (
        <div
          style={{
            position: "absolute",
            left: activeCaption.bbox.x,
            top: activeCaption.bbox.y,
            width: activeCaption.bbox.width,
            height: activeCaption.bbox.height,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 16,
            flexWrap: "wrap",
          }}
        >
          {activeCaption.words.map((w, idx) => {
            const isActive = t >= w.start && t <= w.end;
            const pop = isActive
              ? spring({ frame: Math.max(0, frame - Math.round(w.start * fps)), fps, config: { damping: 14 } })
              : 0;
            const scale = 1 + pop * 0.1;
            return (
              <span
                key={`${activeCaption.id}-${idx}`}
                style={{
                  fontSize: isReels ? 64 : 58,
                  fontWeight: 800,
                  color: isActive ? "#A78BFA" : "#FFFFFF",
                  transform: `scale(${scale})`,
                  textShadow: "0 4px 16px rgba(0,0,0,0.9)",
                }}
              >
                {w.word}
              </span>
            );
          })}
        </div>
      )}

      {/* Optional 9:16 Instagram Reels Safe-Zone Overlay Guide */}
      {showSafeZones && isReels && (
        <>
          <div style={{ position: "absolute", inset: "0 0 auto 0", height: 250, background: "rgba(239,68,68,0.16)" }} />
          <div style={{ position: "absolute", inset: "auto 0 0 0", height: 380, background: "rgba(239,68,68,0.22)" }} />
          <div style={{ position: "absolute", inset: "250px 0 380px auto", width: 140, background: "rgba(245,158,11,0.20)" }} />
        </>
      )}
    </AbsoluteFill>
  );
};
