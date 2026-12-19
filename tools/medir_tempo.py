"""Mide el tempo (BPM) y el primer golpe de cada canción de assets/ y lo guarda en assets/musica.json.

Uso: python tools/medir_tempo.py
Necesita ffmpeg y numpy. Se ejecuta una vez por canción nueva.
"""
import json
import subprocess
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent.parent
SR = 22050
HOP = 512


def cargar(ruta):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def envolvente(x):
    n = 2048
    ventana = np.hanning(n)
    cuadros = [np.abs(np.fft.rfft(x[i:i + n] * ventana)) for i in range(0, len(x) - n, HOP)]
    S = np.log1p(np.array(cuadros))
    flujo = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    flujo = flujo - np.convolve(flujo, np.ones(16) / 16, mode="same")
    return np.maximum(flujo, 0)


def tempo(env):
    """Tempo por el espectro de la envolvente (tempograma) y fase por coincidencia con los golpes."""
    fps = SR / HOP
    E = np.abs(np.fft.rfft(env - env.mean(), n=len(env) * 4))
    fr = np.fft.rfftfreq(len(env) * 4, 1 / fps) * 60
    sel = (fr > 70) & (fr < 181)
    bpm = float(fr[sel][np.argmax(E[sel])])
    periodo = 60 / bpm * fps
    fases = np.arange(0, periodo, 0.25)
    puntaje = [env[np.round(np.arange(f, len(env), periodo)).astype(int).clip(0, len(env) - 1)].sum() for f in fases]
    primer = fases[int(np.argmax(puntaje))] / fps
    return bpm, float(primer)


def main():
    salida = {}
    for f in sorted((BASE / "assets").glob("musica*.mp3")):
        x = cargar(f)
        bpm, primer = tempo(envolvente(x))
        salida[f.name] = {"bpm": round(bpm, 1), "primer_golpe": round(primer, 3), "duracion": round(len(x) / SR, 2)}
        print(f.name, salida[f.name])
    (BASE / "assets" / "musica.json").write_text(json.dumps(salida, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
