"""Genera una historia de Instagram (1080x1920 JPEG) con la marca HV Tennis.

Uso: python render.py historias/2026-12-15-a.json
Crea la imagen .jpg junto al .json.

Campos del JSON:
  etiqueta  texto corto arriba, p. ej. "GRAND SLAM" o "TORNEOS ECUADOR"
  titulo    titular grande (máx. ~40 caracteres)
  cuerpo    1 a 3 frases cortas
  datos     lista de [etiqueta, valor], máx. 4 (fechas, sede, categoría...)
  fuente    nombre corto de la fuente, p. ej. "ATP Tour"
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
W, H = 1080, 1920
BG = (10, 12, 9)
VERDE = (55, 222, 43)
BLANCO = (240, 244, 238)
GRIS = (150, 160, 150)
CAJA = (24, 30, 23)


def fuente(nombre, tam, peso=None):
    f = ImageFont.truetype(str(BASE / "fonts" / nombre), tam)
    if peso:
        try:
            f.set_variation_by_axes([peso, 100])
        except Exception:
            pass
    return f


def partir(draw, texto, f, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if draw.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def maquetar(d, dr, esc, dibujar=None):
    """Calcula (y dibuja si dibujar=True) el contenido. Devuelve la y final."""
    M = 90
    ancho = W - 2 * M
    y = 400
    f_et = fuente("Archivo.ttf", 38, 700)
    et = d.get("etiqueta", "").upper()
    if dibujar:
        tw = dr.textlength(et, font=f_et)
        dr.rounded_rectangle([M, y, M + tw + 44, y + 66], radius=33, fill=VERDE)
        dr.text((M + 22, y + 10), et, font=f_et, fill=BG)
    y += 110

    tam = int(136 * esc)
    f_ti = fuente("Anton-Regular.ttf", tam)
    for ln in partir(dr, d["titulo"].upper(), f_ti, ancho):
        if dibujar:
            dr.text((M, y), ln, font=f_ti, fill=BLANCO)
        y += int(tam * 1.12)
    y += 24
    if dibujar:
        dr.rectangle([M, y, M + 160, y + 10], fill=VERDE)
    y += 50

    tc = int(44 * esc)
    f_cu = fuente("Archivo.ttf", tc, 500)
    for frase in d.get("cuerpo", []):
        for ln in partir(dr, frase, f_cu, ancho):
            if dibujar:
                dr.text((M, y), ln, font=f_cu, fill=BLANCO)
            y += int(tc * 1.35)
        y += int(tc * 0.5)
    y += 20

    datos = d.get("datos", [])[:4]
    if datos:
        f_dl = fuente("Archivo.ttf", int(30 * esc), 700)
        f_dv = fuente("Archivo.ttf", int(42 * esc), 700)
        paso = int(110 * esc)
        alto = 50 + len(datos) * paso
        if dibujar:
            dr.rounded_rectangle([M, y, W - M, y + alto], radius=28, fill=CAJA, outline=(40, 60, 38), width=2)
            yy = y + 30
            for etq, val in datos:
                dr.text((M + 40, yy), str(etq).upper(), font=f_dl, fill=VERDE)
                dr.text((M + 40, yy + int(38 * esc)), str(val), font=f_dv, fill=BLANCO)
                yy += paso
        y += alto
    return y


def render(ruta_json):
    d = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    M = 90
    dr.rectangle([0, 0, 14, H], fill=VERDE)

    logo = Image.open(BASE / "assets" / "logo.jpg").convert("RGB").resize((150, 150), Image.LANCZOS)
    im.paste(logo, (M - 12, 220))

    limite = H - 370
    esc = 1.0
    while esc > 0.55 and maquetar(d, dr, esc) > limite:
        esc -= 0.05
    if maquetar(d, dr, esc) > limite:
        sys.exit("ERROR: demasiado texto, acorta el titulo, el cuerpo o los datos")
    maquetar(d, dr, esc, dibujar=True)

    f_pie = fuente("Archivo.ttf", 34, 700)
    f_src = fuente("Archivo.ttf", 28, 500)
    dr.line([M, H - 335, W - M, H - 335], fill=(40, 60, 38), width=2)
    dr.text((M, H - 305), "@hvte.nnis  ·  HV Tennis Academy", font=f_pie, fill=VERDE)
    dr.text((M, H - 255), "Clases y análisis biomecánico · 099 285 7410", font=f_src, fill=GRIS)
    if d.get("fuente"):
        dr.text((M, H - 212), "Fuente: " + d["fuente"], font=f_src, fill=GRIS)

    salida = Path(ruta_json).with_suffix(".jpg")
    im.save(salida, "JPEG", quality=90)
    print(salida, "escala", round(esc, 2))


if __name__ == "__main__":
    for r in sys.argv[1:]:
        render(r)
