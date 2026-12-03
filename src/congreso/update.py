"""Actualización incremental de datos. Pensado para correr una vez al día (GitHub Actions).

Uso:
    python -m congreso.update                       # año actual, todas las fuentes estables
    python -m congreso.update --anno 2026           # backfill de un año completo
    python -m congreso.update --fuentes votaciones,asistencia
    python -m congreso.update --fuentes gastos --meses 3

Fuentes:
    votaciones  votaciones de Sala + voto a voto + proyectos + autores (API, estable)
    asistencia  sesiones de Sala y asistencia por diputado (API, estable)
    perfiles    distrito, región, bancada y pacto (fijo en data/perfiles.csv; solo nuevos)
    senado      votaciones y estado de tramitación en el Senado (EXPERIMENTAL)
    gastos      gastos operacionales mensuales (sitio web, EXPERIMENTAL)

Una fuente que falla se registra y no detiene a las demás.
"""
from __future__ import annotations

import argparse
import datetime as dt
import logging

import pandas as pd

from . import camara_web, parse, store
from .api import CamaraAPI, SitioBloqueado
from .senado import SenadoAPI

log = logging.getLogger("congreso.update")
ESTABLES = ["votaciones", "asistencia", "perfiles"]
TODAS = ESTABLES + ["senado", "gastos"]


# ----------------------------------------------------------------------- votaciones
def _votaciones(api, annos, data, max_detalles, refrescar_dias, res):
    dips, mils = parse.diputados(api.diputados_periodo_actual())
    store.upsert("diputados", dips, data)
    store.upsert("militancias", mils, data)

    antes = set(store.read("votaciones", data).get("votacion_id", pd.Series(dtype=int)))
    for anno in annos:
        rows = parse.votaciones(api.votaciones_anno(anno))
        log.info("%s: %s votaciones en la API", anno, len(rows))
        store.upsert("votaciones", rows, data)
    vot = store.read("votaciones", data)
    res["votaciones_nuevas"] = len(set(vot["votacion_id"]) - antes)

    vot["anno"] = pd.to_datetime(vot["fecha"]).dt.year
    pend = vot[vot["anno"].isin(annos) & ~vot["votacion_id"].isin(store.votos_ids(data))]
    pend = pend.sort_values("votacion_id", ascending=False)
    if max_detalles:
        pend = pend.head(max_detalles)
    buf: dict[int, list[dict]] = {}
    for i, (vid, anno) in enumerate(zip(pend["votacion_id"], pend["anno"]), 1):
        try:
            _, votos = parse.votacion_detalle(api.votacion_detalle(int(vid)))
        except Exception as e:
            log.error("Detalle %s falló: %s", vid, e)
            continue
        buf.setdefault(int(anno), []).extend(votos)
        res["detalles"] += 1
        if i % 100 == 0:
            for a, rows in buf.items():
                store.append_votos(rows, a, data)
            buf.clear()
    for a, rows in buf.items():
        store.append_votos(rows, a, data)

    proys = store.read("proyectos", data)
    conocidos = set(proys["boletin"]) if not proys.empty else set()
    recientes = vot[pd.to_datetime(vot["fecha"]) >= pd.Timestamp.now() - pd.Timedelta(days=refrescar_dias)]
    objetivo = (set(vot["boletin"].dropna()) - conocidos) | set(recientes["boletin"].dropna())
    fp, fvp, fa = [], [], []
    for b in sorted(objetivo):
        try:
            xml = api.proyecto(b)
            p = parse.proyecto(xml)
            if p:
                fp.append(p)
            fa.extend(parse.proyecto_autores(xml))
            fvp.extend(parse.votaciones_proyecto(api.votaciones_proyecto(b)))
        except Exception as e:
            log.error("Proyecto %s falló: %s", b, e)
    store.upsert("proyectos", fp, data)
    store.upsert("autores", fa, data)
    cols = ["votacion_id", "boletin", "articulo", "tipo_votacion_proyecto",
            "tramite_constitucional", "tramite_reglamentario"]
    if fvp:
        store.upsert("votaciones_proyecto", pd.DataFrame(fvp).reindex(columns=cols), data)
    res["proyectos"] = len(fp)
    return objetivo


# ----------------------------------------------------------------------- asistencia
def _asistencia(api, annos, data, res):
    for anno in annos:
        store.upsert("sesiones", parse.sesiones(api.sesiones_anno(anno)), data)
    ses = store.read("sesiones", data)
    if ses.empty:
        return
    ya = set(store.read_anual("asistencia", data).get("sesion_id", pd.Series(dtype=int)))
    ses["anno"] = pd.to_datetime(ses["inicio"]).dt.year
    pend = ses[ses["anno"].isin(annos) & ~ses["sesion_id"].isin(ya)
               & ses["estado"].fillna("").str.contains("Celebrada", case=False)]
    for sid, anno in zip(pend["sesion_id"], pend["anno"]):
        try:
            store.append_anual("asistencia", parse.asistencia(api.sesion_asistencia(int(sid))),
                               int(anno), ["sesion_id", "diputado_id"], data)
            res["sesiones"] += 1
        except Exception as e:
            log.error("Asistencia sesión %s falló: %s", sid, e)


# ----------------------------------------------------------------------- perfiles
def _perfiles(api, data, res, forzar=False):
    dips = store.read("diputados", data)
    perf = store.read("perfiles", data)
    hechos = set(perf["diputado_id"]) if not perf.empty else set()
    # data/perfiles.csv se cargó una vez a mano (camara.cl bloquea a GitHub) y queda fijo:
    # solo se buscan diputados nuevos (reemplazos), nunca se re-descargan los existentes.
    ids = dips["diputado_id"] if forzar else dips.loc[~dips["diputado_id"].isin(hechos), "diputado_id"]
    filas = []
    for did in ids:
        try:
            filas.append(camara_web.perfil(api, int(did)))
        except SitioBloqueado as e:
            log.error("Perfiles: %s", e)
            res["errores"].append(f"perfiles: {e}")
            break
        except Exception as e:
            log.error("Perfil %s falló: %s", did, e)
    store.upsert("perfiles", filas, data)
    res["perfiles"] = len(filas)


# ----------------------------------------------------------------------- senado
def _senado(api, data, boletines, res):
    sen = SenadoAPI(api)
    try:
        store.upsert("senadores", sen.senadores(), data)
    except Exception as e:  # sin la lista igual se pueden bajar votaciones (los nombres vienen en cada voto)
        log.error("Senado: lista de senadores falló: %s", e)
    for b in sorted(boletines):
        try:
            store.upsert("senado_tramitacion", [sen.tramitacion(b)], data)
            cab, votos = sen.votaciones(b)
            store.upsert("senado_votaciones", cab, data)
            store.upsert("senado_votos", votos, data)
            res["senado_boletines"] += 1
        except SitioBloqueado as e:
            log.error("Senado: %s", e)
            res["errores"].append(f"senado: {e}")
            return
        except Exception as e:
            log.error("Senado %s falló: %s", b, e)


# ----------------------------------------------------------------------- gastos
def _gastos(api, data, meses, res):
    hoy = pd.Timestamp.today()
    periodos = [(hoy - pd.DateOffset(months=k)) for k in range(2, 2 + meses)]  # desfase de publicación
    g = store.read("gastos", data)
    hechos = set(zip(g["diputado_id"], g["anno"], g["mes"])) if not g.empty else set()
    for did in store.read("diputados", data)["diputado_id"]:
        for p in periodos:
            if (did, p.year, p.month) in hechos:
                continue
            try:
                store.upsert("gastos", camara_web.gastos_mes(api, int(did), p.year, p.month), data)
                res["gastos_meses"] += 1
            except SitioBloqueado as e:
                log.error("Gastos: %s", e)
                res["errores"].append(f"gastos: {e}")
                return
            except Exception as e:
                log.error("Gastos %s %s-%s falló: %s", did, p.year, p.month, e)


def run(annos: list[int], max_detalles: int | None = None, refrescar_dias: int = 10,
        data=store.DATA, api: CamaraAPI | None = None, fuentes: list[str] | None = None,
        meses_gastos: int = 2) -> dict:
    api = api or CamaraAPI()
    fuentes = fuentes or ["votaciones"]
    res = {"votaciones_nuevas": 0, "detalles": 0, "proyectos": 0, "sesiones": 0,
           "perfiles": 0, "senado_boletines": 0, "gastos_meses": 0, "errores": []}
    tocados: set[str] = set()
    pasos = [
        ("votaciones", lambda: tocados.update(_votaciones(api, annos, data, max_detalles, refrescar_dias, res))),
        ("asistencia", lambda: _asistencia(api, annos, data, res)),
        ("perfiles", lambda: _perfiles(api, data, res)),
        ("senado", lambda: _senado(api, data, tocados, res)),
        ("gastos", lambda: _gastos(api, data, meses_gastos, res)),
    ]
    for nombre, paso in pasos:
        if nombre not in fuentes:
            continue
        try:
            paso()
        except Exception as e:  # una fuente rota no bota el job
            log.exception("Fuente %s falló", nombre)
            res["errores"].append(f"{nombre}: {e}")
    return res


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--anno", type=int, action="append", help="Año(s) a descargar")
    ap.add_argument("--max-detalles", type=int, default=None)
    ap.add_argument("--fuentes", default=",".join(ESTABLES), help=f"Separadas por coma. Opciones: {TODAS}")
    ap.add_argument("--meses", type=int, default=2, help="Meses de gastos a intentar")
    a = ap.parse_args()
    hoy = dt.date.today()
    annos = a.anno or ([hoy.year - 1, hoy.year] if hoy.month == 1 else [hoy.year])
    fuentes = TODAS if a.fuentes == "todas" else a.fuentes.split(",")
    print(run(annos, a.max_detalles, fuentes=fuentes, meses_gastos=a.meses))


if __name__ == "__main__":
    main()
