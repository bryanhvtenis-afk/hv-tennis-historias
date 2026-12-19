"""Descarga la foto oficial con licencia libre de un tenista desde Wikidata/Wikimedia Commons.

Uso: python foto_jugador.py "Andrés Andrade"

Busca en Wikidata a la persona cuya descripción diga que es tenista, toma su foto
principal (P18) y, si hay pocas, otras fotos de su categoría en Commons.
Solo acepta licencias libres que permiten uso comercial y modificación:
dominio público, CC0, CC BY y CC BY-SA (siempre con crédito).
Guarda las fotos en historias/_candidatas/ e imprime una línea JSON por foto con
archivo, credito y nombre. Si no hay foto válida imprime SIN_FOTO.
"""
import html
import unicodedata
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).parent
DESTINO = BASE / "historias" / "_candidatas"
UA = "hv-tennis-historias/1.0 (github.com/bryanhvtenis-afk/hv-tennis-historias)"
LIC_OK = ("cc0", "public domain", "pd", "cc by", "cc-by")
LIC_NO = ("nc", "nd")


def bajar(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        return urllib.request.urlopen(req, timeout=40).read()
    except Exception:
        return subprocess.run(["curl", "-sL", "-A", UA, url], capture_output=True, check=True).stdout


def api(url, **params):
    import time
    for intento in range(4):
        datos = bajar(url + "?" + urllib.parse.urlencode(params))
        try:
            return json.loads(datos)
        except ValueError:
            time.sleep(3 * (intento + 1))
    raise RuntimeError("Wikimedia no respondió: " + url)


def buscar_entidad(nombre):
    for lang in ("es", "en"):
        r = api("https://www.wikidata.org/w/api.php", action="wbsearchentities", search=nombre,
                language=lang, uselang="en", format="json", limit=8)
        for e in r.get("search", []):
            if "tennis" in (e.get("description") or "").lower():
                return e["id"], e.get("label")
    return None, None


def info_archivo(titulo):
    r = api("https://commons.wikimedia.org/w/api.php", action="query", titles="File:" + titulo,
            prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1600, format="json")
    pag = next(iter(r["query"]["pages"].values()))
    if "imageinfo" not in pag:
        return None
    ii = pag["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    lic = meta.get("LicenseShortName", {}).get("value", "")
    autor = re.sub("<[^>]+>", "", html.unescape(meta.get("Artist", {}).get("value", ""))).strip()
    autor = re.sub(r"\s+", " ", autor)[:40] or "Autor desconocido"
    l = lic.lower()
    if not any(k in l for k in LIC_OK) or any(re.search(rf"\b{k}\b", l) for k in LIC_NO):
        return None
    return {"url": ii.get("thumburl") or ii["url"], "credito": f"{autor} · {lic} · Wikimedia",
            "ancho": ii.get("width", 0)}


def fotos_categoria(entidad, limite=4):
    ent = api("https://www.wikidata.org/wiki/Special:EntityData/" + entidad + ".json")["entities"][entidad]
    claims = ent.get("claims", {})
    titulos = [c["mainsnak"]["datavalue"]["value"] for c in claims.get("P18", []) if "datavalue" in c["mainsnak"]]
    cat = [c["mainsnak"]["datavalue"]["value"] for c in claims.get("P373", []) if "datavalue" in c["mainsnak"]]
    if cat and len(titulos) < limite:
        r = api("https://commons.wikimedia.org/w/api.php", action="query", list="categorymembers",
                cmtitle="Category:" + cat[0], cmtype="file", cmlimit=20, format="json")
        for m in r.get("query", {}).get("categorymembers", []):
            t = m["title"].split(":", 1)[1]
            if t.lower().endswith((".jpg", ".jpeg", ".png")) and t not in titulos:
                titulos.append(t)
    return titulos[: limite + 4]


def en_biblioteca(nombre):
    """Busca primero en assets/jugadores/index.json (fotos ya revisadas, sin internet)."""
    indice = BASE / "assets" / "jugadores" / "index.json"
    if not indice.exists():
        return None
    q = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower().strip()
    for j in json.loads(indice.read_text(encoding="utf-8")):
        if q == j["clave"] or (len(q.split()) > 1 and (q in j["clave"] or j["clave"] in q)):
            return j
    return None


def main():
    nombre = sys.argv[1]
    j = en_biblioteca(nombre)
    if j:
        print(json.dumps({"archivo": j["archivo"], "credito": j["credito"], "nombre": j["nombre"],
                          "pais": j["pais"], "origen": "biblioteca"}, ensure_ascii=False))
        return
    try:
        entidad, etiqueta = buscar_entidad(nombre)
    except Exception:
        entidad = None
    if not entidad:
        print("SIN_FOTO")
        return
    DESTINO.mkdir(parents=True, exist_ok=True)
    plano = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", plano.lower()).strip("-")
    n = 0
    for t in fotos_categoria(entidad):
        info = info_archivo(t)
        if not info or info["ancho"] < 600:
            continue
        n += 1
        archivo = DESTINO / f"{slug}-{n}.jpg"
        archivo.write_bytes(bajar(info["url"]))
        print(json.dumps({"archivo": str(archivo.relative_to(BASE)).replace("\\", "/"),
                          "credito": info["credito"], "nombre": etiqueta, "wikidata": entidad,
                          "commons": t}, ensure_ascii=False))
        if n >= (int(sys.argv[2]) if len(sys.argv) > 2 else 4):
            break
    if n == 0:
        print("SIN_FOTO")


if __name__ == "__main__":
    main()
