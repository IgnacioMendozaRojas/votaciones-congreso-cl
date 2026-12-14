"""Descarga fuentes externas listadas en config/fuentes_externas.yaml.

Se ejecuta en GitHub Actions (workflow fuentes_externas.yml), que tiene salida abierta a internet.
Guarda cada archivo en data/externo/raw/<paquete>/<archivo> y deja un registro en
data/externo/descargas_log.csv (url, estado HTTP, bytes, sha256, fecha). Nunca reemplaza una fuente
por otra: si falla, queda anotado.

Solo descarga de los dominios en `dominios_permitidos` (también al seguir redirecciones).
Si una URL falla, queda anotada y se sigue con las demás.

Uso: python scripts/descargar_fuentes.py [--paquete K] [--id id1,id2]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from urllib.parse import urljoin, urlparse

import requests
import yaml

RAIZ = Path(__file__).resolve().parents[1]
MANIFIESTO = RAIZ / "config" / "fuentes_externas.yaml"
DESTINO = RAIZ / "data" / "externo" / "raw"
LOG = RAIZ / "data" / "externo" / "descargas_log.csv"
MAX_BYTES = 45 * 1024 * 1024
UA = {"User-Agent": "Mozilla/5.0 (votaciones-congreso-cl; datos abiertos; +https://github.com/IgnacioMendozaRojas/votaciones-congreso-cl)"}


DOMINIOS: set[str] = set()


def permitido(url: str) -> bool:
    return (urlparse(url).hostname or "") in DOMINIOS


def get_seguro(url: str) -> requests.Response:
    """GET que sigue redirecciones solo dentro de los dominios permitidos."""
    for _ in range(5):
        if not permitido(url):
            raise ValueError(f"dominio no permitido: {urlparse(url).hostname}")
        r = requests.get(url, headers=UA, timeout=90, stream=True, allow_redirects=False)
        if r.is_redirect or r.status_code in (301, 302, 303, 307, 308):
            url = urljoin(url, r.headers.get("Location", ""))
            continue
        return r
    raise ValueError("demasiadas redirecciones")


def descargar(f: dict) -> dict:
    dest = DESTINO / f["paquete"] / f["archivo"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    fila = {"id": f["id"], "paquete": f["paquete"], "url": f["url"], "archivo": str(dest.relative_to(RAIZ)),
            "estado": "", "bytes": 0, "sha256": "", "fecha_descarga": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "nota": ""}
    for intento in range(3):
        try:
            r = get_seguro(f["url"])
            fila["estado"] = r.status_code
            if r.status_code != 200:
                fila["nota"] = f"HTTP {r.status_code}"
                time.sleep(30 if r.status_code == 429 else 2)
                continue
            data = b""
            for chunk in r.iter_content(1 << 16):
                data += chunk
                if len(data) > MAX_BYTES:
                    fila["nota"] = "más de 45 MB: no se guardó"
                    return fila
            if f.get("min_bytes") and len(data) < f["min_bytes"]:
                fila["nota"] = f"respuesta muy corta ({len(data)} bytes)"
                dest.with_suffix(dest.suffix + ".corto").write_bytes(data)
                return fila
            dest.write_bytes(data)
            fila.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), nota="ok")
            return fila
        except ValueError as e:
            fila["estado"] = "bloqueado"
            fila["nota"] = str(e)
            return fila
        except Exception as e:  # noqa: BLE001
            fila["estado"] = "error"
            fila["nota"] = type(e).__name__ + ": " + str(e)[:150]
            time.sleep(3)
    return fila


def descubrir(f: dict) -> list[dict]:
    """Para entradas con `descubrir` (regex): baja la página índice y devuelve una entrada por cada enlace
    que calce con el patrón, solo dentro de los dominios permitidos."""
    import re
    try:
        r = get_seguro(f["url"])
        html = r.content.decode("utf-8", errors="ignore") if r.status_code == 200 else ""
    except Exception:  # noqa: BLE001
        html = ""
    enlaces = []
    for h in re.findall(r'href=["\']([^"\']+)["\']', html):
        u = urljoin(f["url"], h)
        if re.search(f["descubrir"], u, re.I) and permitido(u) and u not in enlaces:
            enlaces.append(u)
    out = []
    for u in enlaces[: f.get("max", 100)]:
        nombre = re.sub(r"[^\w.\-]+", "_", u.rsplit("/", 1)[-1])[:120]
        out.append({"id": f"{f['id']}:{nombre}", "paquete": f["paquete"], "url": u, "archivo": nombre,
                    "min_bytes": f.get("min_bytes_hijos", 1000)})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paquete", default="")
    ap.add_argument("--id", default="")
    ap.add_argument("--todo", action="store_true", help="volver a bajar también lo que ya está ok")
    a = ap.parse_args()
    cfg = yaml.safe_load(MANIFIESTO.read_text(encoding="utf-8"))
    DOMINIOS.update(cfg["dominios_permitidos"])
    a.paquete, a.id = a.paquete.strip(), a.id.strip()
    base = cfg["fuentes"]
    if a.paquete:  # se filtra antes de descubrir enlaces, para no consultar páginas que no se pidieron
        quiere = set(a.paquete.split(","))
        base = [f for f in base if f["paquete"] in quiere]
    fuentes = []
    for f in base:
        fuentes.extend(descubrir(f) if f.get("descubrir") else [f])
    if a.id:
        ids = set(a.id.split(","))
        fuentes = [f for f in fuentes if f["id"] in ids]
    previas = []
    if LOG.exists():
        with LOG.open(encoding="utf-8") as fh:
            previas = list(csv.DictReader(fh))
    if not a.todo:  # por defecto solo baja lo nuevo o lo que falló antes
        ya_ok = {r["id"] for r in previas if r["nota"] == "ok"}
        fuentes = [f for f in fuentes if f["id"] not in ya_ok]
    previas = [r for r in previas if r["id"] not in {f["id"] for f in fuentes}]
    filas = []
    for f in fuentes:
        fila = descargar(f)
        print(f"{fila['id']:<40} {fila['estado']!s:<6} {fila['bytes']:>10}  {fila['nota']}")
        filas.append(fila)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    campos = ["id", "paquete", "url", "archivo", "estado", "bytes", "sha256", "fecha_descarga", "nota"]
    with LOG.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        for r in sorted(previas + filas, key=lambda r: (r["paquete"], r["id"])):
            w.writerow({k: r.get(k, "") for k in campos})
    return 0


if __name__ == "__main__":
    sys.exit(main())
