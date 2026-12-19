// Guion, ritmo y música: compartido por el video (Guion.jsx) y por render.mjs.
const FPS = 30;
const palabras = (t = "") => t.trim().split(/\s+/).filter(Boolean).length;
// 0,3 s por palabra o 17 caracteres por segundo (lo que sea mayor) + entrada
const leer = (t = "") => Math.max(palabras(t) * 0.3, t.length / 17);

// Pistas con su tempo medido (tools/medir_tempo.py -> assets/musica.json).
// "desde" = segundo de la canción donde empieza; "golpes" = cada cuántos beats puede caer un corte.
export const PISTAS = {
  energia: { src: "musica.mp3", desde: 0, bpm: 129.3, primer: 0.435, golpes: 1 },
  energia2: { src: "musica.mp3", desde: 9, bpm: 129.3, primer: 0.435, golpes: 1 },
  tension: { src: "musica-2.mp3", desde: 0, bpm: 160.4, primer: 0.157, golpes: 2 },
};

export const elegirPista = (d) => {
  if (PISTAS[d.musica]) return PISTAS[d.musica];
  const claves = Object.keys(PISTAS);
  const txt = (d.etiqueta || "") + (d.tema || "");
  let h = 0;
  for (const c of txt) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return PISTAS[claves[h % claves.length]];
};

// ---------- convierte el formato viejo (gancho/dato/cta) en escenas ----------
export const aEscenas = (d) => {
  if (Array.isArray(d.escenas) && d.escenas.length) return d.escenas;
  const es = [{ tipo: "gancho", texto: d.gancho || d.titulo }];
  if (d.formato === "top" && d.lista) {
    d.lista.forEach((it, i) => es.push({ tipo: "item", rank: i + 1, titulo: it.nombre, valor: it.valor, pais: it.pais }));
  } else if (d.dato) {
    es.push({ tipo: "dato", valor: d.dato, etiqueta: d.titulo, texto: d.detalle });
  }
  es.push({ tipo: "fin", texto: d.cta || "¿Quieres jugar así?", accion: d.cta_accion || "Escríbenos CLASE por DM" });
  return es;
};

const segundosEscena = (e) => {
  if (e.tipo === "gancho") return Math.max(2.4, leer(e.texto) + 0.9);
  if (e.tipo === "dato") return Math.max(2.8, 1.2 + leer(`${e.etiqueta || ""} ${e.texto || ""}`));
  if (e.tipo === "item") return Math.max(2.0, 0.7 + leer(`${e.titulo || ""} ${e.texto || ""}`));
  if (e.tipo === "fin") return Math.max(2.8, leer(`${e.texto} ${e.accion || ""}`) + 1.0);
  return Math.max(2.0, leer(e.texto) + 0.6);
};

// ---------- tiempos de cada escena, en cuadros, con los cortes sobre el beat ----------
export const planear = (escenas, pista) => {
  const paso = pista ? (60 / pista.bpm) * pista.golpes : 0;
  // posición del primer golpe en el tiempo del video (la canción puede empezar a mitad)
  const fase = pista ? (((pista.primer - pista.desde) % paso) + paso) % paso : 0;
  const alBeat = (t) => {
    if (!pista) return t;
    const k = Math.round((t - fase) / paso);
    let b = fase + k * paso;
    if (b < t - 0.35) b += paso; // nunca acortar una escena más de 0,35 s
    return b;
  };
  let t = 0;
  return escenas.map((e, i) => {
    const ultima = i === escenas.length - 1;
    const fin = ultima ? t + segundosEscena(e) : alBeat(t + segundosEscena(e));
    const desde = Math.round(t * FPS);
    const dur = Math.round(fin * FPS) - desde;
    t = fin;
    return { ...e, desde, dur };
  });
};

export const duracionTotal = (d) => {
  const plan = planear(aEscenas(d), elegirPista(d));
  const ult = plan[plan.length - 1];
  return Math.min(60 * FPS, ult.desde + ult.dur);
};
