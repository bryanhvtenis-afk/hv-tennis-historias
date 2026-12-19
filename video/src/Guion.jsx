// Historia por escenas con ritmo de lectura y sonido de edición.
// Reglas de edición tomadas de remotion-shorts-skill (MIT): gancho completo desde el cuadro 0,
// duración por velocidad de lectura, un solo llamado a la acción al final, efectos en cada corte.
import React from "react";
import {
  AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import {
  BLANCO, Banderas, Barrido, Contador, FichasJugadores, Fondo, Grano, Pelota, TEMAS, VERDE, useFuentes,
} from "./Historia.jsx";

import { aEscenas, elegirPista, planear } from "./plan.js";

// Texto con palabra resaltada (entre *asteriscos*), visible desde el cuadro 0.
// El resaltado se "barre" de izquierda a derecha y el bloque hace un pequeño golpe de escala.
const TextoGolpe = ({ texto, acento, tam, alinear = "left", barridoEn = 4 }) => {
  const frame = useCurrentFrame();
  const barrido = interpolate(frame, [barridoEn, barridoEn + 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const golpe = interpolate(frame, [0, 6, 12], [1.04, 0.99, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: `0 ${tam * 0.22}px`, lineHeight: 1.02,
      justifyContent: alinear === "center" ? "center" : "flex-start", transform: `scale(${golpe})`,
      transformOrigin: alinear === "center" ? "center" : "left center" }}>
      {texto.split(" ").map((p, i) => {
        const marcado = p.includes("*");
        const limpio = p.replace(/\*/g, "");
        return (
          <span key={i} style={{ fontFamily: "Anton", fontSize: tam, textTransform: "uppercase", display: "inline-block",
            position: "relative", color: BLANCO, textShadow: "0 6px 24px rgba(0,0,0,.45)", padding: marcado ? `0 ${tam * 0.1}px` : 0 }}>
            {marcado && (
              <span style={{ position: "absolute", inset: 0, background: acento, clipPath: `inset(0 ${100 - barrido}% 0 0)`, zIndex: 0 }} />
            )}
            <span style={{ position: "relative", zIndex: 1, color: marcado && barrido > 50 ? "#0a0c09" : BLANCO }}>{limpio}</span>
          </span>
        );
      })}
    </div>
  );
};

const tamTexto = (t, base, min) => {
  const n = (t || "").length;
  return n <= 22 ? base : n <= 34 ? Math.round(base * 0.86) : n <= 48 ? Math.round(base * 0.74) : min;
};

// ---------- escenas ----------
const EGancho = ({ e, d, t }) => (
  <AbsoluteFill>
    <div style={{ position: "absolute", left: 84, right: 84, top: 1030 }}>
      <div style={{ display: "inline-block", background: VERDE, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800,
        fontSize: 34, textTransform: "uppercase", padding: "10px 24px", borderRadius: 34 }}>{d.etiqueta}</div>
      <div style={{ height: 30 }} />
      <TextoGolpe texto={e.texto} acento={t.acento} tam={tamTexto(e.texto, 136, 96)} />
    </div>
  </AbsoluteFill>
);

const EDato = ({ e, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 10 } });
  const s2 = spring({ frame: frame - 14, fps, config: { damping: 14 } });
  const largo = (e.valor || "").length;
  const tam = largo <= 4 ? 360 : largo <= 7 ? 270 : 200;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 55%, ${t.acento}30 0%, ${t.b}f2 60%)` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", padding: "0 70px", top: 120 }}>
        {e.etiqueta && <div style={{ fontFamily: "Anton", fontSize: 74, color: BLANCO, textTransform: "uppercase", textAlign: "center" }}>{e.etiqueta}</div>}
        <div style={{ fontFamily: "Anton", fontSize: tam, lineHeight: 1, color: t.acento, transform: `scale(${0.5 + 0.5 * s})`,
          textShadow: `0 0 90px ${t.acento}88` }}>
          <Contador valor={(e.valor || "").toUpperCase()} inicio={2} dur={20} />
        </div>
        {e.texto && <div style={{ fontFamily: "Archivo", fontWeight: 700, fontSize: 46, color: BLANCO, textAlign: "center",
          marginTop: 14, opacity: s2, transform: `translateY(${(1 - s2) * 20}px)` }}>{e.texto}</div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const EItem = ({ e, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 12 } });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `${t.b}e0` }} />
      <div style={{ position: "absolute", left: 84, right: 84, top: 700, transform: `translateX(${(1 - s) * -80}px)`, opacity: s }}>
        <div style={{ fontFamily: "Anton", fontSize: 300, lineHeight: 0.9, color: t.acento }}>#{e.rank}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 22, marginTop: 20 }}>
          {e.pais && <Img src={staticFile(`banderas/${e.pais}.png`)} style={{ height: 64, borderRadius: 6, border: "4px solid white" }} />}
          <div style={{ fontFamily: "Anton", fontSize: tamTexto(e.titulo, 110, 78), color: BLANCO, textTransform: "uppercase", lineHeight: 1.02 }}>{e.titulo}</div>
        </div>
        {(e.valor || e.texto) && (
          <div style={{ fontFamily: "Archivo", fontWeight: 700, fontSize: 48, color: "#d8dfd5", marginTop: 18 }}>
            {[e.valor, e.texto].filter(Boolean).join(" · ")}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

const ETexto = ({ e, t }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `${t.b}cc` }} />
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: "0 84px", top: 200 }}>
      <TextoGolpe texto={e.texto} acento={t.acento} tam={tamTexto(e.texto, 120, 84)} alinear="center" barridoEn={6} />
    </AbsoluteFill>
  </AbsoluteFill>
);

const EFin = ({ e, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const velo = interpolate(frame, [0, 8], [0.5, 0.88], { extrapolateRight: "clamp" });
  const sLogo = spring({ frame, fps, config: { damping: 10 } });
  const sBtn = spring({ frame: frame - 10, fps, config: { damping: 9 } });
  const pulso = 1 + 0.04 * Math.sin(frame / 4);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: t.b, opacity: velo }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", padding: "0 84px", gap: 44 }}>
        <Img src={staticFile("logo.jpg")} style={{ width: 210, height: 210, borderRadius: 28, transform: `scale(${sLogo})`, boxShadow: `0 0 80px ${VERDE}44` }} />
        <TextoGolpe texto={e.texto} acento={t.acento} tam={tamTexto(e.texto, 104, 84)} alinear="center" />
        <div style={{ background: VERDE, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800, fontSize: 44,
          padding: "22px 44px", borderRadius: 60, transform: `scale(${sBtn * pulso})`, textAlign: "center" }}>{e.accion}</div>
        <div style={{ fontFamily: "Archivo", fontWeight: 800, fontSize: 40, color: VERDE }}>@hvte.nnis</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ESCENAS = { gancho: EGancho, dato: EDato, item: EItem, texto: ETexto, fin: EFin };

// ---------- sonido de edición ----------
// Mezcla: música alta (0,62) que baja un poco cuando entra un efecto; los cortes caen en el beat (plan.js).
const Sonido = ({ plan, total, pista }) => {
  const cues = [];
  plan.forEach((e, i) => {
    if (i === 0) cues.push({ en: 0, f: "hit", v: 0.85, len: 21 });
    else cues.push({ en: Math.max(0, e.desde - 4), f: "whoosh", v: 0.6, len: 10 });
    if ((e.tipo === "dato" || e.tipo === "item") && i > 0) {
      cues.push({ en: Math.max(0, e.desde - 26), f: "riser", v: 0.45, len: 26 });
      cues.push({ en: e.desde, f: "impacto", v: 0.8, len: 27 });
    }
    if ((e.tipo === "gancho" || e.tipo === "texto" || e.tipo === "fin") && /\*/.test(e.texto || "")) cues.push({ en: e.desde + 6, f: "pop", v: 0.6, len: 5 });
    if (e.tipo === "dato" && /\d/.test(e.valor || "")) cues.push({ en: e.desde + 2, f: "tick", v: 0.35, len: 21 });
  });
  const golpes = cues.filter((c) => c.f === "hit" || c.f === "impacto").map((c) => c.en);
  const musica = (f) => {
    const base = interpolate(f, [0, 6, total - 24, total], [0.25, 0.62, 0.62, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    // bajada breve de la música (ducking) bajo los golpes, para que el impacto se sienta
    const duck = golpes.reduce((m, g) => (f < g ? m : Math.min(m, interpolate(f - g, [0, 3, 14], [0.55, 0.55, 1], { extrapolateRight: "clamp" }))), 1);
    return base * duck;
  };
  return (
    <>
      <Audio src={staticFile(pista.src)} trimBefore={pista.desde * 30} volume={musica} />
      {cues.map((c, i) => (
        <Sequence key={i} from={c.en} durationInFrames={c.len}>
          <Audio src={staticFile(`sfx/${c.f}.wav`)} volume={c.v} />
        </Sequence>
      ))}
    </>
  );
};

// ---------- composición ----------
export const Guion = (d) => {
  useFuentes();
  const frame = useCurrentFrame();
  const t = TEMAS[d.tema] || TEMAS.hv;
  const pista = elegirPista(d);
  const plan = planear(aEscenas(d), pista);
  const total = plan[plan.length - 1].desde + plan[plan.length - 1].dur;
  const jug = d.jugadores || [];
  const conPelota = jug.length === 0 && !(d.banderas || []).length;
  const g = plan[0].dur;
  const px = interpolate(frame, [0, g - 10], [120, 820], { extrapolateRight: "clamp" });
  const py = 560 - 260 * Math.sin(Math.min(1, frame / (g - 10)) * Math.PI);
  return (
    <AbsoluteFill style={{ backgroundColor: t.b }}>
      <Sonido plan={plan} total={total} pista={pista} />
      <Fondo d={d} t={t} inmediato />
      <Banderas codigos={jug.length ? [] : d.banderas} inicio={-20} />
      <FichasJugadores jug={jug} t={t} />
      {conPelota && frame < g && <Pelota x={px} y={py} r={110} giro={frame * 9} />}
      <Img src={staticFile("logo.jpg")} style={{ position: "absolute", left: 76, top: 214, width: 120, height: 120, borderRadius: 14 }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 12, height: 1920, background: VERDE }} />
      {plan.map((e, i) => {
        const C = ESCENAS[e.tipo] || ETexto;
        return <Sequence key={i} from={e.desde} durationInFrames={e.dur}><C e={e} d={d} t={t} /></Sequence>;
      })}
      {plan.slice(1).map((e, i) => <Barrido key={i} en={e.desde} color={e.tipo === "fin" ? VERDE : t.acento} />)}
      {d.fuente && frame >= g && frame < total - plan[plan.length - 1].dur && (
        <div style={{ position: "absolute", right: 84, bottom: 300, fontFamily: "Archivo", fontSize: 24, color: "#aab3a8" }}>Fuente: {d.fuente}</div>
      )}
      <Grano />
    </AbsoluteFill>
  );
};
