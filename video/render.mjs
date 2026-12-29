// Renderiza una historia con Remotion.
// Uso: node render.mjs ../historias/2026-12-20-1300.json
// Crea el .mp4 junto al .json (10 s, 1080x1920, con música).
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const raiz = path.resolve(aqui, "..");
const entrada = path.resolve(process.argv[2]);
const d = JSON.parse(fs.readFileSync(entrada, "utf8"));

// carpeta public solo con lo que esta historia necesita
const pub = path.join(aqui, "public");
fs.rmSync(pub, { recursive: true, force: true });
fs.mkdirSync(path.join(pub, "fonts"), { recursive: true });
fs.mkdirSync(path.join(pub, "banderas"), { recursive: true });
const copiar = (de, a) => {
  fs.mkdirSync(path.dirname(path.join(pub, a)), { recursive: true });
  fs.copyFileSync(path.join(raiz, de), path.join(pub, a));
};
copiar("fonts/Anton-Regular.ttf", "fonts/Anton-Regular.ttf");
copiar("fonts/Archivo.ttf", "fonts/Archivo.ttf");
copiar("assets/logo.jpg", "logo.jpg");
copiar("assets/musica.mp3", "musica.mp3");
copiar("assets/musica-2.mp3", "musica-2.mp3");
for (const s of ["hit", "whoosh", "pop", "tick", "riser", "impacto"]) copiar(`assets/sfx/${s}.wav`, `sfx/${s}.wav`);
const paises = new Set([...(d.banderas || []), ...[...(d.jugadores || []), ...(d.lista || []), ...(d.escenas || [])].map((j) => j.pais).filter(Boolean)]);
for (const p of paises) copiar(`assets/banderas/${p}.png`, `banderas/${p}.png`);
for (const j of d.jugadores || []) copiar(j.archivo, j.archivo);

// ---------- reposteo de un reel propio ----------
if (d.tipo === "repost") {
  const npxR = process.platform === "win32" ? "npx.cmd" : "npx";
  const opR = { cwd: aqui, stdio: "inherit", shell: process.platform === "win32" };
  const r = await fetch(d.video_url);
  if (!r.ok) throw new Error(`No se pudo descargar el reel: ${r.status}`);
  fs.writeFileSync(path.join(pub, "reel.mp4"), Buffer.from(await r.arrayBuffer()));
  const dur = parseFloat(execFileSync(npxR, ["remotion", "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "csv=p=0", path.join(pub, "reel.mp4")], { cwd: aqui, shell: process.platform === "win32" }).toString().trim()) || 15;
  const propsR = path.join(aqui, "out", "props.json");
  fs.mkdirSync(path.dirname(propsR), { recursive: true });
  fs.writeFileSync(propsR, JSON.stringify({ ...d, duracion: Math.min(15, dur) }));
  const crudoR = path.join(aqui, "out", "crudo.mp4");
  const salidaR = entrada.replace(/\.json$/, ".mp4");
  execFileSync(npxR, ["remotion", "render", "src/index.jsx", "Repost", crudoR, `--props=${propsR}`, "--codec=h264", "--crf=20", "--log=error"], opR);
  execFileSync(npxR, ["remotion", "ffmpeg", "-y", "-loglevel", "error", "-i", crudoR, "-af", "loudnorm=I=-14:TP=-1.0:LRA=9",
    "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salidaR], opR);
  for (const [nombre, t] of [["e0", 0], ["e1", Math.max(0, Math.min(15, dur) - 1)]]) {
    execFileSync(npxR, ["remotion", "ffmpeg", "-y", "-loglevel", "error", "-ss", t.toFixed(2), "-i", salidaR, "-frames:v", "1",
      "-q:v", "3", entrada.replace(/\.json$/, `_${nombre}.jpg`)], opR);
  }
  console.log(salidaR, "repost");
  process.exit(0);
}

const props = path.join(aqui, "out", "props.json");
fs.mkdirSync(path.dirname(props), { recursive: true });
fs.writeFileSync(props, JSON.stringify(d));

const salida = entrada.replace(/\.json$/, ".mp4");
const crudo = path.join(aqui, "out", "crudo.mp4");
const npx = process.platform === "win32" ? "npx.cmd" : "npx";
const op = { cwd: aqui, stdio: "inherit", shell: process.platform === "win32" };
execFileSync(npx, ["remotion", "render", "src/index.jsx", "Historia", crudo, `--props=${props}`,
  "--codec=h264", "--crf=20", "--log=error"], op);

// masterizado: volumen estándar de redes (-14 LUFS), picos por debajo de -1 dB, sin tocar la imagen
execFileSync(npx, ["remotion", "ffmpeg", "-y", "-loglevel", "error", "-i", crudo,
  "-af", "loudnorm=I=-14:TP=-1.0:LRA=9", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
  "-movflags", "+faststart", salida], op);

// imágenes para el control de calidad: el cuadro 0 (lo primero que se ve) y un cuadro de cada escena
const { aEscenas, planear, elegirPista } = await import("./src/plan.js");
const plan = planear(aEscenas(d), elegirPista(d));
const cuadros = [["e0", 0], ...plan.map((e, i) => [`e${i + 1}`, e.desde + Math.min(e.dur - 3, Math.round(e.dur * 0.7))])];
for (const [nombre, cuadro] of cuadros) {
  execFileSync(npx, ["remotion", "ffmpeg", "-y", "-loglevel", "error", "-ss", (cuadro / 30).toFixed(3), "-i", salida,
    "-frames:v", "1", "-q:v", "3", entrada.replace(/\.json$/, `_${nombre}.jpg`)],
    { cwd: aqui, stdio: "inherit", shell: process.platform === "win32" });
}
console.log(salida, `${plan.length} escenas`);
