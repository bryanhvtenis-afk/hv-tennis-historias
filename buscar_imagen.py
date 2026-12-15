"""Busca fotos con licencia libre en Openverse y descarga candidatas para revisar.

Uso: python buscar_imagen.py "tennis stadium melbourne" [cantidad]

Solo trae licencias que permiten uso comercial y modificación:
  cc0 y pdm (dominio público, sin crédito obligatorio) y by (CC BY, con crédito).
Las candidatas se guardan en historias/_candidatas/ (no se suben a GitHub).
Imprime, por cada una: número, archivo, crédito listo para usar y la página de origen.
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).parent
DESTINO = BASE / "historias" / "_candidatas"
UA = {"User-Agent": "hv-tennis-historias/1.0"}


def pedir(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    consulta = sys.argv[1]
    cantidad = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    q = urllib.parse.urlencode({"q": consulta, "license": "cc0,pdm,by", "page_size": 20})
    datos = json.loads(pedir("https://api.openverse.org/v1/images/?" + q))
    DESTINO.mkdir(parents=True, exist_ok=True)
    n = 0
    for r in datos.get("results", []):
        if (r.get("width") or 0) < 900:
            continue
        try:
            contenido = pedir(r["url"])
        except Exception:
            continue
        n += 1
        archivo = DESTINO / f"{n}.jpg"
        archivo.write_bytes(contenido)
        lic = r["license"].upper()
        if lic in ("CC0", "PDM"):
            credito = f"{r.get('creator') or 'Autor desconocido'} · dominio público"
        else:
            credito = f"{r.get('creator') or 'Autor desconocido'} · CC BY {r.get('license_version', '')}".strip()
        print(json.dumps({"n": n, "archivo": str(archivo.relative_to(BASE)).replace("\\", "/"),
                          "credito": credito, "titulo": r.get("title"),
                          "origen": r.get("foreign_landing_url")}, ensure_ascii=False))
        if n >= cantidad:
            break
    if n == 0:
        print("SIN_RESULTADOS")


if __name__ == "__main__":
    main()
