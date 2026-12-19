// Guion y ritmo: compartido por el video (Guion.jsx) y por render.mjs.
const FPS = 30;
const palabras = (t = "") => t.trim().split(/\s+/).filter(Boolean).length;
// 0,3 s por palabra o 17 caracteres por segundo (lo que sea mayor) + entrada
const leer = (t = "") => Math.max(palabras(t) * 0.3, t.length / 17);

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

// ---------- tiempos de cada escena, en cuadros ----------
export const planear = (escenas) => {
  let desde = 0;
  return escenas.map((e) => {
    let seg;
    if (e.tipo === "gancho") seg = Math.max(2.4, leer(e.texto) + 0.9);
    else if (e.tipo === "dato") seg = Math.max(2.8, 1.2 + leer(`${e.etiqueta || ""} ${e.texto || ""}`));
    else if (e.tipo === "item") seg = Math.max(2.0, 0.7 + leer(`${e.titulo || ""} ${e.texto || ""}`));
    else if (e.tipo === "fin") seg = Math.max(2.8, leer(`${e.texto} ${e.accion || ""}`) + 1.0);
    else seg = Math.max(2.0, leer(e.texto) + 0.6);
    const dur = Math.round(seg * FPS);
    const p = { ...e, desde, dur };
    desde += dur;
    return p;
  });
};

export const duracionTotal = (d) => {
  const plan = planear(aEscenas(d));
  const ult = plan[plan.length - 1];
  return Math.min(60 * FPS, ult.desde + ult.dur);
};

