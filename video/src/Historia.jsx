import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// ---------- datos de ejemplo (para previsualizar) ----------
export const ejemplo = {
  tema: "nacional",
  etiqueta: "Copa Davis 2027",
  gancho: "¿Puede *Ecuador* ganarle a Australia?",
  titulo: "Ecuador visita a Australia",
  dato: "5-7 FEB",
  detalle: "Qualifiers · 1ª ronda · en Australia",
  cta: "¿Te imaginas jugando por Ecuador?",
  cta_accion: "Escríbenos CLASE por DM",
  fuente: "El Comercio",
  banderas: ["ec", "au"],
  jugadores: [],
};

// ---------- paletas por tema ----------
const TEMAS = {
  ao: { a: "#08204a", b: "#030b1c", sup: "#1868c4", borde: "#0e468c", acento: "#60c8ff" },
  rg: { a: "#5c2410", b: "#1a0803", sup: "#c46030", borde: "#96421e", acento: "#ffaa5c" },
  wim: { a: "#220e3a", b: "#06140c", sup: "#3a803e", borde: "#28602c", acento: "#c8a0ff" },
  uso: { a: "#0a1a46", b: "#030a1e", sup: "#2e60b0", borde: "#34784c", acento: "#ffd640" },
  ecuador: { a: "#0a1846", b: "#030a1e", sup: "#1e46a0", borde: "#143078", acento: "#ffd200" },
  nacional: { a: "#101632", b: "#05070f", sup: "#28408c", borde: "#1c2c64", acento: "#ffd200" },
  wta: { a: "#3c0a3c", b: "#100414", sup: "#962882", borde: "#6e1c60", acento: "#ff78dc" },
  atp: { a: "#081e3c", b: "#030a18", sup: "#145a96", borde: "#0e406e", acento: "#00c8ff" },
  juvenil: { a: "#043232", b: "#020e10", sup: "#148c78", borde: "#0e6458", acento: "#78ffc8" },
  hv: { a: "#0e2812", b: "#050805", sup: "#28783c", borde: "#1c5a2c", acento: "#37de2b" },
};
const VERDE = "#37de2b";
const BLANCO = "#f4f7f2";

// ---------- utilidades ----------
const useFuentes = () => {
  const [handle] = useState(() => delayRender("fuentes"));
  useEffect(() => {
    const anton = new FontFace("Anton", `url(${staticFile("fonts/Anton-Regular.ttf")})`);
    const archivo = new FontFace("Archivo", `url(${staticFile("fonts/Archivo.ttf")})`, {
      weight: "100 900",
    });
    Promise.all([anton.load(), archivo.load()])
      .then((fs) => {
        fs.forEach((f) => document.fonts.add(f));
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
};

// Texto con palabras entre *asteriscos* resaltadas; cada palabra entra con rebote.
const TextoAnimado = ({ texto, inicio = 0, color = BLANCO, acento, tam = 130, cadencia = 4 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palabras = texto.split(" ");
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: `0 ${tam * 0.22}px`, lineHeight: 1.02 }}>
      {palabras.map((p, i) => {
        const marcado = /^\*.*\*[¿?¡!.,:]*$/.test(p) || /^[¿¡]?\*.*\*/.test(p);
        const limpio = p.replace(/\*/g, "");
        const s = spring({ frame: frame - inicio - i * cadencia, fps, config: { damping: 12, mass: 0.6 } });
        return (
          <span
            key={i}
            style={{
              fontFamily: "Anton",
              fontSize: tam,
              textTransform: "uppercase",
              color: marcado ? "#0a0c09" : color,
              background: marcado ? acento : "transparent",
              padding: marcado ? `0 ${tam * 0.12}px` : 0,
              transform: `translateY(${(1 - s) * 60}px) scale(${0.85 + 0.15 * s})`,
              opacity: s,
              display: "inline-block",
              textShadow: marcado ? "none" : "0 6px 24px rgba(0,0,0,.45)",
            }}
          >
            {limpio}
          </span>
        );
      })}
    </div>
  );
};

// ---------- fondo ----------
const Cancha = ({ t, progreso }) => {
  // perspectiva: fondo lejano en y=300 (ancho 360), fondo cercano en y=1240 (ancho 1500)
  const yf = 300, yn = 1240, wf = 360, wn = 1500, cx = 540;
  const P = (u, v) => {
    const y = yf + (yn - yf) * v;
    const half = wf / 2 + ((wn - wf) / 2) * v;
    return [cx + (u - 0.5) * 2 * half, y];
  };
  const pts = (arr) => arr.map((p) => p.join(",")).join(" ");
  const sing = (10.97 - 8.23) / 2 / 10.97;
  const serv = (11.885 - 6.4) / 23.77;
  const lineas = [
    [P(0, 0), P(1, 0)], [P(0, 1), P(1, 1)],
    [P(0, 0), P(0, 1)], [P(1, 0), P(1, 1)],
    [P(sing, 0), P(sing, 1)], [P(1 - sing, 0), P(1 - sing, 1)],
    [P(sing, serv), P(1 - sing, serv)], [P(sing, 1 - serv), P(1 - sing, 1 - serv)],
    [P(0.5, serv), P(0.5, 1 - serv)],
  ];
  const e = 0.18;
  const [ra, rb] = [P(-0.04, 0.5), P(1.04, 0.5)];
  return (
    <svg width={1080} height={1920} style={{ position: "absolute" }}>
      <polygon points={pts([P(-e, -0.08), P(1 + e, -0.08), P(1 + e, 1.1), P(-e, 1.1)])} fill={t.borde} />
      <polygon points={pts([P(0, 0), P(1, 0), P(1, 1), P(0, 1)])} fill={t.sup} />
      {lineas.map(([a, b], i) => {
        const largo = Math.hypot(b[0] - a[0], b[1] - a[1]);
        return (
          <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="white" strokeOpacity={0.92}
            strokeWidth={6} strokeDasharray={largo} strokeDashoffset={largo * (1 - progreso)} />
        );
      })}
      <polygon points={pts([ra, rb, [rb[0], rb[1] - 46], [ra[0], ra[1] - 46]])} fill="rgba(8,10,8,.55)" />
      <line x1={ra[0]} y1={ra[1] - 46} x2={rb[0]} y2={rb[1] - 46} stroke="white" strokeWidth={7} />
    </svg>
  );
};

const Pelota = ({ x, y, r, giro }) => (
  <svg width={r * 2 + 4} height={r * 2 + 4} style={{ position: "absolute", left: x - r, top: y - r, transform: `rotate(${giro}deg)` }}>
    <defs>
      <radialGradient id="g" cx="35%" cy="30%" r="75%">
        <stop offset="0%" stopColor="#f4ff9a" />
        <stop offset="55%" stopColor="#d4ef3e" />
        <stop offset="100%" stopColor="#8fa81c" />
      </radialGradient>
    </defs>
    <circle cx={r + 2} cy={r + 2} r={r} fill="url(#g)" />
    <path d={`M ${r * 0.25} ${r * 0.45} Q ${r * 1.05} ${r * 1.0} ${r * 0.3} ${r * 1.75}`} stroke="white" strokeWidth={r / 11} fill="none" />
    <path d={`M ${r * 1.8} ${r * 0.3} Q ${r * 1.0} ${r * 1.0} ${r * 1.75} ${r * 1.6}`} stroke="white" strokeWidth={r / 11} fill="none" />
  </svg>
);

const Fondo = ({ d, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const zoom = interpolate(frame, [0, 300], [1, 1.08]);
  const prog = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: "clamp" });
  const desliz = (frame * 1.2) % 92;
  const jug = d.jugadores || [];
  const grande = (d.dato || d.etiqueta || "").toUpperCase().split(" ")[0].slice(0, 6);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${t.a} 0%, ${t.b} 85%)`, overflow: "hidden" }}>
      <AbsoluteFill style={{
        backgroundImage: `repeating-linear-gradient(45deg, rgba(255,255,255,.035) 0 22px, transparent 22px 46px)`,
        transform: `translateX(${desliz}px)`, width: 1300, left: -110,
      }} />
      <div style={{
        position: "absolute", top: -40, width: 1080, textAlign: "center", fontFamily: "Anton", fontSize: 520,
        color: "transparent", WebkitTextStroke: `4px ${t.acento}55`, letterSpacing: 4,
        transform: `translateY(${interpolate(frame, [0, 300], [0, 40])}px)`,
      }}>{grande}</div>
      {jug.length === 0 && (
        <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: "50% 30%" }}>
          <Cancha t={t} progreso={prog} />
        </AbsoluteFill>
      )}
      {jug.length === 1 && (
        <AbsoluteFill style={{ height: 1240, overflow: "hidden" }}>
          <Img src={staticFile(jug[0].archivo)} style={{ width: 1080, height: 1240, objectFit: "cover", objectPosition: "50% 20%", transform: `scale(${zoom})` }} />
        </AbsoluteFill>
      )}
      {jug.length === 2 && [0, 1].map((k) => {
        const s = spring({ frame: frame - 4, fps, config: { damping: 16 } });
        return (
          <div key={k} style={{ position: "absolute", top: 0, left: k * 540, width: 540, height: 1240, overflow: "hidden",
            transform: `translateX(${(1 - s) * (k ? 540 : -540)}px)` }}>
            <Img src={staticFile(jug[k].archivo)} style={{ width: 540, height: 1240, objectFit: "cover", objectPosition: "50% 20%", transform: `scale(${zoom})` }} />
          </div>
        );
      })}
      {/* degradado hacia abajo para el texto */}
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,.35) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 42%, ${t.b} 68%)` }} />
    </AbsoluteFill>
  );
};

const Banderas = ({ codigos, inicio = 6 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!codigos || !codigos.length) return null;
  return (
    <div style={{ position: "absolute", top: 470, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 40 }}>
      {codigos.slice(0, 2).map((c, i) => {
        const s = spring({ frame: frame - inicio - i * 6, fps, config: { damping: 10 } });
        return (
          <React.Fragment key={c}>
            {i === 1 && (
              <div style={{ fontFamily: "Anton", fontSize: 110, color: BLANCO, opacity: s, transform: `scale(${s})`,
                WebkitTextStroke: "4px #0a0c09" }}>VS</div>
            )}
            <Img src={staticFile(`banderas/${c}.png`)} style={{ height: 230, border: "7px solid white", borderRadius: 6,
              boxShadow: "0 16px 40px rgba(0,0,0,.5)", transform: `scale(${s}) rotate(${(1 - s) * (i ? 12 : -12)}deg)` }} />
          </React.Fragment>
        );
      })}
    </div>
  );
};

const FichasJugadores = ({ jug, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!jug || !jug.length) return null;
  const s = spring({ frame: frame - 14, fps, config: { damping: 14 } });
  return (
    <>
      {jug.length === 2 && (
        <div style={{ position: "absolute", left: 540 - 80, top: 560, width: 160, height: 160, borderRadius: 80, background: "#0a0c09",
          border: `6px solid ${t.acento}`, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: "Anton", fontSize: 76, color: BLANCO, transform: `scale(${s})` }}>VS</div>
      )}
      {jug.map((j, k) => (
        <div key={k} style={{ position: "absolute", top: 770, left: jug.length === 2 ? k * 540 : 0, width: jug.length === 2 ? 540 : 1080,
          display: "flex", flexDirection: "column", alignItems: jug.length === 2 ? "center" : "flex-start",
          paddingLeft: jug.length === 2 ? 0 : 84, opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 14, background: "rgba(10,12,9,.82)", borderRadius: 34, padding: "10px 22px" }}>
            {j.pais && <Img src={staticFile(`banderas/${j.pais}.png`)} style={{ height: 36, borderRadius: 3 }} />}
            <span style={{ fontFamily: "Archivo", fontWeight: 800, fontSize: 32, color: BLANCO, textTransform: "uppercase" }}>{j.nombre}</span>
          </div>
          <span style={{ fontFamily: "Archivo", fontSize: 19, color: "#cfd6cc", marginTop: 8 }}>Foto: {j.credito}</span>
        </div>
      ))}
    </>
  );
};

// ---------- escenas ----------
const Pildora = ({ texto, color = VERDE, s = 1 }) => (
  <div style={{ display: "inline-block", background: color, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800,
    fontSize: 34, textTransform: "uppercase", padding: "10px 24px", borderRadius: 34, letterSpacing: 1,
    transform: `scale(${s})`, transformOrigin: "left center" }}>{texto}</div>
);

const EscenaGancho = ({ d, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14 } });
  const salida = interpolate(frame, [78, 90], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: 1 - salida, transform: `translateY(${-salida * 80}px)` }}>
      <div style={{ position: "absolute", left: 84, right: 84, top: 1060 }}>
        <Pildora texto={d.etiqueta} s={s} />
        <div style={{ height: 30 }} />
        <TextoAnimado texto={d.gancho || d.titulo} inicio={6} acento={t.acento} tam={d.gancho && d.gancho.length > 32 ? 112 : 132} />
      </div>
    </AbsoluteFill>
  );
};

const Contador = ({ valor, inicio }) => {
  // si el dato empieza con número o con #, lo hace contar; si no, lo escribe tal cual
  const frame = useCurrentFrame();
  const m = /^(#?)(\d{1,6})(.*)$/.exec(valor || "");
  if (!m) return <>{valor}</>;
  const n = parseInt(m[2], 10);
  const p = interpolate(frame, [inicio, inicio + 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const facil = 1 - Math.pow(1 - p, 3);
  return <>{m[1]}{Math.round(n * facil)}{m[3]}</>;
};

const EscenaDato = ({ d, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 14 } });
  const s2 = spring({ frame: frame - 10, fps, config: { damping: 11 } });
  const s3 = spring({ frame: frame - 22, fps, config: { damping: 14 } });
  const salida = interpolate(frame, [108, 120], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: 1 - salida }}>
      <div style={{ position: "absolute", left: 84, right: 84, top: 1030 }}>
        <div style={{ fontFamily: "Anton", fontSize: 92, lineHeight: 1.04, color: BLANCO, textTransform: "uppercase",
          opacity: s1, transform: `translateY(${(1 - s1) * 40}px)` }}>{d.titulo}</div>
        <div style={{ fontFamily: "Anton", fontSize: 210, lineHeight: 1, color: t.acento, marginTop: 16,
          transform: `scale(${0.6 + 0.4 * s2})`, transformOrigin: "left center", opacity: s2,
          textShadow: `0 0 60px ${t.acento}55` }}>
          <Contador valor={(d.dato || "").toUpperCase()} inicio={10} />
        </div>
        <div style={{ fontFamily: "Archivo", fontWeight: 600, fontSize: 40, color: BLANCO, marginTop: 10,
          opacity: s3, transform: `translateY(${(1 - s3) * 20}px)` }}>{d.detalle}</div>
      </div>
      <div style={{ position: "absolute", right: 84, bottom: 300, fontFamily: "Archivo", fontSize: 24, color: "#aab3a8" }}>
        Fuente: {d.fuente}
      </div>
    </AbsoluteFill>
  );
};

const EscenaCTA = ({ d, t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const velo = interpolate(frame, [0, 12], [0, 0.82], { extrapolateRight: "clamp" });
  const sLogo = spring({ frame: frame - 4, fps, config: { damping: 10 } });
  const sTxt = spring({ frame: frame - 14, fps, config: { damping: 14 } });
  const pulso = 1 + 0.04 * Math.sin((frame - 26) / 4);
  const sBtn = spring({ frame: frame - 26, fps, config: { damping: 9 } });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: t.b, opacity: velo }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", padding: "0 84px", gap: 46 }}>
        <Img src={staticFile("logo.jpg")} style={{ width: 230, height: 230, borderRadius: 30, transform: `scale(${sLogo})`,
          boxShadow: `0 0 80px ${VERDE}44` }} />
        <div style={{ fontFamily: "Anton", fontSize: 104, lineHeight: 1.05, color: BLANCO, textAlign: "center",
          textTransform: "uppercase", opacity: sTxt, transform: `translateY(${(1 - sTxt) * 40}px)` }}>
          {d.cta || "¿Quieres jugar así?"}
        </div>
        <div style={{ background: VERDE, color: "#0a0c09", fontFamily: "Archivo", fontWeight: 800, fontSize: 44,
          padding: "22px 44px", borderRadius: 60, transform: `scale(${sBtn * pulso})`, textAlign: "center" }}>
          {d.cta_accion || "Escríbenos CLASE por DM"}
        </div>
        <div style={{ fontFamily: "Archivo", fontWeight: 800, fontSize: 40, color: VERDE, opacity: sTxt }}>@hvte.nnis</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- composición ----------
export const Historia = (d) => {
  useFuentes();
  const frame = useCurrentFrame();
  const t = TEMAS[d.tema] || TEMAS.hv;
  const jug = d.jugadores || [];
  // pelota que cruza en la escena del gancho (solo si no hay fotos ni banderas)
  const conPelota = jug.length === 0 && !(d.banderas || []).length;
  const px = interpolate(frame, [4, 70], [-140, 820], { extrapolateRight: "clamp" });
  const py = 640 - 330 * Math.sin(Math.min(1, Math.max(0, (frame - 4) / 66)) * Math.PI) + (frame > 70 ? Math.abs(Math.sin((frame - 70) / 6)) * -30 * Math.exp(-(frame - 70) / 25) : 0);
  const volumen = (f) => interpolate(f, [0, 10, 270, 300], [0, 0.8, 0.8, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: t.b }}>
      <Audio src={staticFile("musica.mp3")} volume={volumen} />
      <Fondo d={d} t={t} />
      <Banderas codigos={jug.length ? [] : d.banderas} />
      <FichasJugadores jug={jug} t={t} />
      {conPelota && frame < 210 && <Pelota x={px} y={py} r={110} giro={frame * 9} />}
      <Img src={staticFile("logo.jpg")} style={{ position: "absolute", left: 76, top: 214, width: 120, height: 120, borderRadius: 14 }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 12, height: 1920, background: VERDE }} />
      <Sequence from={0} durationInFrames={90}><EscenaGancho d={d} t={t} /></Sequence>
      <Sequence from={90} durationInFrames={120}><EscenaDato d={d} t={t} /></Sequence>
      <Sequence from={210} durationInFrames={90}><EscenaCTA d={d} t={t} /></Sequence>
    </AbsoluteFill>
  );
};
