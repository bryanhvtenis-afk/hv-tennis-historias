// Reposteo de un reel propio como historia, estilo "tarjeta":
// fondo con el mismo video difuminado, el reel en una tarjeta al centro,
// gancho arriba (visible desde el cuadro 0) y cierre que manda al perfil.
import React from "react";
import {
  AbsoluteFill, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { BLANCO, VERDE, useFuentes } from "./Historia.jsx";

const ESCALA = 0.58;
const TW = Math.round(1080 * ESCALA); // 648
const TH = Math.round(1920 * ESCALA); // 1152
const TX = (1080 - TW) / 2;
const TY = 470;

const Gancho = ({ texto, tam }) => (
  <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: `0 ${tam * 0.22}px`, lineHeight: 1.04 }}>
    {(texto || "").split(" ").map((p, i) => {
      const marcado = p.includes("*");
      return (
        <span key={i} style={{ fontFamily: "Anton", fontSize: tam, textTransform: "uppercase",
          color: marcado ? "#0a0c09" : BLANCO, background: marcado ? VERDE : "transparent",
          padding: marcado ? `0 ${tam * 0.1}px` : 0, textShadow: marcado ? "none" : "0 6px 24px rgba(0,0,0,.6)" }}>
          {p.replace(/\*/g, "")}
        </span>
      );
    })}
  </div>
);

export const Repost = (d) => {
  useFuentes();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const cierre = durationInFrames - 75; // últimos 2,5 s
  const sCierre = spring({ frame: frame - cierre, fps, config: { damping: 12 } });
  const pulso = 1 + 0.04 * Math.sin(frame / 4);
  const golpe = interpolate(frame, [0, 6, 12], [1.05, 0.99, 1], { extrapolateRight: "clamp" });
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.03]);
  const vol = interpolate(frame, [0, 6, durationInFrames - 20, durationInFrames], [0.6, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tam = (d.gancho || "").length > 34 ? 76 : 92;
  return (
    <AbsoluteFill style={{ backgroundColor: "#050805", overflow: "hidden" }}>
      {/* fondo: el mismo reel, grande y difuminado */}
      <OffthreadVideo src={staticFile("reel.mp4")} muted
        style={{ width: 1080, height: 1920, objectFit: "cover", filter: "blur(38px) brightness(0.45) saturate(1.3)", transform: "scale(1.25)" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 12, height: 1920, background: VERDE }} />
      {/* gancho */}
      <div style={{ position: "absolute", left: 60, right: 60, top: 215, textAlign: "center", transform: `scale(${golpe})` }}>
        <div style={{ display: "inline-block", background: VERDE, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800,
          fontSize: 28, textTransform: "uppercase", padding: "7px 20px", borderRadius: 30, marginBottom: 12 }}>Nuevo reel</div>
        <Gancho texto={d.gancho} tam={tam} />
      </div>
      {/* el reel en una tarjeta */}
      <div style={{ position: "absolute", left: TX, top: TY, width: TW, height: TH, borderRadius: 36, overflow: "hidden",
        border: `5px solid ${VERDE}`, boxShadow: "0 30px 80px rgba(0,0,0,.6)", transform: `scale(${zoom})` }}>
        <OffthreadVideo src={staticFile("reel.mp4")} volume={vol} style={{ width: TW, height: TH, objectFit: "cover" }} />
      </div>
      {/* cierre */}
      {frame >= cierre && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 26 }}>
          <AbsoluteFill style={{ background: "rgba(5,8,5,.78)", opacity: sCierre }} />
          <Img src={staticFile("logo.jpg")} style={{ width: 170, height: 170, borderRadius: 24, transform: `scale(${sCierre})` }} />
          <div style={{ fontFamily: "Anton", fontSize: 86, color: BLANCO, textTransform: "uppercase", textAlign: "center",
            padding: "0 70px", opacity: sCierre, lineHeight: 1.05 }}>{d.cta || "Míralo completo en el perfil"}</div>
          <div style={{ background: VERDE, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800, fontSize: 42,
            padding: "20px 40px", borderRadius: 60, transform: `scale(${sCierre * pulso})` }}>{d.cta_accion || "@hvte.nnis"}</div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
