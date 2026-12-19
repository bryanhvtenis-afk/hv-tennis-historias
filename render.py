"""Genera una historia de Instagram (1080x1920) con la marca HV Tennis.

Uso: python render.py historias/2026-12-15-a.json
Crea junto al .json: la imagen .jpg y el video .mp4 (8 s, con música y animación).

Diseño: una idea por historia. Imagen grande arriba, titular corto, un solo dato grande.

Campos del JSON:
  etiqueta  texto corto, p. ej. "COPA DAVIS 2027" (máx. ~20 caracteres)
  titulo    titular de 6-7 palabras como máximo
  dato      el número o fecha clave, muy corto: "5-7 FEB", "6-1 6-0", "#216 ATP"
  detalle   una línea pequeña bajo el dato: "Australia · Qualifiers, 1ª ronda"
  fuente    nombre corto de la fuente, p. ej. "ATP Tour"
  imagen    (opcional) {"archivo": "historias/_candidatas/2.jpg", "credito": "Autor · CC BY 2.0"}
            foto libre de buscar_imagen.py; si falta se usa una foto de la academia
  banderas  (opcional) 1 o 2 códigos de país ISO de 2 letras, p. ej. ["ec", "au"]
  jugadores (opcional) 1 o 2 fotos de tenistas de foto_jugador.py:
            [{"archivo": "...", "credito": "...", "nombre": "Andrés Andrade", "pais": "ec"}, ...]
            con 2 jugadores la pantalla se divide en dos con "VS"; reemplaza imagen y banderas
  fondo     (opcional) nombre de una foto de assets/fondos
"""
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).parent
W, H = 1080, 1920
M = 84
BG = (10, 12, 9)
VERDE = (55, 222, 43)
BLANCO = (244, 247, 242)
GRIS = (160, 170, 160)
FOTO_H = 1180          # alto de la imagen arriba
Y_FIN = H - 330        # el texto no baja de aquí (zona segura de Instagram)
SEGUNDOS = 8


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


# ---------- fondo ----------

# Paleta por tema: (arriba, abajo, superficie, borde de cancha, acento)
TEMAS = {
    "ao":       ((8, 32, 74), (4, 14, 34), (24, 104, 196), (14, 70, 140), (96, 200, 255)),
    "rg":       ((92, 36, 16), (28, 10, 4), (196, 96, 48), (150, 66, 30), (255, 170, 92)),
    "wim":      ((34, 14, 58), (10, 22, 14), (58, 128, 62), (40, 96, 44), (200, 160, 255)),
    "uso":      ((10, 26, 70), (4, 10, 30), (46, 96, 176), (52, 120, 76), (255, 214, 64)),
    "ecuador":  ((10, 24, 70), (4, 10, 30), (30, 70, 160), (20, 48, 120), (255, 210, 0)),
    "nacional": ((14, 18, 40), (6, 8, 18), (40, 64, 140), (28, 44, 100), (255, 255, 255)),
    "wta":      ((60, 10, 60), (16, 4, 20), (150, 40, 130), (110, 28, 96), (255, 120, 220)),
    "atp":      ((8, 30, 60), (4, 12, 26), (20, 90, 150), (14, 64, 110), (0, 200, 255)),
    "juvenil":  ((4, 50, 50), (2, 16, 18), (20, 140, 120), (14, 100, 88), (120, 255, 200)),
    "hv":       ((14, 40, 18), (6, 10, 6), (40, 120, 60), (28, 90, 44), (55, 222, 43)),
}
CLAVES_TEMA = [("australian", "ao"), ("melbourne", "ao"), ("roland", "rg"), ("garros", "rg"),
               ("arcilla", "rg"), ("wimbledon", "wim"), ("us open", "uso"), ("davis", "nacional"),
               ("billie", "nacional"), ("united cup", "nacional"), ("ecuador", "ecuador"),
               ("wta", "wta"), ("atp", "atp"), ("junior", "juvenil"), ("juvenil", "juvenil"),
               ("itf", "juvenil"), ("wtn", "juvenil")]


def tema(d):
    if d.get("tema") in TEMAS:
        return TEMAS[d["tema"]]
    texto = (d.get("etiqueta", "") + " " + d.get("titulo", "")).lower()
    for clave, t in CLAVES_TEMA:
        if clave in texto:
            return TEMAS[t]
    return TEMAS["hv"]


def elegir_fondo(d):
    if d.get("imagen"):
        return BASE / d["imagen"]["archivo"]
    return None


def recortar(foto, ancho, alto):
    im = Image.open(foto).convert("RGB")
    esc = max(ancho / im.width, alto / im.height)
    im = im.resize((int(im.width * esc) + 1, int(im.height * esc) + 1), Image.LANCZOS)
    x = (im.width - ancho) // 2
    y = max(0, int((im.height - alto) * 0.25))
    return im.crop((x, y, x + ancho, y + alto))


def degradado(c1, c2):
    import numpy as np
    t = np.linspace(0, 1, H)[:, None, None] ** 1.2
    arr = (np.array(c1) * (1 - t) + np.array(c2) * t).repeat(W, axis=1)
    return Image.fromarray(arr.astype("uint8"))


def cancha(im, superficie, borde):
    """Cancha de tenis en perspectiva, vista desde el fondo."""
    dr = ImageDraw.Draw(im, "RGBA")
    yf, yn = 300, 1240
    wf, wn = 360, 1500
    cx = W / 2

    def P(u, v):
        y = yf + (yn - yf) * v
        half = wf / 2 + (wn - wf) / 2 * v
        return (cx + (u - 0.5) * 2 * half, y)

    e = 0.18
    dr.polygon([P(-e, -0.08), P(1 + e, -0.08), P(1 + e, 1.1), P(-e, 1.1)], fill=borde + (255,))
    dr.polygon([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], fill=superficie + (255,))
    linea = (255, 255, 255, 235)

    def ancho(v):
        return max(2, int(3 + 7 * v))

    sing = (10.97 - 8.23) / 2 / 10.97
    serv = (11.885 - 6.40) / 23.77
    for v in (0, 1):
        dr.line([P(0, v), P(1, v)], fill=linea, width=ancho(v))
    for u in (0, 1, sing, 1 - sing):
        dr.line([P(u, 0), P(u, 1)], fill=linea, width=ancho(0.5))
    for v in (serv, 1 - serv):
        dr.line([P(sing, v), P(1 - sing, v)], fill=linea, width=ancho(v))
    dr.line([P(0.5, serv), P(0.5, 1 - serv)], fill=linea, width=ancho(0.5))
    a, b = P(-0.04, 0.5), P(1.04, 0.5)
    alto_red = 46
    dr.polygon([a, b, (b[0], b[1] - alto_red), (a[0], a[1] - alto_red)], fill=(10, 12, 10, 150))
    for i in range(0, int(b[0] - a[0]), 14):
        dr.line([(a[0] + i, a[1]), (a[0] + i, a[1] - alto_red)], fill=(255, 255, 255, 40), width=1)
    dr.line([(a[0], a[1] - alto_red), (b[0], b[1] - alto_red)], fill=(255, 255, 255, 255), width=7)


def pelota(im, cx, cy, r):
    """Pelota de tenis con sombreado y costura."""
    import numpy as np
    tam = 2 * r
    yy, xx = np.mgrid[0:tam, 0:tam]
    dx, dy = (xx - r) / r, (yy - r) / r
    dist = np.sqrt(dx ** 2 + dy ** 2)
    luz = np.clip(1.15 - np.sqrt((dx + 0.35) ** 2 + (dy + 0.4) ** 2) * 0.75, 0.35, 1.15)
    base = np.array([214, 240, 70])
    rgb = np.clip(base[None, None, :] * luz[..., None], 0, 255)
    alpha = np.clip((1 - dist) * r, 0, 1) * 255
    bola = Image.fromarray(np.dstack([rgb, alpha]).astype("uint8"))
    dd = ImageDraw.Draw(bola)
    w = max(4, r // 14)
    dd.arc([-r * 0.9, -r * 0.15, r * 1.05, r * 1.85], 290, 70, fill=(250, 252, 245, 255), width=w)
    dd.arc([r * 0.95, -r * 0.85, r * 2.9, r * 1.15], 110, 250, fill=(250, 252, 245, 255), width=w)
    mascara = Image.fromarray(alpha.astype("uint8"))
    bola.putalpha(mascara)
    # sombra sobre la cancha, lejos de la pelota (está en el aire)
    sw, sh = int(tam * 0.9), int(tam * 0.22)
    sombra = Image.new("RGBA", (sw + 60, sh + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([30, 30, sw + 30, sh + 30], fill=(0, 0, 0, 110))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)), (int(cx - sw / 2 - 30), int(cy + r * 2.6)))
    # estela de movimiento
    estela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(estela)
    for k in range(1, 7):
        t = k / 7
        ex = cx - 520 * (1 - t)
        ey = cy + 260 * (1 - t) ** 2 - 40 * (1 - t)
        rr = r * (0.35 + 0.5 * t)
        de.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=(214, 240, 70, int(10 + 30 * t)))
    im.alpha_composite(estela.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(bola, (int(cx - r), int(cy - r)))


def fondo_grafico(d):
    arriba, abajo, superficie, borde, acento = tema(d)
    im = degradado(arriba, abajo).convert("RGBA")
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(capa)
    for x in range(-H, W, 46):
        dr.line([(x, 0), (x + H, H)], fill=(255, 255, 255, 9), width=14)
    grande = (d.get("dato") or d.get("etiqueta") or "").upper().split(" ")[0][:6]
    if grande:
        f = fuente("Anton-Regular.ttf", 520)
        gw = dr.textlength(grande, font=f)
        dr.text(((W - gw) / 2, 0), grande, font=f, fill=(0, 0, 0, 0),
                stroke_width=4, stroke_fill=acento + (70,))
    im = Image.alpha_composite(im, capa)
    cancha(im, superficie, borde)
    if not d.get("banderas"):
        pelota(im, 790, 430, 118)
    return im.convert("RGB")


def capa_fondo(d, foto):
    jug = d.get("jugadores") or []
    if not jug and foto is None:
        return fondo_grafico(d)
    base = Image.new("RGB", (W, H), BG)
    if len(jug) == 2:
        mitad = W // 2
        base.paste(recortar(BASE / jug[0]["archivo"], mitad, FOTO_H), (0, 0))
        base.paste(recortar(BASE / jug[1]["archivo"], W - mitad, FOTO_H), (mitad, 0))
    elif len(jug) == 1:
        base.paste(recortar(BASE / jug[0]["archivo"], W, FOTO_H), (0, 0))
    else:
        base.paste(recortar(foto, W, FOTO_H), (0, 0))
    return base


def poner_jugadores(capa, jug):
    """Divisor, VS y una ficha con bandera y nombre por jugador."""
    if not jug:
        return
    dr = ImageDraw.Draw(capa)
    f_nom = fuente("Archivo.ttf", 34, 800)
    f_cr = fuente("Archivo.ttf", 20, 500)
    mitad = W // 2
    if len(jug) == 2:
        dr.rectangle([mitad - 3, 0, mitad + 3, 770], fill=VERDE + (255,))
        cx, cy, r = mitad, 610, 78
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BG + (255,), outline=VERDE + (255,), width=6)
        f_vs = fuente("Anton-Regular.ttf", 76)
        vw = dr.textlength("VS", font=f_vs)
        dr.text((cx - vw / 2, cy - 52), "VS", font=f_vs, fill=BLANCO + (255,))
        zonas = [(0, mitad), (mitad, W)]
    else:
        zonas = [(0, W)]
    for (x0, x1), j in zip(zonas, jug):
        nombre = j.get("nombre", "").upper()
        ban = None
        if j.get("pais"):
            ban = bandera(j["pais"])
            ban = ban.resize((int(ban.width * 40 / ban.height), 40), Image.LANCZOS)
        ancho = dr.textlength(nombre, font=f_nom) + (ban.width + 16 if ban else 0) + 40
        while ancho > (x1 - x0) - 40 and len(nombre) > 4:
            nombre = nombre[:-1]
            ancho = dr.textlength(nombre, font=f_nom) + (ban.width + 16 if ban else 0) + 40
        x = int(x0 + ((x1 - x0) - ancho) / 2) if len(jug) == 2 else M
        y = 790
        dr.rounded_rectangle([x, y, x + ancho, y + 64], radius=32, fill=(10, 12, 9, 215))
        xx = x + 20
        if ban:
            capa.alpha_composite(ban, (int(xx), y + 12))
            xx += ban.width + 16
        dr.text((xx, y + 12), nombre, font=f_nom, fill=BLANCO + (255,))
        cr = "Foto: " + j.get("credito", "")
        while dr.textlength(cr, font=f_cr) > (x1 - x0) - 40 and len(cr) > 10:
            cr = cr[:-2]
        cw = dr.textlength(cr, font=f_cr)
        cxx = x0 + ((x1 - x0) - cw) / 2 if len(jug) == 2 else M
        dr.text((cxx, y + 74), cr, font=f_cr, fill=(200, 208, 198, 255))


# ---------- banderas ----------

def bandera(codigo):
    """Bandera PNG de flagcdn.com (dominio público), con caché."""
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
    alto = 230 if len(codigos) == 2 else 280
    imgs = []
    for c in codigos:
        b = bandera(c)
        b = b.resize((int(b.width * alto / b.height), alto), Image.LANCZOS)
        marco = Image.new("RGBA", (b.width + 14, b.height + 14), (255, 255, 255, 255))
        marco.paste(b, (7, 7), b)
        imgs.append(marco)
    dr = ImageDraw.Draw(capa)
    f_vs = fuente("Anton-Regular.ttf", 110)
    sep = 140 if len(imgs) == 2 else 0
    x = (W - sum(i.width for i in imgs) - sep) // 2
    y = 520
    for k, im in enumerate(imgs):
        capa.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 150)), (x + 10, y + 12))
        capa.alpha_composite(im, (x, y))
        x += im.width
        if k == 0 and len(imgs) == 2:
            vw = dr.textlength("VS", font=f_vs)
            dr.text((x + (sep - vw) / 2, y + alto / 2 - 66), "VS", font=f_vs, fill=(255, 255, 255, 255),
                    stroke_width=5, stroke_fill=(10, 12, 9, 255))
            x += sep


# ---------- capas ----------

def capa_estatica(d):
    """Degradado, logo, crédito de la foto, banderas y pie."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(capa)
    grafico = not d.get("jugadores") and not d.get("imagen")
    oscuro = tema(d)[1] if grafico else BG
    ini, fin = (880, FOTO_H + 80) if grafico else (650, FOTO_H)
    base_a = 0 if grafico else 30
    for y in range(H):
        if y < 200:
            a = 120 - y * 0.45
        elif y < ini:
            a = base_a
        elif y < fin:
            a = base_a + (y - ini) / (fin - ini) * (255 - base_a)
        else:
            a = 255
        gd.line([(0, y), (W, y)], fill=oscuro + (int(max(0, min(255, a))),))
    dr = ImageDraw.Draw(capa)
    dr.rectangle([0, 0, 12, H], fill=VERDE)

    logo = Image.open(BASE / "assets" / "logo.jpg").convert("RGB").resize((128, 128), Image.LANCZOS)
    capa.paste(logo, (M - 8, 214))

    f_tag = fuente("Archivo.ttf", 24, 600)
    tag = "Foto: " + d["imagen"]["credito"] if d.get("imagen") else ""
    if d.get("jugadores"):
        tag = ""
    while dr.textlength(tag, font=f_tag) > W - 2 * M - 180 and len(tag) > 20:
        tag = tag[:-2]
    if tag:
        tw = dr.textlength(tag, font=f_tag)
        dr.rounded_rectangle([W - M - tw - 30, 252, W - M, 296], radius=22, fill=(10, 12, 9, 170))
        dr.text((W - M - tw - 15, 260), tag, font=f_tag, fill=(225, 232, 222, 255))

    if d.get("jugadores"):
        poner_jugadores(capa, d["jugadores"][:2])
    else:
        poner_banderas(capa, d.get("banderas") or [])

    f_pie = fuente("Archivo.ttf", 36, 800)
    f_src = fuente("Archivo.ttf", 26, 500)
    dr.text((M, H - 300), "@hvte.nnis", font=f_pie, fill=VERDE)
    if d.get("fuente"):
        src = "Fuente: " + d["fuente"]
        dr.text((W - M - dr.textlength(src, font=f_src), H - 292), src, font=f_src, fill=GRIS)
    return capa


def medir(d, esc):
    """Devuelve la y inicial y las líneas del titular para una escala dada."""
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ancho = W - 2 * M
    f_ti = fuente("Anton-Regular.ttf", int(150 * esc))
    lineas = partir(tmp, d["titulo"].upper(), f_ti, ancho)
    alto_ti = int(150 * esc * 1.08) * len(lineas)
    alto_dato = 0
    if d.get("dato"):
        alto_dato += 40 + int(130 * esc)
        if d.get("detalle"):
            alto_dato += 76
    alto_total = 66 + 34 + alto_ti + alto_dato
    y0 = Y_FIN - alto_total
    return y0, lineas, f_ti


def capas_texto(d):
    """Dos capas transparentes: (etiqueta + titular) y (dato + detalle)."""
    esc = 1.0
    while True:
        y0, lineas, f_ti = medir(d, esc)
        if (y0 >= FOTO_H - 250 and len(lineas) <= 3) or esc <= 0.6:
            break
        esc -= 0.05
    if len(lineas) > 3 or y0 < FOTO_H - 330:
        sys.exit("ERROR: el titular es muy largo, déjalo en 6-7 palabras")

    c1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(c1)
    y = y0
    f_et = fuente("Archivo.ttf", 34, 800)
    et = d.get("etiqueta", "").upper()
    if et:
        tw = dr.textlength(et, font=f_et)
        dr.rounded_rectangle([M, y, M + tw + 40, y + 60], radius=30, fill=VERDE)
        dr.text((M + 20, y + 10), et, font=f_et, fill=BG)
    y += 66 + 34
    paso = int(150 * esc * 1.08)
    for ln in lineas:
        dr.text((M, y), ln, font=f_ti, fill=BLANCO)
        y += paso

    c2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr2 = ImageDraw.Draw(c2)
    if d.get("dato"):
        y += 40
        f_dato = fuente("Anton-Regular.ttf", int(130 * esc))
        acento = tema(d)[4] if not d.get("jugadores") and not d.get("imagen") else VERDE
        dr2.text((M, y - int(14 * esc)), d["dato"].upper(), font=f_dato, fill=acento)
        y += int(130 * esc) + 20
        if d.get("detalle"):
            f_det = fuente("Archivo.ttf", 38, 600)
            det = d["detalle"]
            while dr2.textlength(det, font=f_det) > W - 2 * M and len(det) > 10:
                det = det[:-2]
            dr2.text((M, y + 8), det, font=f_det, fill=BLANCO)
    return c1, c2, esc


# ---------- video ----------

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


def hacer_video(fondo, estatica, titulo, dato, salida, seg=SEGUNDOS):
    fps = 30
    n = seg * fps
    filtro = (
        f"[0:v]scale=2160:3840,zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='0':d={n}:s={W}x{H}:fps={fps}[bg];"
        f"[1:v]format=rgba[es];"
        f"[2:v]format=rgba,fade=t=in:st=0.3:d=0.5:alpha=1[ti];"
        f"[3:v]format=rgba,fade=t=in:st=1.0:d=0.5:alpha=1[da];"
        f"[bg][es]overlay=0:0[a1];"
        f"[a1][ti]overlay=x=0:y='max(0,50-(t-0.3)*100)'[a2];"
        f"[a2][da]overlay=x=0:y='max(0,50-(t-1.0)*100)',format=yuv420p[v];"
        f"[4:a]atrim=0:{seg},afade=t=in:d=0.4,afade=t=out:st={seg - 1.2}:d=1.2,volume=0.8[a]"
    )
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error",
           "-loop", "1", "-t", str(seg), "-i", str(fondo),
           "-loop", "1", "-t", str(seg), "-i", str(estatica),
           "-loop", "1", "-t", str(seg), "-i", str(titulo),
           "-loop", "1", "-t", str(seg), "-i", str(dato),
           "-i", str(BASE / "assets" / "musica.mp3"),
           "-filter_complex", filtro, "-map", "[v]", "-map", "[a]",
           "-t", str(seg), "-r", str(fps),
           "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(salida)]
    subprocess.run(cmd, check=True)


def render(ruta_json):
    ruta = Path(ruta_json)
    d = json.loads(ruta.read_text(encoding="utf-8"))
    # compatibilidad con historias del diseño anterior
    if not d.get("dato") and d.get("datos"):
        d["dato"] = str(d["datos"][0][1])
    foto = elegir_fondo(d)
    fondo = capa_fondo(d, foto)
    estatica = capa_estatica(d)
    c_titulo, c_dato, esc = capas_texto(d)

    final = fondo.convert("RGBA")
    for c in (estatica, c_titulo, c_dato):
        final = Image.alpha_composite(final, c)
    final.convert("RGB").save(ruta.with_suffix(".jpg"), "JPEG", quality=90)

    tmps = []
    for nombre, im in (("fondo", fondo), ("est", estatica), ("tit", c_titulo), ("dat", c_dato)):
        p = ruta.with_name(f"{ruta.stem}_{nombre}.tmp.png")
        im.save(p)
        tmps.append(p)
    try:
        hacer_video(*tmps, ruta.with_suffix(".mp4"))
    finally:
        for p in tmps:
            p.unlink(missing_ok=True)
    print(ruta.with_suffix(".jpg"), ruta.with_suffix(".mp4"), "escala", round(esc, 2), "fondo", foto.name if foto else "grafico")


if __name__ == "__main__":
    for r in sys.argv[1:]:
        render(r)
