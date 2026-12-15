"""Genera una historia de Instagram (1080x1920 JPEG) con la marca HV Tennis.

Uso: python render.py historias/2026-12-15-a.json
Crea junto al .json: la imagen .jpg y el video .mp4 (10 s, con música).

Campos del JSON:
  etiqueta  texto corto arriba, p. ej. "GRAND SLAM" o "TORNEOS ECUADOR"
  titulo    titular grande (máx. ~40 caracteres)
  cuerpo    1 a 3 frases cortas
  datos     lista de [etiqueta, valor], máx. 4 (fechas, sede, categoría...)
  fuente    nombre corto de la fuente, p. ej. "ATP Tour"
  fondo     (opcional) nombre de una foto de assets/fondos; si falta se elige una
  imagen    (opcional) {"archivo": "historias/_candidatas/2.jpg", "credito": "Autor · CC BY 2.0"}
            foto libre de buscar_imagen.py; reemplaza la foto de la academia
  banderas  (opcional) 1 o 2 códigos de país ISO de 2 letras, p. ej. ["ec", "au"]
"""
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request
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


def maquetar(d, dr, esc, dibujar=None, y0=400):
    """Calcula (y dibuja si dibujar=True) el contenido. Devuelve la y final."""
    M = 90
    ancho = W - 2 * M
    y = y0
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

    datos = d.get("datos", [])[:3]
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


FOTO_H = 640  # alto de la franja de foto arriba
Y_TEXTO = 590


def elegir_fondo(d):
    if d.get("imagen"):
        return BASE / d["imagen"]["archivo"]
    fondos = sorted((BASE / "assets" / "fondos").glob("*.jpg"))
    if d.get("fondo"):
        return BASE / "assets" / "fondos" / d["fondo"]
    h = int(hashlib.md5(d["titulo"].encode("utf-8")).hexdigest(), 16)
    return fondos[h % len(fondos)]


def capa_fondo(foto):
    """Lienzo oscuro con la foto arriba, fundida hacia abajo."""
    base = Image.new("RGB", (W, H), BG)
    im = Image.open(foto).convert("RGB")
    esc = max(W / im.width, FOTO_H / im.height)
    im = im.resize((int(im.width * esc) + 1, int(im.height * esc) + 1), Image.LANCZOS)
    x = (im.width - W) // 2
    im = im.crop((x, 0, x + W, FOTO_H))
    base.paste(im, (0, 0))
    return base


def capa_texto(d):
    """Capa transparente con degradado, logo, textos y pie."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        if y < 120:
            a = 110 - y * 0.6
        elif y < 330:
            a = 40
        elif y < FOTO_H:
            a = 40 + (y - 330) / (FOTO_H - 330) * 215
        else:
            a = 255
        gd.line([(0, y), (W, y)], fill=BG + (int(max(0, min(255, a))),))
    capa = Image.alpha_composite(capa, grad)
    dr = ImageDraw.Draw(capa)
    M = 90
    dr.rectangle([0, 0, 14, H], fill=VERDE)
    logo = Image.open(BASE / "assets" / "logo.jpg").convert("RGB").resize((150, 150), Image.LANCZOS)
    capa.paste(logo, (M - 12, 220))
    poner_banderas(capa, d.get("banderas") or [])
    # crédito de la foto (o aviso de que es de la academia)
    f_tag = fuente("Archivo.ttf", 26, 600)
    tag = "Foto: " + d["imagen"]["credito"] if d.get("imagen") else "Foto: entrenamiento HV Tennis"
    while dr.textlength(tag, font=f_tag) > W - 2 * M - 200 and len(tag) > 20:
        tag = tag[:-2]
    tw = dr.textlength(tag, font=f_tag)
    dr.rounded_rectangle([W - M - tw - 32, 236, W - M, 284], radius=24, fill=(10, 12, 9, 170))
    dr.text((W - M - tw - 16, 245), tag, font=f_tag, fill=(220, 228, 218, 255))

    limite = H - 370
    esc = 1.0
    while esc > 0.5 and maquetar(d, dr, esc, y0=Y_TEXTO) > limite:
        esc -= 0.05
    if maquetar(d, dr, esc, y0=Y_TEXTO) > limite:
        sys.exit("ERROR: demasiado texto, acorta el titulo, el cuerpo o los datos")
    maquetar(d, dr, esc, dibujar=True, y0=Y_TEXTO)

    f_pie = fuente("Archivo.ttf", 34, 700)
    f_src = fuente("Archivo.ttf", 28, 500)
    dr.line([M, H - 335, W - M, H - 335], fill=(40, 60, 38), width=2)
    dr.text((M, H - 305), "@hvte.nnis  ·  HV Tennis Academy", font=f_pie, fill=VERDE)
    dr.text((M, H - 255), "Clases y análisis biomecánico · 099 285 7410", font=f_src, fill=GRIS)
    if d.get("fuente"):
        dr.text((M, H - 212), "Fuente: " + d["fuente"], font=f_src, fill=GRIS)
    return capa, esc


def bandera(codigo):
    """Bandera en PNG desde flagcdn.com (dominio público), guardada en caché."""
    codigo = codigo.lower()
    cache = BASE / "assets" / "banderas" / f"{codigo}.png"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(f"https://flagcdn.com/w640/{codigo}.png",
                                     headers={"User-Agent": "hv-tennis-historias/1.0"})
        cache.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return Image.open(cache).convert("RGBA")


def poner_banderas(capa, codigos):
    codigos = codigos[:2]
    if not codigos:
        return
    alto = 160
    imgs = []
    for c in codigos:
        b = bandera(c)
        b = b.resize((int(b.width * alto / b.height), alto), Image.LANCZOS)
        marco = Image.new("RGBA", (b.width + 12, b.height + 12), (255, 255, 255, 255))
        marco.paste(b, (6, 6), b)
        imgs.append(marco)
    dr = ImageDraw.Draw(capa)
    f_vs = fuente("Anton-Regular.ttf", 96)
    sep = 150 if len(imgs) == 2 else 0
    total = sum(i.width for i in imgs) + sep
    x = (W - total) // 2
    y = 400
    for k, im in enumerate(imgs):
        sombra = Image.new("RGBA", im.size, (0, 0, 0, 140))
        capa.alpha_composite(sombra, (x + 8, y + 10))
        capa.alpha_composite(im, (x, y))
        x += im.width
        if k == 0 and len(imgs) == 2:
            vw = dr.textlength("VS", font=f_vs)
            dr.text((x + (sep - vw) / 2, y + alto / 2 - 58), "VS", font=f_vs, fill=(255, 255, 255, 255),
                    stroke_width=4, stroke_fill=(10, 12, 9, 255))
            x += sep


def ffmpeg_bin():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"], check=True)
        import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def hacer_video(fondo_jpg, capa_png, salida, segundos=10):
    fps = 30
    n = segundos * fps
    filtro = (
        f"[0:v]scale=2160:3840,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='0':d={n}:s={W}x{H}:fps={fps}[bg];"
        f"[bg][1:v]overlay=0:0,format=yuv420p[v];"
        f"[2:a]atrim=0:{segundos},afade=t=in:d=0.5,afade=t=out:st={segundos - 1.2}:d=1.2,volume=0.8[a]"
    )
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error",
           "-loop", "1", "-i", str(fondo_jpg),
           "-i", str(capa_png),
           "-i", str(BASE / "assets" / "musica.mp3"),
           "-filter_complex", filtro, "-map", "[v]", "-map", "[a]",
           "-t", str(segundos), "-r", str(fps),
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(salida)]
    subprocess.run(cmd, check=True)


def render(ruta_json):
    ruta = Path(ruta_json)
    d = json.loads(ruta.read_text(encoding="utf-8"))
    foto = elegir_fondo(d)
    fondo = capa_fondo(foto)
    capa, esc = capa_texto(d)

    final = Image.alpha_composite(fondo.convert("RGBA"), capa).convert("RGB")
    final.save(ruta.with_suffix(".jpg"), "JPEG", quality=90)

    tmp_fondo = ruta.with_name(ruta.stem + "_fondo.tmp.jpg")
    tmp_capa = ruta.with_name(ruta.stem + "_capa.tmp.png")
    fondo.save(tmp_fondo, quality=92)
    capa.save(tmp_capa)
    try:
        hacer_video(tmp_fondo, tmp_capa, ruta.with_suffix(".mp4"))
    finally:
        tmp_fondo.unlink(missing_ok=True)
        tmp_capa.unlink(missing_ok=True)
    print(ruta.with_suffix(".jpg"), ruta.with_suffix(".mp4"), "escala", round(esc, 2), "fondo", foto.name)


if __name__ == "__main__":
    for r in sys.argv[1:]:
        render(r)
