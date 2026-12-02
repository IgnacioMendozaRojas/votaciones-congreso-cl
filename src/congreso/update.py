"""Actualización incremental de datos. Pensado para correr una vez al día (GitHub Actions).

Uso:
    python -m congreso.update                 # año actual (y el anterior si estamos en enero)
    python -m congreso.update --anno 2025     # backfill de un año completo
    python -m congreso.update --max-detalles 50
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging

import pandas as pd

from . import parse, store
from .api import CamaraAPI

log = logging.getLogger("congreso.update")


def run(annos: list[int], max_detalles: int | None = None, refrescar_dias: int = 10,
        data=store.DATA, api: CamaraAPI | None = None) -> dict:
    api = api or CamaraAPI()
    resumen = {"votaciones_nuevas": 0, "detalles": 0, "proyectos": 0}

    # 1) Diputados y militancias (barato; se refresca siempre)
    dips, mils = parse.diputados(api.diputados_periodo_actual())
    store.upsert("diputados", dips, data)
    store.upsert("militancias", mils, data)

    # 2) Cabeceras de votaciones
    antes = set(store.read("votaciones", data).get("votacion_id", pd.Series(dtype=int)))
    for anno in annos:
        rows = parse.votaciones(api.votaciones_anno(anno))
        log.info("%s: %s votaciones en la API", anno, len(rows))
        store.upsert("votaciones", rows, data)
    vot = store.read("votaciones", data)
    resumen["votaciones_nuevas"] = len(set(vot["votacion_id"]) - antes)

    # 3) Detalle (voto a voto) de lo que aún no tenemos
    vot["anno"] = pd.to_datetime(vot["fecha"]).dt.year
    pendientes = vot[vot["anno"].isin(annos) & ~vot["votacion_id"].isin(store.votos_ids(data))]
    pendientes = pendientes.sort_values("votacion_id", ascending=False)
    if max_detalles:
        pendientes = pendientes.head(max_detalles)
    buffer: dict[int, list[dict]] = {}
    for i, (vid, anno) in enumerate(zip(pendientes["votacion_id"], pendientes["anno"]), 1):
        try:
            _, votos = parse.votacion_detalle(api.votacion_detalle(int(vid)))
        except Exception as e:  # una votación rota no debe botar el job
            log.error("Detalle %s falló: %s", vid, e)
            continue
        buffer.setdefault(int(anno), []).extend(votos)
        resumen["detalles"] += 1
        if i % 100 == 0:  # guardar de a poco por si el job se corta
            for a, rows in buffer.items():
                store.append_votos(rows, a, data)
            buffer.clear()
            log.info("%s/%s detalles", i, len(pendientes))
    for a, rows in buffer.items():
        store.append_votos(rows, a, data)

    # 4) Proyectos: nuevos boletines + los votados recientemente (su estado cambia)
    proys = store.read("proyectos", data)
    conocidos = set(proys["boletin"]) if not proys.empty else set()
    recientes = vot[pd.to_datetime(vot["fecha"]) >= pd.Timestamp.now() - pd.Timedelta(days=refrescar_dias)]
    objetivo = (set(vot["boletin"].dropna()) - conocidos) | set(recientes["boletin"].dropna())
    filas_p, filas_vp = [], []
    for b in sorted(objetivo):
        try:
            p = parse.proyecto(api.proyecto(b))
            if p:
                filas_p.append(p)
            filas_vp.extend(parse.votaciones_proyecto(api.votaciones_proyecto(b)))
        except Exception as e:
            log.error("Proyecto %s falló: %s", b, e)
    store.upsert("proyectos", filas_p, data)
    vp_cols = ["votacion_id", "boletin", "articulo", "tipo_votacion_proyecto",
               "tramite_constitucional", "tramite_reglamentario"]
    if filas_vp:
        store.upsert("votaciones_proyecto", pd.DataFrame(filas_vp).reindex(columns=vp_cols), data)
    resumen["proyectos"] = len(filas_p)
    return resumen


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--anno", type=int, action="append", help="Año(s) a descargar")
    ap.add_argument("--max-detalles", type=int, default=None)
    a = ap.parse_args()
    hoy = dt.date.today()
    annos = a.anno or ([hoy.year - 1, hoy.year] if hoy.month == 1 else [hoy.year])
    print(run(annos, a.max_detalles))


if __name__ == "__main__":
    main()
