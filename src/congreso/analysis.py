"""Métricas de comportamiento legislativo a partir de los CSV en data/.

Conceptos:
- Votación disputada: la minoría (Sí o No) tiene al menos el 10% de los votos emitidos.
  Las unanimidades dicen poco sobre diferencias entre partidos, así que la mayoría de
  las métricas de "quién vota con quién" usan solo votaciones disputadas.
- Índice de Rice (cohesión): |Sí - No| / (Sí + No) dentro de un partido. 1 = bloque
  perfecto, 0 = partido partido por la mitad.
- Mapa ideológico: primer componente principal (PCA) de la matriz diputado × votación.
  Es una estimación puramente empírica: el eje no trae etiqueta "izquierda/derecha"
  de fábrica; se orienta con config/proyecto.yaml.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import store

UMBRAL_DISPUTA = 0.10
CONFIG = Path(__file__).resolve().parents[2] / "config" / "proyecto.yaml"


def config() -> dict:
    try:
        import yaml
        return yaml.safe_load(CONFIG.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}


# ---------------------------------------------------------------- carga
def cargar(data: Path = store.DATA, annos: list[int] | None = None) -> pd.DataFrame:
    """Une votos + votaciones + partido del diputado a la fecha de cada votación."""
    vot = store.read("votaciones", data)
    vot["fecha"] = pd.to_datetime(vot["fecha"])
    votos = store.read_votos(data, annos)
    df = votos.merge(vot, on="votacion_id", how="left")
    df = df.merge(store.read("diputados", data)[["diputado_id", "nombre", "nombre_corto"]],
                  on="diputado_id", how="left")
    return asignar_partido(df, store.read("militancias", data))


def asignar_partido(df: pd.DataFrame, mil: pd.DataFrame) -> pd.DataFrame:
    if mil.empty:
        return df.assign(partido="Sin dato")
    mil = mil.copy()
    mil["desde"] = pd.to_datetime(mil["desde"], errors="coerce")
    mil["hasta"] = pd.to_datetime(mil["hasta"], errors="coerce").fillna(pd.Timestamp.max)
    m = df[["votacion_id", "diputado_id", "fecha"]].merge(mil, on="diputado_id", how="left")
    m = m[(m["fecha"] >= m["desde"]) & (m["fecha"] <= m["hasta"])]
    m = m.sort_values("desde").drop_duplicates(["votacion_id", "diputado_id"], keep="last")
    df = df.merge(m[["votacion_id", "diputado_id", "partido_alias"]], on=["votacion_id", "diputado_id"], how="left")
    alias = config().get("alias_partidos", {}) or {}
    df["partido"] = df["partido_alias"].replace(alias).fillna("Sin dato")
    return df


# ---------------------------------------------------------------- votaciones
def marcar_disputadas(vot: pd.DataFrame, umbral: float = UMBRAL_DISPUTA) -> pd.DataFrame:
    vot = vot.copy()
    emitidos = vot["total_si"] + vot["total_no"]
    vot["margen"] = (vot["total_si"] - vot["total_no"]).abs()
    vot["minoria"] = np.minimum(vot["total_si"], vot["total_no"]) / emitidos.replace(0, np.nan)
    vot["disputada"] = vot["minoria"] >= umbral
    vot["unanime"] = (vot["total_no"] == 0) & (vot["total_abstencion"] == 0)
    return vot


def posicion_partidos(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por votación × partido con conteos y la posición mayoritaria."""
    t = (df.pivot_table(index=["votacion_id", "partido"], columns="opcion",
                        values="diputado_id", aggfunc="count", fill_value=0)
         .reset_index())
    for c in ["Si", "No", "Abstencion", "No vota"]:
        if c not in t:
            t[c] = 0
    t["rice"] = (t["Si"] - t["No"]).abs() / (t["Si"] + t["No"]).replace(0, np.nan)
    t["posicion"] = np.select([t["Si"] > t[["No", "Abstencion"]].max(axis=1),
                               t["No"] > t[["Si", "Abstencion"]].max(axis=1),
                               t["Abstencion"] > t[["Si", "No"]].max(axis=1)],
                              ["Si", "No", "Abstencion"], default="Dividido")
    return t


def cohesion(df: pd.DataFrame, min_diputados: int = 3) -> pd.DataFrame:
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    disp = set(vot.loc[vot["disputada"], "votacion_id"])
    pp = posicion_partidos(df[df["votacion_id"].isin(disp)])
    tam = df.groupby("partido")["diputado_id"].nunique()
    out = (pp.groupby("partido")["rice"].mean().rename("cohesion").to_frame()
           .join(tam.rename("diputados")))
    return out[out["diputados"] >= min_diputados].sort_values("cohesion", ascending=False)


def acuerdo_partidos(df: pd.DataFrame, min_diputados: int = 3) -> pd.DataFrame:
    """% de votaciones disputadas en que la mayoría de A y la de B votaron igual."""
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    disp = set(vot.loc[vot["disputada"], "votacion_id"])
    pp = posicion_partidos(df[df["votacion_id"].isin(disp)])
    tam = df.groupby("partido")["diputado_id"].nunique()
    partidos = [p for p in tam[tam >= min_diputados].index if p != "Sin dato"]
    w = pp[pp["partido"].isin(partidos)].pivot(index="votacion_id", columns="partido", values="posicion")
    m = pd.DataFrame(index=partidos, columns=partidos, dtype=float)
    for a in partidos:
        for b in partidos:
            if a == b:
                m.loc[a, b] = 1.0
                continue
            ok = w[[a, b]].dropna()
            ok = ok[(ok[a] != "Dividido") & (ok[b] != "Dividido")]
            m.loc[a, b] = (ok[a] == ok[b]).mean() if len(ok) else np.nan
    return m


def disciplina(df: pd.DataFrame) -> pd.DataFrame:
    """Qué tan seguido cada diputado vota distinto a la mayoría de su partido (disputadas)."""
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    disp = set(vot.loc[vot["disputada"], "votacion_id"])
    d = df[df["votacion_id"].isin(disp) & df["opcion"].isin(["Si", "No", "Abstencion"])]
    pp = posicion_partidos(d)[["votacion_id", "partido", "posicion"]]
    d = d.merge(pp, on=["votacion_id", "partido"])
    d = d[d["posicion"] != "Dividido"]
    d["contra_partido"] = d["opcion"] != d["posicion"]
    return (d.groupby(["diputado_id", "nombre_corto", "partido"])["contra_partido"]
            .agg(["mean", "sum", "count"]).rename(columns={"mean": "tasa", "sum": "veces", "count": "votaciones"})
            .reset_index().sort_values("tasa", ascending=False))


def mapa_ideologico(df: pd.DataFrame, min_votos: int = 30) -> pd.DataFrame:
    """Posición de cada diputado en la 1.ª dimensión de votación (PCA).

    Sí = +1, No = -1; abstención / no vota = dato faltante (se imputa con la media).
    """
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    disp = set(vot.loc[vot["disputada"], "votacion_id"])
    d = df[df["votacion_id"].isin(disp) & df["opcion"].isin(["Si", "No"])]
    X = d.assign(x=np.where(d["opcion"] == "Si", 1.0, -1.0)).pivot_table(
        index="diputado_id", columns="votacion_id", values="x")
    X = X[X.notna().sum(axis=1) >= min_votos]
    if X.shape[0] < 3 or X.shape[1] < 3:
        return pd.DataFrame(columns=["diputado_id", "eje1", "eje2", "partido", "nombre_corto"])
    X = X.apply(lambda col: col.fillna(col.mean())).fillna(0.0)
    Xc = X - X.mean(axis=0)
    U, S, _ = np.linalg.svd(Xc.values, full_matrices=False)
    pos = pd.DataFrame({"diputado_id": X.index, "eje1": U[:, 0] * S[0], "eje2": U[:, 1] * S[1]})
    var = (S ** 2) / (S ** 2).sum()
    pos.attrs["varianza_explicada"] = var[:2].tolist()
    info = df.sort_values("fecha").drop_duplicates("diputado_id", keep="last")[["diputado_id", "partido", "nombre_corto"]]
    pos = pos.merge(info, on="diputado_id", how="left")
    # Orientación: por defecto el eje no tiene signo con significado.
    ref = (config().get("orientacion_eje") or {}).get("partido_lado_positivo")
    if ref and ref in set(pos["partido"]) and pos.loc[pos["partido"] == ref, "eje1"].mean() < 0:
        pos["eje1"] *= -1
    pos.attrs["varianza_explicada"] = var[:2].tolist()
    return pos


# ---------------------------------------------------------------- tiempos
def tiempos_tramitacion(data: Path = store.DATA) -> pd.DataFrame:
    """Días entre el ingreso del proyecto, su primera/última votación en Sala y su publicación."""
    p = store.read("proyectos", data)
    v = store.read("votaciones", data)
    if p.empty or v.empty:
        return pd.DataFrame()
    v["fecha"] = pd.to_datetime(v["fecha"])
    g = v.dropna(subset=["boletin"]).groupby("boletin")["fecha"].agg(primera_votacion="min",
                                                                     ultima_votacion="max",
                                                                     n_votaciones="count")
    p = p.merge(g, left_on="boletin", right_index=True, how="left")
    for c in ["fecha_ingreso", "fecha_publicacion"]:
        p[c] = pd.to_datetime(p[c], errors="coerce")
    p["dias_a_primera_votacion"] = (p["primera_votacion"] - p["fecha_ingreso"]).dt.days
    p["dias_a_publicacion"] = (p["fecha_publicacion"] - p["fecha_ingreso"]).dt.days
    return p


def calendario(data: Path = store.DATA) -> pd.DataFrame:
    v = store.read("votaciones", data)
    v["fecha"] = pd.to_datetime(v["fecha"])
    dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    v["dia_semana"] = v["fecha"].dt.dayofweek.map(dict(enumerate(dias)))
    v["hora"] = v["fecha"].dt.hour
    v["mes"] = v["fecha"].dt.to_period("M").astype(str)
    return v


# ---------------------------------------------------------------- resúmenes para historias
def votaciones_del_dia(df: pd.DataFrame, fecha: str | pd.Timestamp) -> pd.DataFrame:
    f = pd.Timestamp(fecha).normalize()
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    return vot[vot["fecha"].dt.normalize() == f].sort_values("margen")


def ultimo_dia_con_votaciones(df: pd.DataFrame) -> pd.Timestamp | None:
    if df.empty:
        return None
    return df["fecha"].max().normalize()
