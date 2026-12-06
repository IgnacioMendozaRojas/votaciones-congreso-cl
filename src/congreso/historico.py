"""Análisis histórico de la Cámara (2002 → hoy), comparable entre periodos legislativos.

Fase 1: listado anual de votaciones (cabeceras, sin el voto de cada diputado).

    python -m congreso.historico listados --desde 2002 --hasta 2026   # descarga (GitHub Actions)
    python -m congreso.historico metricas                             # calcula y guarda

Reglas (ver claude/brief-analisis-historico.md en el proyecto):
- La unidad es el periodo legislativo (11 de marzo → 10 de marzo, 4 años). Nunca años calendario.
- Ventana principal: primer año de cada periodo, 11-mar al 2-dic. También cada año legislativo
  (anno_1..anno_4) y el periodo completo (solo periodos cerrados).
- Porcentajes y tasas, no conteos de personas (120 vs 155 diputados).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import logging
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from . import parse, store

log = logging.getLogger(__name__)
HIST = store.DATA / "historico"
CRUDO = Path(__file__).resolve().parents[2] / "crudo"  # fuera de git (.gitignore); va a Releases

# ------------------------------------------------------------------ periodos
# El gobierno es contexto, no protagonista. Escaños del oficialismo: fase 3 (pactos por elección).
PERIODOS = [
    {"periodo": "2002–2006", "inicio": "2002-03-11", "sistema": "binominal", "diputados": 120,
     "gobierno": "Lagos (2000–2006)", "nota": "El gobierno empezó dos años antes que el periodo"},
    {"periodo": "2006–2010", "inicio": "2006-03-11", "sistema": "binominal", "diputados": 120, "gobierno": "Bachelet I"},
    {"periodo": "2010–2014", "inicio": "2010-03-11", "sistema": "binominal", "diputados": 120, "gobierno": "Piñera I"},
    {"periodo": "2014–2018", "inicio": "2014-03-11", "sistema": "binominal", "diputados": 120, "gobierno": "Bachelet II"},
    {"periodo": "2018–2022", "inicio": "2018-03-11", "sistema": "proporcional", "diputados": 155, "gobierno": "Piñera II"},
    {"periodo": "2022–2026", "inicio": "2022-03-11", "sistema": "proporcional", "diputados": 155, "gobierno": "Boric"},
    {"periodo": "2026–2030", "inicio": "2026-03-11", "sistema": "proporcional", "diputados": 155, "gobierno": "Kast"},
]
CORTE_VENTANA = (12, 2)  # 2 de diciembre: igual para todos los periodos


def tabla_periodos(hoy: dt.date | None = None) -> pd.DataFrame:
    hoy = hoy or dt.date.today()
    p = pd.DataFrame(PERIODOS)
    p["inicio"] = pd.to_datetime(p["inicio"])
    p["fin"] = p["inicio"] + pd.DateOffset(years=4) - pd.Timedelta(days=1)
    p["cerrado"] = p["fin"].dt.date < hoy
    return p


def asignar_periodo(fechas: pd.Series) -> pd.DataFrame:
    """Periodo legislativo, año legislativo (1–4) y si cae en la ventana de primer año."""
    p = tabla_periodos()
    f = pd.to_datetime(fechas)
    out = pd.DataFrame(index=fechas.index)
    out["periodo_legislativo"] = None
    for _, r in p.iterrows():
        m = (f >= r["inicio"]) & (f <= r["fin"] + pd.Timedelta(hours=23, minutes=59))
        out.loc[m, "periodo_legislativo"] = r["periodo"]
        out.loc[m, "sistema"] = r["sistema"]
        out.loc[m, "diputados_en_ejercicio"] = r["diputados"]
        out.loc[m, "anno_legislativo"] = ((f[m] - r["inicio"]).dt.days // 365.25 + 1).clip(upper=4)
        corte = pd.Timestamp(r["inicio"].year, *CORTE_VENTANA) + pd.Timedelta(hours=23, minutes=59)
        out.loc[m, "ventana_primer_anno"] = f[m] <= corte
    out["ventana_primer_anno"] = out["ventana_primer_anno"].fillna(False).astype(bool)
    return out


# ------------------------------------------------------------------ normalización
def tipo_norm(tipo) -> str:
    t = str(tipo or "").lower()
    if "proyecto de ley" in t:
        return "Proyecto de ley"
    if "resoluci" in t or "acuerdo" in t:  # "Proyecto de Acuerdo" se llama "de Resolución" desde 2014
        return "Resolución o acuerdo"
    return "Otras"


def quorum_norm(q) -> str:
    s = str(q or "").lower()
    if not s or "simple" in s:
        return "Simple"
    if "reforma" in s or s.strip() in ("2/3", "3/5", "4/7"):
        return "Reforma constitucional"
    if "orgánica" in s or "organica" in s:
        return "Orgánico constitucional"
    if "calificado" in s:
        return "Calificado"
    return "Otro especial"  # 2/5 (comisiones investigadoras), 1/3, etc.


def regla_simple(si, no, ab, regla: str) -> str:
    if regla == "si>no+abst":
        return "Aprobado" if si > no + ab else "Rechazado"
    return "Aprobado" if si > no else "Rechazado"


def fraccion(q: str, fecha: pd.Timestamp) -> float | None:
    """Fracción de los diputados en ejercicio que exige un quórum especial (para recalcular 2002–2004)."""
    s = str(q or "").lower()
    m = re.search(r"(\d)\s*/\s*(\d)", s)
    if m:
        return int(m.group(1)) / int(m.group(2))
    if "orgánica" in s or "organica" in s:
        return 4 / 7  # hasta la reforma de 2022, que no afecta a 2002–2004
    if "calificado" in s:
        return 0.5  # mayoría absoluta de los en ejercicio
    if "en ejercicio" in s:
        return 2 / 5
    return None


def tratar(v: pd.DataFrame, regla: str = "si>no+abst") -> pd.DataFrame:
    """Columnas comparables entre años. `resultado` = el de la API cuando es confiable;
    recalculado desde los totales cuando no (2002–2004: la API marca 'Unánime'/'Sin resultado')."""
    v = v.copy()
    v["fecha"] = pd.to_datetime(v["fecha"])
    v = v.join(asignar_periodo(v["fecha"]))
    v["tipo_norm"] = v["tipo"].map(tipo_norm)
    v["quorum_tipo"] = v["quorum"].map(quorum_norm)
    v["resultado_api"] = v["resultado"]
    si, no, ab = (v[c].fillna(0).astype(int) for c in ["total_si", "total_no", "total_abstencion"])

    calc = []
    for i, r in v.iterrows():
        if r["quorum_tipo"] == "Simple":
            calc.append(regla_simple(si[i], no[i], ab[i], regla))
        else:
            fr = fraccion(r["quorum"], r["fecha"])
            n = r["diputados_en_ejercicio"]
            calc.append(None if fr is None or pd.isna(n) else
                        ("Aprobado" if si[i] >= math.ceil(fr * n) else "Rechazado"))
    v["resultado_calc"] = calc
    api_ok = v["resultado_api"].isin(["Aprobado", "Rechazado", "Empate", "Sin Quórum"])
    v["resultado"] = v["resultado_api"].where(api_ok, v["resultado_calc"])
    v["resultado_fuente"] = np.where(api_ok, "api", "recalculado")
    # Votaron menos de 1/3 de los en ejercicio: no hubo quórum para adoptar acuerdos. La API lo
    # rotula a veces "Sin Quórum" y a veces "Rechazado" (138 casos 2004–2025, p. ej. 31 Sí / 0 No).
    # Se unifica como "Sin Quórum" para que sea comparable entre años.
    bajo = (si + no + ab) < np.ceil(v["diputados_en_ejercicio"] / 3)
    reetiq = bajo & ((v["resultado"].eq("Rechazado") & (si > no)) | v["resultado_fuente"].eq("recalculado"))
    v.loc[reetiq, "resultado"] = "Sin Quórum"
    v.loc[reetiq, "resultado_fuente"] = "reetiquetado (votó menos de 1/3)"
    v["aprobado"] = v["resultado"].eq("Aprobado")

    v["margen"] = (si - no).abs()
    v["empate"] = si.eq(no) & (si + no > 0)
    v["participacion"] = (si + no + ab) / v["diputados_en_ejercicio"]
    rech_mas_si = (si > no) & v["resultado"].eq("Rechazado")
    v["causa_rechazo_mas_si"] = np.where(
        ~rech_mas_si, None,
        np.where(v["quorum_tipo"].ne("Simple"), "Quórum especial",
                 np.where(si <= no + ab, "Abstención", "Revisar")))
    v["hora"] = v["fecha"].dt.hour
    v["madrugada"] = v["hora"] < 6
    return v


# ------------------------------------------------------------------ descarga
def descargar_listados(annos: list[int], api=None, dest: Path = HIST, crudo: Path = CRUDO) -> pd.DataFrame:
    from .api import CamaraAPI
    api = api or CamaraAPI()
    crudo.mkdir(parents=True, exist_ok=True)
    dest.mkdir(parents=True, exist_ok=True)
    filas, hashes = [], []
    for a in annos:
        xml = api.votaciones_anno(a)
        (crudo / f"listado_{a}.xml").write_bytes(xml)
        rows = parse.votaciones(xml)
        hashes.append({"recurso": f"retornarVotacionesXAnno?prmAnno={a}", "sha256": hashlib.sha256(xml).hexdigest(),
                       "bytes": len(xml), "filas": len(rows), "descargado": dt.datetime.utcnow().isoformat(timespec="seconds")})
        for r in rows:
            r["anno_api"] = a
        filas.extend(rows)
        log.info("Año %s: %s votaciones", a, len(rows))
    v = pd.DataFrame(filas).drop_duplicates("votacion_id").sort_values("fecha")
    old = _leer(dest / "votaciones.csv")
    if not old.empty:
        v = pd.concat([old[~old["anno_api"].isin(annos)], v]).sort_values("fecha")
    v.to_csv(dest / "votaciones.csv", index=False)
    h = pd.DataFrame(hashes)
    oldh = _leer(dest / "crudo_hashes.csv")
    if not oldh.empty:
        h = pd.concat([oldh[~oldh["recurso"].isin(h["recurso"])], h])
    h.to_csv(dest / "crudo_hashes.csv", index=False)
    return v


def descargar_nombres_top(v: pd.DataFrame, api=None, dest: Path = HIST, top: int = 5) -> pd.DataFrame:
    """Nombre de los `top` boletines más votados de cada año legislativo (para identificar el
    Presupuesto y rotular los proyectos que concentran votaciones). ~5 llamadas por año."""
    from .api import CamaraAPI
    api = api or CamaraAPI()
    t = v.dropna(subset=["boletin", "periodo_legislativo"])
    bols = (t.groupby(["periodo_legislativo", "anno_legislativo", "boletin"]).size()
              .groupby(level=[0, 1], group_keys=False).nlargest(top).reset_index()["boletin"].unique())
    old = _leer(dest / "proyectos_top.csv")
    hechos = set(old["boletin"]) if not old.empty else set()
    filas = []
    for b in bols:
        if b in hechos:
            continue
        try:
            p = parse.proyecto(api.proyecto(b))
            filas.append({k: p.get(k) for k in ["boletin", "nombre", "fecha_ingreso", "tipo_iniciativa"]})
        except Exception as e:  # un nombre faltante no detiene el resto
            log.error("Proyecto %s: %s", b, e)
    out = pd.concat([old, pd.DataFrame(filas)]) if not old.empty else pd.DataFrame(filas)
    out.to_csv(dest / "proyectos_top.csv", index=False)
    return out


def _leer(p: Path) -> pd.DataFrame:
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


# ------------------------------------------------------------------ métricas
DEF = {
    "votaciones": "Votaciones en Sala registradas en la ventana",
    "dias_con_votacion": "Días distintos con al menos una votación",
    "votaciones_por_dia": "Votaciones / días con votación",
    "pct_aprobadas": "% de votaciones con resultado Aprobado",
    "pct_aprobadas_proyecto_de_ley": "% aprobadas, solo votaciones de proyectos de ley",
    "pct_aprobadas_resolucion_o_acuerdo": "% aprobadas, solo proyectos de resolución o acuerdo",
    "pct_aprobadas_otras": "% aprobadas, otras votaciones (comisiones investigadoras, trámite, etc.)",
    "pct_renidas_1": "% de votaciones con |Sí − No| ≤ 1",
    "pct_renidas_5": "% de votaciones con |Sí − No| ≤ 5",
    "empates": "Votaciones con Sí = No (y al menos un voto)",
    "pct_empates_aprobados": "% de los empates que quedaron aprobados",
    "pct_sin_quorum": "% de votaciones con resultado 'Sin quórum' (no hubo asistencia suficiente)",
    "pct_rechazadas_mas_si": "% de votaciones rechazadas con más Sí que No",
    "rechazadas_mas_si_abstencion": "Rechazadas con más Sí que No: quórum simple, Sí ≤ No + abstenciones",
    "rechazadas_mas_si_quorum_especial": "Rechazadas con más Sí que No: no alcanzó un quórum especial",
    "rechazadas_mas_si_revisar": "Rechazadas con más Sí que No sin explicación en los datos (revisar a mano)",
    "pct_quorum_especial": "% de votaciones que exigían un quórum distinto del simple",
    "votaciones_madrugada": "Votaciones entre las 00:00 y las 05:59",
    "votaciones_madrugada_presupuesto": "De esas, cuántas eran de la Ley de Presupuestos",
    "participacion_media": "Promedio de (Sí + No + Abst.) / diputados del periodo (120 o 155)",
    "pct_con_boletin": "% de votaciones asociadas a un proyecto (boletín)",
    "pct_en_top5_proyectos": "% de las votaciones que se concentran en los 5 proyectos más votados",
    "pct_resultado_recalculado": "% de votaciones cuyo resultado no es el de la API (recalculado o reetiquetado)",
}


def ventanas(v: pd.DataFrame) -> dict[tuple[str, str], pd.DataFrame]:
    per = tabla_periodos().set_index("periodo")
    out = {}
    for p, g in v.dropna(subset=["periodo_legislativo"]).groupby("periodo_legislativo"):
        out[(p, "primer_anno")] = g[g["ventana_primer_anno"]]
        for k, gk in g.groupby("anno_legislativo"):
            out[(p, f"anno_{int(k)}")] = gk
        if per.loc[p, "cerrado"]:
            out[(p, "periodo_completo")] = g
    return out


def _pct(x) -> float:
    return float(np.round(100 * x, 1)) if pd.notna(x) else np.nan


def metricas_ventana(g: pd.DataFrame, presupuesto: set[str]) -> dict:
    n = len(g)
    if n == 0:
        return {}
    m = {"votaciones": n, "dias_con_votacion": g["fecha"].dt.date.nunique()}
    m["votaciones_por_dia"] = round(n / m["dias_con_votacion"], 1)
    m["pct_aprobadas"] = _pct(g["aprobado"].mean())
    for t, gt in g.groupby("tipo_norm"):
        key = "pct_aprobadas_" + re.sub(r"\W+", "_", t.lower().replace("ó", "o")).strip("_")
        m[key] = _pct(gt["aprobado"].mean())
    m["pct_renidas_1"] = _pct((g["margen"] <= 1).mean())
    m["pct_renidas_5"] = _pct((g["margen"] <= 5).mean())
    m["empates"] = int(g["empate"].sum())
    m["pct_empates_aprobados"] = _pct(g.loc[g["empate"], "aprobado"].mean()) if m["empates"] else np.nan
    m["pct_sin_quorum"] = _pct(g["resultado"].eq("Sin Quórum").mean())
    c = g["causa_rechazo_mas_si"]
    m["pct_rechazadas_mas_si"] = _pct(c.notna().mean())
    m["rechazadas_mas_si_abstencion"] = int(c.eq("Abstención").sum())
    m["rechazadas_mas_si_quorum_especial"] = int(c.eq("Quórum especial").sum())
    m["rechazadas_mas_si_revisar"] = int(c.eq("Revisar").sum())
    m["pct_quorum_especial"] = _pct(g["quorum_tipo"].ne("Simple").mean())
    m["votaciones_madrugada"] = int(g["madrugada"].sum())
    m["votaciones_madrugada_presupuesto"] = int((g["madrugada"] & g["boletin"].isin(presupuesto)).sum())
    m["participacion_media"] = _pct(g["participacion"].mean())
    m["pct_con_boletin"] = _pct(g["boletin"].notna().mean())
    top = g["boletin"].value_counts().head(5).index
    m["pct_en_top5_proyectos"] = _pct(g["boletin"].isin(top).mean())
    m["pct_resultado_recalculado"] = _pct(g["resultado_fuente"].ne("api").mean())
    return m


def boletines_presupuesto(dest: Path = HIST) -> set[str]:
    t = _leer(dest / "proyectos_top.csv")
    if t.empty:
        return set()
    return set(t.loc[t["nombre"].fillna("").str.contains(r"presupuesto", case=False), "boletin"])


def control_regla(v: pd.DataFrame) -> pd.DataFrame:
    """Concordancia de las dos reglas posibles de quórum simple con el resultado de la API,
    por año (solo donde la API es confiable). Decide cómo recalcular 2002–2004."""
    s = v[v["quorum_tipo"].eq("Simple") & v["resultado_api"].isin(["Aprobado", "Rechazado"])].copy()
    s["anno"] = s["fecha"].dt.year
    for regla in ["si>no+abst", "si>no"]:
        s[regla] = [regla_simple(a, b, c, regla) for a, b, c in
                    zip(s["total_si"].fillna(0), s["total_no"].fillna(0), s["total_abstencion"].fillna(0))]
        s[regla] = s[regla].eq(s["resultado_api"])
    return (s.groupby("anno").agg(votaciones=("votacion_id", "size"),
                                   concordancia_si_mayor_no_mas_abst=("si>no+abst", "mean"),
                                   concordancia_si_mayor_no=("si>no", "mean"))
            .round(4).reset_index())


def calcular(dest: Path = HIST) -> pd.DataFrame:
    raw = _leer(dest / "votaciones.csv")
    if raw.empty:
        raise SystemExit("Falta data/historico/votaciones.csv: corre primero `listados`.")
    raw["quorum_api"] = raw.get("quorum_api", raw["quorum"])
    raw["quorum"] = [parse.quorum_corregido(d, q) for d, q in zip(raw["descripcion"], raw["quorum_api"])]
    v0 = tratar(raw)
    ctrl = control_regla(v0)
    ctrl.to_csv(dest / "control_resultado.csv", index=False)
    # Regla de quórum simple para recalcular: la que mejor calza con la API en los años confiables
    ok = ctrl[ctrl["anno"].between(2005, 2009)]
    regla = "si>no+abst" if ok.empty or ok["concordancia_si_mayor_no_mas_abst"].mean() >= ok["concordancia_si_mayor_no"].mean() else "si>no"
    log.info("Regla de quórum simple para 2002–2004: %s", regla)
    v = tratar(raw, regla=regla)
    cols = ["votacion_id", "fecha", "descripcion", "boletin", "total_si", "total_no", "total_abstencion",
            "total_dispensado", "quorum", "quorum_api", "quorum_tipo", "tipo", "tipo_norm", "resultado_api",
            "resultado_calc", "resultado", "resultado_fuente", "periodo_legislativo", "sistema", "anno_legislativo",
            "ventana_primer_anno", "diputados_en_ejercicio", "participacion", "margen", "empate",
            "causa_rechazo_mas_si", "madrugada"]
    v[cols].to_csv(dest / "votaciones_tratadas.csv", index=False)
    # Casos raros para revisar a mano (control de calidad del brief)
    raros = v[v["causa_rechazo_mas_si"].eq("Revisar") | v["empate"]
              | v["resultado_fuente"].ne("api")]
    raros[cols].assign(motivo=np.select(
        [raros["causa_rechazo_mas_si"].eq("Revisar"), raros["empate"]],
        ["Rechazada con más Sí sin explicación", "Empate"], "Resultado recalculado o reetiquetado")
    ).to_csv(dest / "casos_revisar.csv", index=False)

    pres = boletines_presupuesto(dest)
    per = tabla_periodos().set_index("periodo")
    filas = []
    for (p, w), g in ventanas(v).items():
        for k, val in metricas_ventana(g, pres).items():
            filas.append({"periodo": p, "sistema": per.loc[p, "sistema"], "gobierno": per.loc[p, "gobierno"],
                          "ventana": w, "desde": g["fecha"].min().date(), "hasta": g["fecha"].max().date(),
                          "metrica": k, "valor": val, "definicion": DEF.get(k, ""),
                          "fuente": "API datos abiertos Cámara (retornarVotacionesXAnno)"})
    out = pd.DataFrame(filas)
    out.to_csv(dest / "metricas_periodo.csv", index=False)
    log.info("Regla usada: %s · %s métricas", regla, len(out))
    return out


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["listados", "metricas", "todo", "proyectos", "votos", "diputados", "analisis_diputados"])
    ap.add_argument("--desde", type=int, default=2002)
    ap.add_argument("--hasta", type=int, default=dt.date.today().year)
    a = ap.parse_args(argv)
    if a.accion in ("listados", "todo"):
        v = descargar_listados(list(range(a.desde, a.hasta + 1)))
        v = v.join(asignar_periodo(v["fecha"]))
        descargar_nombres_top(v)
    if a.accion in ("metricas", "todo"):
        calcular()
    if a.accion == "votos":
        for anno in range(a.desde, a.hasta + 1):
            descargar_votos(anno)
    if a.accion == "diputados":
        descargar_diputados()
    if a.accion == "analisis_diputados":
        calcular_diputados()
    if a.accion == "proyectos":
        calcular()
        calcular_proyectos()



# ================================================================== fase 2: proyectos
# Fuentes: ficha de cada boletín en la API de la Cámara (ingreso, mensaje/moción, cámara de
# origen; se descarga en Actions) y número/fecha de publicación de la ley desde el Senado
# (tramitacion.senado.cl/wspublico, bloquea a GitHub: se carga desde el navegador a
# data/historico/leyes.csv).

def descargar_proyectos(v: pd.DataFrame, api=None, dest: Path = HIST, minutos: int = 280) -> pd.DataFrame:
    """Ficha de todos los boletines votados. Reanudable: si se corta, la siguiente corrida sigue."""
    from .api import CamaraAPI
    api = api or CamaraAPI(pause=0.2)
    ruta = dest / "proyectos.csv"
    old = _leer(ruta)
    hechos = set(old["boletin"]) if not old.empty else set()
    pend = [b for b in v["boletin"].dropna().unique() if b not in hechos]
    fin = dt.datetime.now() + dt.timedelta(minutes=minutos)
    filas = []
    for k, b in enumerate(pend):
        if dt.datetime.now() > fin:
            log.warning("Tiempo agotado: quedan %s boletines para la próxima corrida", len(pend) - k)
            break
        try:
            p = parse.proyecto(api.proyecto(b))
            filas.append({"boletin": b, "nombre": p.get("nombre"), "fecha_ingreso": p.get("fecha_ingreso"),
                          "tipo_iniciativa": p.get("tipo_iniciativa"), "camara_origen": p.get("camara_origen")})
        except Exception as e:
            log.error("Proyecto %s: %s", b, e)
        if k % 200 == 0:
            log.info("Proyectos: %s/%s", k, len(pend))
    out = pd.concat([old, pd.DataFrame(filas)]) if not old.empty else pd.DataFrame(filas)
    out.to_csv(ruta, index=False)
    return out


DEF.update({
    "proyectos_votados": "Boletines (proyectos) con al menos una votación en Sala en la ventana",
    "pct_proyectos_mensaje": "% de esos proyectos que son mensaje (iniciativa del Ejecutivo)",
    "pct_votaciones_mensaje": "% de las votaciones con boletín que son de un mensaje",
    "dias_ingreso_1a_votacion_mediana": "Mediana de días entre el ingreso y la 1.ª votación en Sala de la Cámara (proyectos cuya 1.ª votación cae en la ventana)",
    "dias_ingreso_1a_votacion_p75": "Percentil 75 de esos días",
    "leyes_publicadas": "Leyes publicadas en el Diario Oficial dentro de la ventana, de proyectos votados en la Cámara",
    "pct_leyes_mensaje": "% de esas leyes que nacieron de un mensaje",
    "dias_ingreso_a_ley_mediana": "Mediana de días entre el ingreso del proyecto y su publicación como ley (leyes publicadas en la ventana)",
    "dias_ingreso_a_ley_p75": "Percentil 75 de esos días",
    "pct_votaciones_sin_boletin": "% de votaciones sin boletín (no se les puede asignar tema)",
})


def _dias(a, b) -> pd.Series:
    return (pd.to_datetime(b, errors="coerce") - pd.to_datetime(a, errors="coerce")).dt.days


def calcular_proyectos(dest: Path = HIST) -> pd.DataFrame:
    """Métricas de la fase 2, en el mismo formato que metricas_periodo.csv (se agregan ahí)."""
    from .analysis import tema_de
    v = _leer(dest / "votaciones_tratadas.csv")
    leyes = _leer(dest / "leyes.csv")
    p = _leer(dest / "proyectos.csv")
    if p.empty and not leyes.empty:  # la ficha del Senado trae ingreso e iniciativa de todos
        p = leyes.rename(columns={"fecha_ingreso_senado": "fecha_ingreso", "iniciativa": "tipo_iniciativa"})[
            ["boletin", "fecha_ingreso", "tipo_iniciativa", "camara_origen"]]
    if not leyes.empty:  # solo leyes: los decretos (tratados) se publican por otra vía
        leyes = leyes[leyes["tipo_norma"].eq("Ley")]
    if v.empty or p.empty:
        raise SystemExit("Faltan votaciones_tratadas.csv y proyectos.csv/leyes.csv")
    v["fecha"] = pd.to_datetime(v["fecha"])
    p["mensaje"] = p["tipo_iniciativa"].fillna("").str.lower().str.startswith("mensaje")
    primera = v.dropna(subset=["boletin"]).groupby("boletin")["fecha"].min().rename("fecha_1a_votacion")
    p = p.merge(primera, on="boletin", how="left")
    p["dias_1a_votacion"] = _dias(p["fecha_ingreso"], p["fecha_1a_votacion"])
    # 4 boletines tienen una votación anterior a su fecha de ingreso (dato inconsistente): se excluyen
    p.loc[p["dias_1a_votacion"] < 0, "dias_1a_votacion"] = np.nan
    if not leyes.empty:
        p = p.merge(leyes[["boletin", "numero_ley", "fecha_publicacion"]], on="boletin", how="left")
    else:
        p["numero_ley"] = p["fecha_publicacion"] = None
    p["dias_a_ley"] = _dias(p["fecha_ingreso"], p["fecha_publicacion"])
    p["tema"] = p["boletin"].map(tema_de)
    p.to_csv(dest / "proyectos_tratados.csv", index=False)
    v = v.merge(p[["boletin", "mensaje"]], on="boletin", how="left")

    per = tabla_periodos().set_index("periodo")
    filas, temas = [], []
    for (pe, w), g in ventanas(v).items():
        d0, d1 = g["fecha"].min(), g["fecha"].max()
        pv = p[p["boletin"].isin(g["boletin"].dropna())]
        nuevos = p[p["fecha_1a_votacion"].between(d0, d1)]
        pub = pd.to_datetime(p["fecha_publicacion"], errors="coerce")
        lw = p[pub.between(d0.normalize(), d1.normalize() + pd.Timedelta(days=1))]
        m = {
            "proyectos_votados": len(pv),
            "pct_proyectos_mensaje": _pct(pv["mensaje"].mean()),
            "pct_votaciones_mensaje": _pct(g.loc[g["boletin"].notna(), "mensaje"].mean()),
            "dias_ingreso_1a_votacion_mediana": nuevos["dias_1a_votacion"].median(),
            "dias_ingreso_1a_votacion_p75": nuevos["dias_1a_votacion"].quantile(.75),
            "pct_votaciones_sin_boletin": _pct(g["boletin"].isna().mean()),
        }
        if not leyes.empty:
            m.update({"leyes_publicadas": len(lw), "pct_leyes_mensaje": _pct(lw["mensaje"].mean()),
                      "dias_ingreso_a_ley_mediana": lw["dias_a_ley"].median(),
                      "dias_ingreso_a_ley_p75": lw["dias_a_ley"].quantile(.75)})
        for k, val in m.items():
            filas.append({"periodo": pe, "sistema": per.loc[pe, "sistema"], "gobierno": per.loc[pe, "gobierno"],
                          "ventana": w, "desde": d0.date(), "hasta": d1.date(), "metrica": k,
                          "valor": val if not isinstance(val, float) else round(val, 1),
                          "definicion": DEF.get(k, ""),
                          "fuente": "API Cámara (votaciones y fichas) + Senado (leyes publicadas)"})
        gt = g.assign(tema=g["boletin"].map(tema_de))
        t = (gt.groupby("tema").agg(votaciones=("votacion_id", "size"), proyectos=("boletin", "nunique"))
               .assign(pct_votaciones=lambda x: (100 * x["votaciones"] / len(g)).round(1)).reset_index())
        temas.append(t.assign(periodo=pe, ventana=w))
    out = pd.DataFrame(filas)
    base = _leer(dest / "metricas_periodo.csv")
    if not base.empty:
        base = base[~base["metrica"].isin(out["metrica"].unique())]
        out = pd.concat([base, out], ignore_index=True)
    out.to_csv(dest / "metricas_periodo.csv", index=False)
    pd.concat(temas).to_csv(dest / "temas_periodo.csv", index=False)
    return out


# ================================================================== fase 3: votos por diputado
# Detalle de cada votación (un registro por diputado) en parquet particionado por año:
# data/historico/votos/anno=AAAA/votos.parquet  (votacion_id, diputado_id, opcion_valor)
# opcion_valor: 0 No · 1 Sí · 2 Abstención · 3 Dispensado · 4 No vota (los primeros años solo
# traen a quienes votaron; la participación se mide contra los diputados en ejercicio).

def descargar_votos(anno: int, api=None, dest: Path = HIST, minutos: int = 340) -> pd.DataFrame:
    from .api import CamaraAPI
    api = api or CamaraAPI(pause=0.15)
    v = _leer(dest / "votaciones.csv")
    ids = v.loc[pd.to_datetime(v["fecha"]).dt.year == anno, "votacion_id"].astype(int).tolist()
    carpeta = dest / "votos" / f"anno={anno}"
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "votos.parquet"
    old = pd.read_parquet(ruta) if ruta.exists() else pd.DataFrame(columns=["votacion_id"])
    pend = [i for i in ids if i not in set(old["votacion_id"])]
    fin = dt.datetime.now() + dt.timedelta(minutes=minutos)
    filas, hashes, fallas = [], [], []
    for k, vid in enumerate(pend):
        if dt.datetime.now() > fin:
            log.warning("Tiempo agotado en %s: faltan %s", anno, len(pend) - k)
            break
        try:
            xml = api.votacion_detalle(vid)
            _, votos = parse.votacion_detalle(xml)
            filas.extend({"votacion_id": vid, "diputado_id": x["diputado_id"], "opcion_valor": x["opcion_valor"]}
                         for x in votos)
            hashes.append(f"{vid},{hashlib.sha256(xml).hexdigest()}")
        except Exception as e:
            fallas.append(vid)
            log.error("Votación %s: %s", vid, e)
        if k % 250 == 0:
            log.info("%s: %s/%s", anno, k, len(pend))
    nuevo = pd.DataFrame(filas, columns=["votacion_id", "diputado_id", "opcion_valor"])
    if not nuevo.empty:
        nuevo = nuevo.astype({"votacion_id": "int32", "diputado_id": "Int32", "opcion_valor": "Int8"})
    out = pd.concat([old, nuevo], ignore_index=True) if len(old) else nuevo
    out.to_parquet(ruta, compression="zstd", index=False)
    with open(carpeta / "hashes.csv", "a") as f:
        f.writelines(h + "\n" for h in hashes)
    log.info("%s: %s votaciones, %s votos, %s fallas", anno, out["votacion_id"].nunique(), len(out), len(fallas))
    return out


def descargar_diputados(api=None, dest: Path = HIST) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Todos los diputados de la API (desde 2002) con su militancia fechada: así el partido de
    cada voto es el que tenía ese día."""
    from .api import CamaraAPI, DIPUTADO
    api = api or CamaraAPI()
    root = parse._root(api.get_url(f"{DIPUTADO}/retornarDiputados"))
    dips, mils = [], []
    for d in root.iter("Diputado"):
        did = parse._int(parse._t(d, "Id"))
        sexo = d.find("Sexo")
        dips.append({"diputado_id": did,
                     "nombre": " ".join(x for x in [parse._t(d, "Nombre"), parse._t(d, "ApellidoPaterno"),
                                                    parse._t(d, "ApellidoMaterno")] if x),
                     "sexo": sexo.text.strip() if sexo is not None and sexo.text else None,
                     "fecha_nacimiento": parse._t(d, "FechaNacimiento")})
        for m in d.iter("Militancia"):
            p = m.find("Partido")
            mils.append({"diputado_id": did, "partido_id": parse._t(p, "Id"), "partido": parse._t(p, "Nombre"),
                         "partido_alias": parse._t(p, "Alias"), "desde": parse._t(m, "FechaInicio"),
                         "hasta": parse._t(m, "FechaTermino")})
    D, M = pd.DataFrame(dips), pd.DataFrame(mils)
    D.to_csv(dest / "diputados.csv", index=False)
    M.to_csv(dest / "militancias.csv", index=False)
    return D, M



# ================================================================== fase 3: análisis por diputado
def _norm(s) -> str:
    import unicodedata
    return unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()


def cargar_votos(dest: Path = HIST) -> pd.DataFrame:
    """Votos 2002–2025 (parquet) + 2026 en adelante (CSV de la corrida diaria)."""
    import glob
    partes = [pd.read_parquet(f) for f in sorted(glob.glob(str(dest / "votos" / "anno=*" / "votos.parquet")))]
    for f in sorted(glob.glob(str(store.DATA / "votos" / "*.csv"))):
        partes.append(pd.read_csv(f, usecols=["votacion_id", "diputado_id", "opcion_valor"]))
    x = pd.concat(partes, ignore_index=True).drop_duplicates(["votacion_id", "diputado_id"])
    return x.astype({"votacion_id": "int64", "diputado_id": "float64", "opcion_valor": "float64"})


def _pacto_de(partido: str, periodo: str, cfg: dict) -> str | None:
    p = _norm(partido)
    for pacto, d in (cfg["periodos"][periodo].get("pactos") or {}).items():
        if any(pat in p for pat in d["partidos"]):
            return pacto
    return None


def calcular_diputados(dest: Path = HIST) -> pd.DataFrame:
    """Bloques (pacto electoral), disciplina por partido, mujeres, edad y escaños del oficialismo.
    Bloques y disciplina: solo votaciones disputadas (minoría ≥ 10 % de Sí + No)."""
    import yaml
    from . import analysis
    cfg = yaml.safe_load(open(Path(__file__).resolve().parents[2] / "config" / "pactos_por_eleccion.yaml"))
    v = _leer(dest / "votaciones_tratadas.csv")
    v["fecha"] = pd.to_datetime(v["fecha"])
    x = cargar_votos(dest).merge(v[["votacion_id", "fecha", "periodo_legislativo", "ventana_primer_anno",
                                     "total_si", "total_no"]], on="votacion_id")
    x = x[x["periodo_legislativo"].notna() & x["diputado_id"].notna()]

    # partido el día de la votación (militancia fechada)
    mil = _leer(dest / "militancias.csv")
    mil["desde"] = pd.to_datetime(mil["desde"]); mil["hasta"] = pd.to_datetime(mil["hasta"])
    x = x.sort_values("fecha")
    m = mil.sort_values("desde")[["diputado_id", "desde", "hasta", "partido"]].astype({"diputado_id": "float64"})
    x = pd.merge_asof(x, m, left_on="fecha", right_on="desde", by="diputado_id", direction="backward")
    x.loc[x["fecha"] > x["hasta"], "partido"] = None
    x["partido"] = x["partido"].fillna("Sin dato")

    # bloque = pacto con que el partido fue a la elección del periodo; 2026–2030 desde las fichas
    x["bloque"] = [_pacto_de(pa, pe, cfg) for pa, pe in zip(x["partido"], x["periodo_legislativo"])]
    actual = analysis.parlamentarios()[["diputado_id", "bloque"]].astype({"diputado_id": "float64"})
    es26 = x["periodo_legislativo"].eq("2026–2030")
    x.loc[es26, "bloque"] = x.loc[es26, ["diputado_id"]].merge(actual, how="left")["bloque"].values

    si, no = x["total_si"], x["total_no"]
    x["disputada"] = (np.minimum(si, no) / (si + no).replace(0, np.nan)) >= 0.10
    vota = x["opcion_valor"].isin([0, 1, 2])

    dips = _leer(dest / "diputados.csv")
    dips["nac"] = pd.to_datetime(dips["fecha_nacimiento"], errors="coerce")
    per = tabla_periodos().set_index("periodo")
    filas, acu_rows, dis_rows = [], [], []
    for (pe, w), g in [((p, "primer_anno"), gp[gp["ventana_primer_anno"]]) for p, gp in x.groupby("periodo_legislativo")] + \
                      [((p, "periodo_completo"), gp) for p, gp in x.groupby("periodo_legislativo") if per.loc[p, "cerrado"]]:
        base = {"periodo": pe, "sistema": per.loc[pe, "sistema"], "gobierno": per.loc[pe, "gobierno"], "ventana": w,
                "desde": g["fecha"].min().date(), "hasta": g["fecha"].max().date(),
                "fuente": "API Cámara (detalle de votaciones, militancias) + config/pactos_por_eleccion.yaml"}
        d = g[g["disputada"] & vota.loc[g.index]]
        # posición mayoritaria de cada bloque en cada votación disputada
        pos = d.dropna(subset=["bloque"]).groupby(["votacion_id", "bloque"])["opcion_valor"].agg(lambda s: s.mode().iloc[0]).unstack()
        bl = [b for b in pos.columns if b not in ("Sin bloque",) and g.loc[g["bloque"].eq(b), "diputado_id"].nunique() >= 3]
        estado = {k: v2.get("estado") for k, v2 in (cfg["periodos"][pe].get("pactos") or {}).items()}
        for i, a in enumerate(bl):
            for b in bl[i + 1:]:
                pp = pos[[a, b]].dropna()
                if len(pp):
                    acu_rows.append({**base, "bloque_a": a, "bloque_b": b, "votaciones": len(pp),
                                     "pct_acuerdo": _pct((pp[a] == pp[b]).mean()),
                                     "por_verificar": ", ".join(z for z in (a, b) if estado.get(z) == "por verificar")})
        # disciplina: votó distinto a la mayoría de su partido (partidos con ≥ 3 diputados)
        dp = d[~d["partido"].isin(["Independientes", "Sin dato"])]
        maj = dp.groupby(["votacion_id", "partido"])["opcion_valor"].agg(lambda s: s.mode().iloc[0]).rename("maj")
        dp = dp.join(maj, on=["votacion_id", "partido"])
        tam = dp.groupby("partido")["diputado_id"].nunique()
        for pa, gp in dp[dp["partido"].isin(tam[tam >= 3].index)].groupby("partido"):
            dis_rows.append({**base, "partido": pa, "diputados": int(tam[pa]), "votos": len(gp),
                             "pct_vota_distinto_a_su_partido": _pct((gp["opcion_valor"] != gp["maj"]).mean())})
        # composición al inicio: diputados que votaron en los primeros 30 días del periodo
        ini = per.loc[pe, "inicio"]
        g0 = g[g["fecha"] < ini + pd.Timedelta(days=30)].drop_duplicates("diputado_id")
        c = g0.merge(dips[["diputado_id", "sexo", "nac"]].astype({"diputado_id": "float64"}), on="diputado_id", how="left")
        ofi = cfg["periodos"][pe]["oficialismo"]
        pats = cfg["periodos"][pe].get("oficialismo_partidos")
        if pats:  # gobiernos que no calzan con un pacto electoral: se definen por partido
            es_ofi = c["partido"].map(lambda s: any(p in _norm(s) for p in pats))
        else:
            es_ofi = c["bloque"].isin(ofi)
        estados = {k: v2.get("estado") for k, v2 in (cfg["periodos"][pe].get("pactos") or {}).items()}
        m_ = {
            "diputados_al_inicio": len(c),
            "pct_mujeres_al_inicio": _pct(c["sexo"].eq("Femenino").mean()),
            "edad_promedio_al_inicio": round(((ini - c["nac"]).dt.days / 365.25).mean(), 1),
            "escanos_oficialismo_al_inicio": int(es_ofi.sum()),
            "pct_escanos_oficialismo_al_inicio": _pct(es_ofi.mean()),
            "independientes_sin_pacto_al_inicio": int(c["bloque"].isna().sum()),
            "votaciones_disputadas": int(d["votacion_id"].nunique()),
            "pct_votaciones_disputadas": _pct(g.drop_duplicates("votacion_id")["disputada"].mean()),
            "disciplina_media_pct_vota_distinto": _pct(np.mean([r["pct_vota_distinto_a_su_partido"] for r in dis_rows
                                                                if r["periodo"] == pe and r["ventana"] == w]) / 100)
                                                  if dis_rows else np.nan,
        }
        nota = "; ".join(f"{k}: {e}" for k, e in estados.items() if e != "verificado")
        for k, val in m_.items():
            filas.append({**base, "metrica": k, "valor": val, "definicion": DEF.get(k, ""),
                          "nota": (f"Pactos por verificar: {nota}" if nota and k.startswith(("escanos", "pct_escanos", "independientes")) else "")})
    out = pd.DataFrame(filas)
    pd.DataFrame(acu_rows).to_csv(dest / "acuerdo_bloques.csv", index=False)
    pd.DataFrame(dis_rows).to_csv(dest / "disciplina_partidos.csv", index=False)
    base = _leer(dest / "metricas_periodo.csv")
    if not base.empty:
        base = base[~base["metrica"].isin(out["metrica"].unique())]
        out = pd.concat([base, out], ignore_index=True)
    out.to_csv(dest / "metricas_periodo.csv", index=False)
    return out


DEF.update({
    "diputados_al_inicio": "Diputados que votaron en los primeros 30 días del periodo",
    "pct_mujeres_al_inicio": "% de mujeres entre esos diputados",
    "edad_promedio_al_inicio": "Edad promedio (años) al 11 de marzo de inicio del periodo",
    "escanos_oficialismo_al_inicio": "Diputados de partidos del oficialismo al inicio (militancia en la API; independientes no cuentan)",
    "pct_escanos_oficialismo_al_inicio": "% de esos diputados sobre el total al inicio",
    "independientes_sin_pacto_al_inicio": "Diputados sin pacto asignable (independientes u otros partidos)",
    "votaciones_disputadas": "Votaciones con minoría ≥ 10 % de Sí + No (base de bloques y disciplina)",
    "pct_votaciones_disputadas": "% de votaciones que fueron disputadas",
    "disciplina_media_pct_vota_distinto": "Promedio entre partidos (≥ 3 diputados) del % de votos distintos a la mayoría de su partido, solo disputadas",
})



def distribucion_dias_ley(dest: Path = HIST, nombres: dict | None = None) -> pd.DataFrame:
    """Distribución de 'días desde el ingreso hasta la publicación como ley' por periodo cerrado.
    Misma definición que G5 (calcular_proyectos): leyes (no decretos) con votación en la Sala de la
    Cámara, publicadas en el Diario Oficial entre la primera y la última votación del periodo;
    días = fecha de publicación − fecha de ingreso al Congreso (en la cámara de origen)."""
    v = _leer(dest / "votaciones_tratadas.csv"); v["fecha"] = pd.to_datetime(v["fecha"])
    p = _leer(dest / "proyectos_tratados.csv").merge(
        _leer(dest / "leyes.csv")[["boletin", "tipo_norma"]], on="boletin", how="left")
    pub = pd.to_datetime(p["fecha_publicacion"], errors="coerce")
    per = tabla_periodos().set_index("periodo")
    filas = []
    for pe, g in v.groupby("periodo_legislativo"):
        if not per.loc[pe, "cerrado"]:
            continue
        d0, d1 = g["fecha"].min(), g["fecha"].max()
        lw = p[pub.between(d0.normalize(), d1.normalize() + pd.Timedelta(days=1)) & p["tipo_norma"].eq("Ley")]
        d = lw["dias_a_ley"].dropna()
        lenta = lw.loc[lw["dias_a_ley"].idxmax()]
        filas.append({"periodo": pe, "gobierno": per.loc[pe, "gobierno"],
                      "sistema": f'{per.loc[pe, "sistema"]} ({per.loc[pe, "diputados"]})',
                      "n_leyes": len(d), "mediana": d.median(), "p25": d.quantile(.25), "p75": d.quantile(.75),
                      "promedio_solo_interno": round(d.mean(), 1),
                      "pct_menos_6_meses": _pct((d < 183).mean()), "pct_mas_2_annos": _pct((d > 730).mean()),
                      "ley_mas_lenta_boletin": lenta["boletin"], "ley_mas_lenta_numero": int(lenta["numero_ley"]),
                      "ley_mas_lenta_nombre": (nombres or {}).get(lenta["boletin"]),
                      "ley_mas_lenta_dias": int(lenta["dias_a_ley"]),
                      "ley_mas_lenta_ingreso": lenta["fecha_ingreso"], "ley_mas_lenta_publicacion": lenta["fecha_publicacion"]})
    return pd.DataFrame(filas)


if __name__ == "__main__":
    main()
