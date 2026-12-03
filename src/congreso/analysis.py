"""Métricas de comportamiento legislativo a partir de los CSV en data/.

Todo se arma sobre una tabla "larga": una fila por parlamentario × votación, enriquecida
con partido (nombre legible), bloque, edad, rango etario, distrito, región, zona, sexo,
tema del proyecto y tipo de iniciativa. Así cualquier métrica se puede agrupar por
cualquiera de esas dimensiones con el argumento `grupo=`.

Definiciones clave:
- Votación disputada: la minoría (Sí o No) obtuvo al menos 10% de los votos emitidos.
- Cohesión (índice de Rice): |Sí − No| / (Sí + No) dentro del grupo. 1 = bloque perfecto.
- Mapa ideológico: 1.er componente principal de la matriz parlamentario × votación
  disputada. Estimación empírica; el eje no trae etiqueta de fábrica.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from . import store

UMBRAL_DISPUTA = 0.10
CFG_DIR = Path(__file__).resolve().parents[2] / "config"
DIMENSIONES = ["parlamentario", "partido", "bloque", "rango_edad", "zona", "region", "sexo", "tema"]


# =================================================================== configuración
@lru_cache(maxsize=None)
def _yaml(nombre: str) -> dict:
    import yaml
    p = CFG_DIR / nombre
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.exists() else {}


def config() -> dict:
    return _yaml("proyecto.yaml")


def _plano(s) -> str:
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower().strip()


def clasificar_partido(nombre: str | None, alias: str | None = None) -> tuple[str, str | None, str]:
    """Nombre de la API -> (nombre corto, bloque, nombre completo)."""
    txt = _plano(nombre) or _plano(alias)
    for r in _yaml("partidos.yaml").get("partidos", []):
        if re.search(r["patron"], txt):
            return r["corto"], r.get("bloque"), nombre or alias
    if not txt:
        return "Sin dato", None, None
    return (alias or nombre), None, nombre or alias


def bloques_orden() -> list[str]:
    return _yaml("partidos.yaml").get("bloques_orden", []) or []


def bloque_corto(b: str) -> str:
    return (_yaml("partidos.yaml").get("bloques_corto") or {}).get(b, b)


def normalizar_pacto(pacto: str | None) -> str | None:
    """Texto libre de la biografía ('Cambio Por Chile') -> nombre canónico del bloque."""
    if not isinstance(pacto, str) or not pacto.strip():
        return None
    p = _plano(pacto)
    for b in bloques_orden():
        if _plano(b) == p or _plano(b) in p or p in _plano(b):
            return b
    return pacto.strip()


PARTICULAS = {"de", "del", "la", "las", "los", "y", "van", "von", "da", "di"}


def nombre_propio(s) -> str:
    """'RENÉ MANUEL GARCÍA GARCÍA' -> 'René Manuel García García' (solo si viene todo en mayúsculas)."""
    if not isinstance(s, str) or not s.isupper():
        return s
    return " ".join(w.lower() if w.lower() in PARTICULAS and i else w.capitalize() for i, w in enumerate(s.split()))


def desc_legible(desc) -> str:
    """'2-Acusacion Constitucional' -> 'Acusación constitucional'; '1-Otros' -> 'Votación de trámite'."""
    if not isinstance(desc, str):
        return ""
    d = re.sub(r"^\d+-", "", desc).strip()
    d = {"Otros": "Votación de trámite", "Acusacion Constitucional": "Acusación constitucional",
         "Creacion Comision Investigadora": "Creación de comisión investigadora",
         "Informe Comision Investigadora": "Informe de comisión investigadora",
         "Cambio de Trámite": "Cambio de trámite"}.get(d, d)
    return d


def desc_legible_serie(s: pd.Series) -> pd.Series:
    return s.map(desc_legible)


def no_partidos() -> set:
    return set(config().get("no_partidos") or ["Sin dato"]) | {"Sin dato", "Sin bloque"}


def periodo_desde() -> pd.Timestamp:
    return pd.Timestamp(config().get("periodo_desde") or "1900-01-01")


def tema_de(boletin: str | None) -> str:
    if not isinstance(boletin, str) or "-" not in boletin:
        return "Sin boletín"
    cod = boletin.split("-")[-1].zfill(2)[:2]
    return (_yaml("temas.yaml").get("temas") or {}).get(cod, f"Otro (código {cod})")


def rango_edad(edad: float | None) -> str | None:
    if edad is None or pd.isna(edad):
        return None
    for lo, hi, et in _yaml("territorio.yaml").get("rangos_edad", []):
        if lo <= edad <= hi:
            return et
    return None


# =================================================================== dimensiones
def parlamentarios(data: Path = store.DATA, fecha: pd.Timestamp | None = None) -> pd.DataFrame:
    """Ficha actual de cada diputado/a: partido, bloque, edad, distrito, región, zona."""
    fecha = fecha or pd.Timestamp.today()
    d = store.read("diputados", data)
    if d.empty:
        return d
    mil = store.read("militancias", data)
    if not mil.empty:
        mil = mil.copy()
        mil["desde"] = pd.to_datetime(mil["desde"], errors="coerce")
        mil["hasta"] = pd.to_datetime(mil["hasta"], errors="coerce").fillna(pd.Timestamp.max)
        vig = mil[(mil["desde"] <= fecha) & (mil["hasta"] >= fecha)].sort_values("desde")
        vig = vig.drop_duplicates("diputado_id", keep="last")
        d = d.merge(vig[["diputado_id", "partido", "partido_alias"]].rename(columns={"partido": "partido_nombre"}),
                    on="diputado_id", how="left")
    else:
        d["partido_nombre"], d["partido_alias"] = None, None
    cl = [clasificar_partido(n, a) for n, a in zip(d["partido_nombre"], d["partido_alias"])]
    d["partido"] = [c[0] for c in cl]
    d["bloque"] = [c[1] for c in cl]
    perf = store.read("perfiles", data)
    ter = _yaml("territorio.yaml")
    if not perf.empty:
        d = d.merge(perf[[c for c in ["diputado_id", "distrito", "region", "bancada", "pacto", "comunas"]
                          if c in perf.columns]], on="diputado_id", how="left")
        pacto = d["pacto"].map(normalizar_pacto)
        d["bloque"] = pacto.where(pacto.notna(), d["bloque"])
        if "bancada" in d:  # independientes sin pacto: bloque de su bancada (si no es mixta)
            por_bancada = d["bancada"].map(_yaml("partidos.yaml").get("bancada_bloque") or {})
            d["bloque"] = d["bloque"].where(d["bloque"].notna(), por_bancada)
    else:
        d["distrito"], d["region"] = np.nan, None
    reg_dist = d["distrito"].map(lambda x: (ter.get("distrito_region") or {}).get(int(x)) if pd.notna(x) else None)
    d["region"] = reg_dist.where(reg_dist.notna(), d.get("region"))
    d["zona"] = d["region"].map(ter.get("region_zona") or {})
    com = ter.get("distrito_comunas") or {}
    d["comunas"] = d["distrito"].map(lambda x: ", ".join(com.get(int(x), [])) if pd.notna(x) else None)
    d["bloque"] = d["bloque"].fillna("Sin bloque")
    nac = pd.to_datetime(d.get("fecha_nacimiento"), errors="coerce")
    d["edad"] = ((fecha - nac).dt.days / 365.25).round(1)
    d["rango_edad"] = d["edad"].map(rango_edad)
    d["sexo"] = d.get("sexo")
    d["camara"] = "Diputados"
    d["nombre"] = d["nombre"].map(nombre_propio)
    d["nombre_corto"] = d["nombre_corto"].map(nombre_propio)
    d["parlamentario"] = d["nombre_corto"]
    return d


def cargar(data: Path = store.DATA, annos: list[int] | None = None) -> pd.DataFrame:
    """Tabla larga: una fila por diputado × votación, con todas las dimensiones."""
    vot = store.read("votaciones", data)
    vot["fecha"] = pd.to_datetime(vot["fecha"])
    votos = store.read_votos(data, annos)
    df = votos.merge(vot, on="votacion_id", how="left")
    dim = parlamentarios(data)
    cols = ["diputado_id", "nombre", "nombre_corto", "parlamentario", "bloque", "edad", "rango_edad",
            "distrito", "region", "zona", "sexo", "bancada"]
    df = df.merge(dim[[c for c in cols if c in dim.columns]], on="diputado_id", how="left")
    df = asignar_partido(df, store.read("militancias", data))
    df["tema"] = df["boletin"].map(tema_de)
    proy = store.read("proyectos", data)
    if not proy.empty and "tipo_iniciativa" in proy:
        df = df.merge(proy[["boletin", "tipo_iniciativa"]].drop_duplicates("boletin"), on="boletin", how="left")
    return df


def asignar_partido(df: pd.DataFrame, mil: pd.DataFrame) -> pd.DataFrame:
    """Partido vigente a la fecha de CADA votación (alguien puede cambiarse a mitad de periodo)."""
    if mil.empty:
        return df.assign(partido="Sin dato", partido_nombre=None)
    mil = mil.copy()
    mil["desde"] = pd.to_datetime(mil["desde"], errors="coerce")
    mil["hasta"] = pd.to_datetime(mil["hasta"], errors="coerce").fillna(pd.Timestamp.max)
    m = df[["votacion_id", "diputado_id", "fecha"]].merge(mil, on="diputado_id", how="left")
    m = m[(m["fecha"] >= m["desde"]) & (m["fecha"] <= m["hasta"])]
    m = m.sort_values("desde").drop_duplicates(["votacion_id", "diputado_id"], keep="last")
    m = m.rename(columns={"partido": "partido_nombre"})
    df = df.drop(columns=[c for c in ["partido", "partido_nombre", "partido_alias"] if c in df.columns])
    df = df.merge(m[["votacion_id", "diputado_id", "partido_nombre", "partido_alias"]],
                  on=["votacion_id", "diputado_id"], how="left")
    pares = df[["partido_nombre", "partido_alias"]].drop_duplicates()
    mapa = {(n, a): clasificar_partido(n, a)[0] for n, a in pares.itertuples(index=False)}
    df["partido"] = [mapa.get((n, a), "Sin dato") for n, a in zip(df["partido_nombre"], df["partido_alias"])]
    alias = config().get("alias_partidos", {}) or {}
    df["partido"] = df["partido"].replace(alias)
    return df


# =================================================================== votaciones
def marcar_disputadas(vot: pd.DataFrame, umbral: float = UMBRAL_DISPUTA) -> pd.DataFrame:
    vot = vot.copy()
    emitidos = vot["total_si"] + vot["total_no"]
    vot["margen"] = (vot["total_si"] - vot["total_no"]).abs()
    vot["minoria"] = np.minimum(vot["total_si"], vot["total_no"]) / emitidos.replace(0, np.nan)
    vot["disputada"] = vot["minoria"] >= umbral
    vot["unanime"] = (vot["total_no"] == 0) & (vot["total_abstencion"] == 0)
    return vot


def _ids_disputadas(df: pd.DataFrame) -> set:
    v = marcar_disputadas(df.drop_duplicates("votacion_id"))
    return set(v.loc[v["disputada"], "votacion_id"])


def posicion_grupo(df: pd.DataFrame, grupo: str = "partido") -> pd.DataFrame:
    """Una fila por votación × grupo: conteos, cohesión y posición mayoritaria."""
    t = (df.pivot_table(index=["votacion_id", grupo], columns="opcion", values="diputado_id",
                        aggfunc="count", fill_value=0).reset_index())
    for c in ["Si", "No", "Abstencion", "No vota"]:
        if c not in t:
            t[c] = 0
    t["rice"] = (t["Si"] - t["No"]).abs() / (t["Si"] + t["No"]).replace(0, np.nan)
    t["posicion"] = np.select([t[["Si", "No", "Abstencion"]].sum(axis=1) == 0,
                               t["Si"] > t[["No", "Abstencion"]].max(axis=1),
                               t["No"] > t[["Si", "Abstencion"]].max(axis=1),
                               t["Abstencion"] > t[["Si", "No"]].max(axis=1)],
                              ["No votó", "Si", "No", "Abstencion"], default="Dividido")
    return t


posicion_partidos = posicion_grupo  # compatibilidad


def cohesion(df: pd.DataFrame, grupo: str = "partido", min_miembros: int = 3) -> pd.DataFrame:
    pp = posicion_grupo(df[df["votacion_id"].isin(_ids_disputadas(df))], grupo)
    tam = df.groupby(grupo)["diputado_id"].nunique()
    out = pp.groupby(grupo)["rice"].mean().rename("cohesion").to_frame().join(tam.rename("miembros"))
    out = out[(out["miembros"] >= min_miembros) & (~out.index.isin(no_partidos()))]
    return out.sort_values("cohesion", ascending=False)


def acuerdo(df: pd.DataFrame, grupo: str = "partido", min_miembros: int = 3) -> pd.DataFrame:
    """% de votaciones disputadas en que la mayoría de A y la de B votaron igual."""
    pp = posicion_grupo(df[df["votacion_id"].isin(_ids_disputadas(df))], grupo)
    tam = df.groupby(grupo)["diputado_id"].nunique()
    gs = [g for g in tam[tam >= min_miembros].index if g not in no_partidos()]
    w = pp[pp[grupo].isin(gs)].pivot(index="votacion_id", columns=grupo, values="posicion")
    m = pd.DataFrame(index=gs, columns=gs, dtype=float)
    for a in gs:
        for b in gs:
            if a == b:
                m.loc[a, b] = 1.0
                continue
            ok = w[[a, b]].dropna()
            ok = ok[~ok[a].isin(["Dividido", "No votó"]) & ~ok[b].isin(["Dividido", "No votó"])]
            m.loc[a, b] = (ok[a] == ok[b]).mean() if len(ok) else np.nan
    return m


acuerdo_partidos = acuerdo  # compatibilidad


def disciplina(df: pd.DataFrame, grupo: str = "partido") -> pd.DataFrame:
    """Qué tan seguido cada parlamentario vota distinto a la mayoría de su grupo (disputadas)."""
    d = df[df["votacion_id"].isin(_ids_disputadas(df)) & df["opcion"].isin(["Si", "No", "Abstencion"])
           & ~df[grupo].isin(no_partidos())]
    if d.empty:
        return pd.DataFrame(columns=["diputado_id", "nombre_corto", grupo, "tasa", "veces", "votaciones"])
    pp = posicion_grupo(d, grupo)[["votacion_id", grupo, "posicion"]]
    d = d.merge(pp, on=["votacion_id", grupo])
    d = d[~d["posicion"].isin(["Dividido", "No votó"])]
    d["contra_grupo"] = d["opcion"] != d["posicion"]
    return (d.groupby(["diputado_id", "nombre_corto", grupo])["contra_grupo"]
            .agg(["mean", "sum", "count"]).rename(columns={"mean": "tasa", "sum": "veces", "count": "votaciones"})
            .reset_index().sort_values("tasa", ascending=False))


def perfil_voto(df: pd.DataFrame, grupo: str = "parlamentario", solo_disputadas: bool = False,
                min_votaciones: int = 20) -> pd.DataFrame:
    """% de Sí, No, Abstención y No vota por grupo (parlamentario, partido, bloque, rango_edad, zona…).

    `participacion` = votó (Sí, No o Abstención) sobre el total de votaciones en que estaba habilitado.
    """
    d = df[df["votacion_id"].isin(_ids_disputadas(df))] if solo_disputadas else df
    t = d.pivot_table(index=grupo, columns="opcion", values="votacion_id", aggfunc="count", fill_value=0)
    for c in ["Si", "No", "Abstencion", "No vota"]:
        if c not in t:
            t[c] = 0
    t["total"] = t[["Si", "No", "Abstencion", "No vota"]].sum(axis=1)
    emit = t[["Si", "No", "Abstencion"]].sum(axis=1).replace(0, np.nan)
    out = pd.DataFrame({
        "votaciones": t["total"],
        "pct_si": t["Si"] / emit, "pct_no": t["No"] / emit, "pct_abstencion": t["Abstencion"] / emit,
        "participacion": emit / t["total"],
    })
    if grupo == "parlamentario":
        extra = df.drop_duplicates("parlamentario").set_index("parlamentario")[
            [c for c in ["partido", "bloque", "diputado_id"] if c in df.columns]]
        out = out.join(extra)
    return out[out["votaciones"] >= min_votaciones].sort_values("pct_si", ascending=False)


def tema_por_grupo(df: pd.DataFrame, grupo: str = "bloque", min_votaciones: int = 15) -> pd.DataFrame:
    """% de votos Sí (sobre Sí+No) de cada grupo en cada tema, solo votaciones disputadas.

    Responde: ¿qué tipo de proyectos apoya más cada bloque/partido/zona?
    """
    d = df[df["votacion_id"].isin(_ids_disputadas(df)) & df["opcion"].isin(["Si", "No"])]
    g = d.groupby(["tema", grupo]).agg(si=("opcion", lambda s: (s == "Si").sum()), n=("opcion", "size"),
                                         votaciones=("votacion_id", "nunique"))
    g = g[g["votaciones"] >= min_votaciones]
    return (g["si"] / g["n"]).unstack(grupo)


def iniciativa_por_grupo(df: pd.DataFrame, grupo: str = "bloque") -> pd.DataFrame:
    """% Sí en proyectos del Ejecutivo (Mensaje) vs. de parlamentarios (Moción), disputadas."""
    if "tipo_iniciativa" not in df:
        return pd.DataFrame()
    d = df[df["votacion_id"].isin(_ids_disputadas(df)) & df["opcion"].isin(["Si", "No"])]
    return d.groupby(["tipo_iniciativa", grupo])["opcion"].apply(lambda s: (s == "Si").mean()).unstack(grupo)


def mapa_ideologico(df: pd.DataFrame, min_votos: int = 30) -> pd.DataFrame:
    """Posición de cada parlamentario en la 1.ª dimensión de votación (PCA).

    Sí = +1, No = −1; abstención / no vota = faltante (se imputa con la media de la votación).
    """
    d = df[df["votacion_id"].isin(_ids_disputadas(df)) & df["opcion"].isin(["Si", "No"])]
    X = d.assign(x=np.where(d["opcion"] == "Si", 1.0, -1.0)).pivot_table(
        index="diputado_id", columns="votacion_id", values="x")
    X = X[X.notna().sum(axis=1) >= min_votos]
    if X.shape[0] < 3 or X.shape[1] < 3:
        return pd.DataFrame(columns=["diputado_id", "eje1", "eje2", "partido", "bloque", "nombre_corto"])
    X = X.apply(lambda col: col.fillna(col.mean())).fillna(0.0)
    Xc = X - X.mean(axis=0)
    U, S, _ = np.linalg.svd(Xc.values, full_matrices=False)
    pos = pd.DataFrame({"diputado_id": X.index, "eje1": U[:, 0] * S[0], "eje2": U[:, 1] * S[1]})
    var = (S ** 2) / (S ** 2).sum()
    info = df.sort_values("fecha").drop_duplicates("diputado_id", keep="last")[
        [c for c in ["diputado_id", "partido", "bloque", "nombre_corto"] if c in df.columns]]
    pos = pos.merge(info, on="diputado_id", how="left")
    ref = (config().get("orientacion_eje") or {}).get("partido_lado_positivo")
    if ref and ref in set(pos["partido"]) and pos.loc[pos["partido"] == ref, "eje1"].mean() < 0:
        pos["eje1"] *= -1
    pos.attrs["varianza_explicada"] = var[:2].tolist()
    return pos


# =================================================================== asistencia
def asistencia(data: Path = store.DATA, desde: pd.Timestamp | None = None) -> pd.DataFrame:
    """Por diputado: sesiones, % asistencia, ausencias justificadas y sin justificar."""
    a = store.read_anual("asistencia", data)
    if a.empty:
        return pd.DataFrame()
    ses = store.read("sesiones", data)
    a = a.merge(ses[["sesion_id", "inicio"]], on="sesion_id", how="left")
    a["inicio"] = pd.to_datetime(a["inicio"])
    if desde is not None:
        a = a[a["inicio"] >= desde]
    a["ausente_justificada"] = ~a["asiste"].astype(bool) & a["justificacion"].notna()
    a["ausente_sin_just"] = ~a["asiste"].astype(bool) & a["justificacion"].isna()
    g = a.groupby("diputado_id").agg(sesiones=("sesion_id", "nunique"), asistencia=("asiste", "mean"),
                                     ausencias_justificadas=("ausente_justificada", "sum"),
                                     ausencias_sin_justificar=("ausente_sin_just", "sum")).reset_index()
    dim = parlamentarios(data)
    return g.merge(dim[[c for c in ["diputado_id", "parlamentario", "partido", "bloque", "rango_edad", "zona"]
                        if c in dim.columns]], on="diputado_id", how="left").sort_values("asistencia")


# =================================================================== proyectos
def proyectos_enriquecidos(data: Path = store.DATA) -> pd.DataFrame:
    """Un registro por boletín con tiempos, tema, autores, Senado y señales de relevancia."""
    p = store.read("proyectos", data)
    v = store.read("votaciones", data)
    if p.empty or v.empty:
        return pd.DataFrame()
    v["fecha"] = pd.to_datetime(v["fecha"])
    v = marcar_disputadas(v)
    g = v.dropna(subset=["boletin"]).groupby("boletin").agg(
        primera_votacion=("fecha", "min"), ultima_votacion=("fecha", "max"), n_votaciones=("votacion_id", "count"),
        minoria_media=("minoria", "mean"),
        quorum_especial=("quorum", lambda s: s.fillna("").str.contains("Simple", case=False).mean() < 1),
        rechazos=("resultado", lambda s: s.fillna("").str.startswith("Rechaz").sum()))
    p = p.merge(g, left_on="boletin", right_index=True, how="left")
    for c in ["fecha_ingreso", "fecha_publicacion"]:
        p[c] = pd.to_datetime(p.get(c), errors="coerce")
    p["tema"] = p["boletin"].map(tema_de)
    p["dias_a_primera_votacion"] = (p["primera_votacion"] - p["fecha_ingreso"]).dt.days
    p["dias_a_publicacion"] = (p["fecha_publicacion"] - p["fecha_ingreso"]).dt.days
    p["dias_desde_ultima_votacion"] = (pd.Timestamp.today() - p["ultima_votacion"]).dt.days
    p["publicado"] = p["fecha_publicacion"].notna()
    # Senado (si existe)
    st = store.read("senado_tramitacion", data)
    if not st.empty:
        p = p.merge(st[[c for c in ["boletin", "urgencia_actual", "etapa", "subetapa", "estado", "ley"]
                        if c in st.columns]], on="boletin", how="left")
        pub = st.dropna(subset=["diario_oficial"]).set_index("boletin")["diario_oficial"] if "diario_oficial" in st else None
        if pub is not None and len(pub):
            p["fecha_publicacion"] = p["fecha_publicacion"].fillna(p["boletin"].map(pd.to_datetime(pub)))
            p["publicado"] = p["fecha_publicacion"].notna()
    # Transversalidad: cuántos bloques distintos firman la moción
    au = store.read("autores", data)
    if not au.empty:
        dim = parlamentarios(data)[["diputado_id", "bloque"]]
        au = au.merge(dim, on="diputado_id", how="left")
        tb = au.groupby("boletin").agg(n_autores_dip=("diputado_id", "nunique"), bloques_autores=("bloque", "nunique"))
        p = p.merge(tb, left_on="boletin", right_index=True, how="left")
    p["bloques_autores"] = p.get("bloques_autores", pd.Series(np.nan, index=p.index)).fillna(0)
    return p


def relevancia(p: pd.DataFrame) -> pd.DataFrame:
    """Índice de relevancia (PROXY, transparente y editable). Suma de señales 0–1:

    - es del Ejecutivo (mensaje)                      peso 1
    - tiene urgencia vigente (Senado)                 peso 1
    - requiere quórum especial (LOC, calificado…)     peso 1
    - pasa por Hacienda (gasto fiscal, tema 05)       peso 1
    - volumen de votaciones (percentil)               peso 1
    - disputa (minoría media, percentil)              peso 1
    - transversalidad de autores (≥2 bloques)         peso 0.5
    No mide impacto real: ordena proyectos para decidir qué mirar primero.
    """
    if p.empty:
        return p
    s = pd.DataFrame(index=p.index)
    s["mensaje"] = p.get("tipo_iniciativa", pd.Series("", index=p.index)).fillna("").str.contains("Mensaje", case=False)
    s["urgencia"] = p.get("urgencia_actual", pd.Series("", index=p.index)).fillna("").str.strip().replace(
        {"Sin urgencia": "", "sin urgencia": ""}).ne("")
    s["quorum"] = p["quorum_especial"].fillna(False).astype(bool)
    s["hacienda"] = p["tema"].eq("Hacienda")
    s["volumen"] = p["n_votaciones"].rank(pct=True).fillna(0)
    s["disputa"] = p["minoria_media"].rank(pct=True).fillna(0)
    s["transversal"] = (p["bloques_autores"] >= 2) * 0.5
    p = p.copy()
    p["relevancia"] = s.astype(float).sum(axis=1).round(2)
    return p.sort_values("relevancia", ascending=False)


def cuellos_de_botella(p: pd.DataFrame, por: str = "tema") -> pd.DataFrame:
    """Por tema (o tipo de iniciativa): cuánto tardan en llegar a Sala y cuántos terminan en ley."""
    if p.empty:
        return p
    d = p[p["dias_a_primera_votacion"].ge(0) | p["dias_a_primera_votacion"].isna()]
    return d.groupby(por).agg(
        proyectos=("boletin", "nunique"),
        mediana_dias_a_sala=("dias_a_primera_votacion", "median"),
        p75_dias_a_sala=("dias_a_primera_votacion", lambda s: s.quantile(0.75)),
        pct_publicados=("publicado", "mean"),
        mediana_dias_a_ley=("dias_a_publicacion", "median"),
    ).sort_values("mediana_dias_a_sala", ascending=False)


def estancados(p: pd.DataFrame, dias: int = 120) -> pd.DataFrame:
    """Proyectos votados alguna vez en Sala, no publicados, sin votaciones hace > `dias`."""
    if p.empty:
        return p
    d = p[~p["publicado"] & p["dias_desde_ultima_votacion"].gt(dias)]
    return d.sort_values("dias_desde_ultima_votacion", ascending=False)


# =================================================================== trabajo y costo
def productividad(data: Path = store.DATA, df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Por diputado: mociones firmadas, cuántas llegaron a Sala / son ley, participación en
    votaciones, asistencia y gasto operacional. Descriptivo: no es un "ranking de calidad".
    """
    dim = parlamentarios(data)
    if dim.empty:
        return dim
    out = dim[["diputado_id", "parlamentario", "partido", "bloque", "edad", "rango_edad", "zona", "distrito"]].copy()
    au = store.read("autores", data)
    if not au.empty:
        p = proyectos_enriquecidos(data)[["boletin", "primera_votacion", "publicado"]]
        au = au.merge(p, on="boletin", how="left")
        g = au.groupby("diputado_id").agg(mociones=("boletin", "nunique"),
                                          mociones_en_sala=("primera_votacion", lambda s: s.notna().sum()),
                                          mociones_ley=("publicado", lambda s: s.fillna(False).astype(bool).sum()))
        out = out.merge(g, on="diputado_id", how="left")
    df = df if df is not None else cargar(data)
    if not df.empty:
        pv = perfil_voto(df, "parlamentario", min_votaciones=1).reset_index()[["diputado_id", "participacion", "pct_si", "pct_no"]]
        out = out.merge(pv, on="diputado_id", how="left")
    asi = asistencia(data)
    if not asi.empty:
        out = out.merge(asi[["diputado_id", "asistencia", "ausencias_sin_justificar"]], on="diputado_id", how="left")
    ga = store.read("gastos", data)
    if not ga.empty:
        m = ga.groupby(["diputado_id", "anno", "mes"])["monto"].sum().groupby("diputado_id").agg(
            gasto_mensual_prom="mean", meses_gasto="count")
        out = out.merge(m, on="diputado_id", how="left")
    dieta = _yaml("temas.yaml").get("dieta_bruta_mensual_clp")
    if dieta:
        out["dieta_mensual"] = dieta
        out["costo_mensual_aprox"] = dieta + out.get("gasto_mensual_prom", 0).fillna(0) if "gasto_mensual_prom" in out else dieta
    for c in ["mociones", "mociones_en_sala", "mociones_ley"]:
        if c in out:
            out[c] = out[c].fillna(0).astype(int)
    return out


# =================================================================== Senado
def cargar_senado(data: Path = store.DATA) -> pd.DataFrame:
    """Tabla larga del Senado (mismas columnas clave que `cargar`)."""
    v = store.read("senado_votos", data)
    c = store.read("senado_votaciones", data)
    s = store.read("senadores", data)
    if v.empty or c.empty:
        return pd.DataFrame()
    df = v.merge(c, on="sen_votacion_id", how="left").rename(columns={"sen_votacion_id": "votacion_id"})
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    if not s.empty:
        ter = _yaml("territorio.yaml")
        s = s.copy()
        cl = [clasificar_partido(x) for x in s["partido"]]
        s["partido"], s["bloque"] = [x[0] for x in cl], [x[1] or "Sin bloque" for x in cl]
        s["region"] = s["circunscripcion"].map(lambda x: (ter.get("circunscripcion_region") or {}).get(int(x))
                                               if pd.notna(x) else None).fillna(s["region"])
        s["zona"] = s["region"].map(ter.get("region_zona") or {})
        df = df.merge(s[["clave", "senador_id", "nombre", "partido", "bloque", "region", "zona"]], on="clave", how="left")
    df["diputado_id"] = df.get("senador_id")  # para reutilizar funciones (es el id del parlamentario)
    df["parlamentario"] = df.get("nombre", df["parlamentario"]).fillna(df["parlamentario"])
    df["nombre_corto"] = df["parlamentario"]
    df["opcion"] = df["opcion"].replace({"Pareo": "No vota"})
    df["tema"] = df["boletin"].map(tema_de)
    df["camara"] = "Senado"
    return df


# =================================================================== tiempos y calendario
def tiempos_tramitacion(data: Path = store.DATA) -> pd.DataFrame:
    return proyectos_enriquecidos(data)


def calendario(data: Path = store.DATA) -> pd.DataFrame:
    v = store.read("votaciones", data)
    v["fecha"] = pd.to_datetime(v["fecha"])
    dias = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    v["dia_semana"] = v["fecha"].dt.dayofweek.map(dict(enumerate(dias)))
    v["hora"] = v["fecha"].dt.hour
    v["mes"] = v["fecha"].dt.to_period("M").astype(str)
    return v


def votaciones_del_dia(df: pd.DataFrame, fecha) -> pd.DataFrame:
    f = pd.Timestamp(fecha).normalize()
    vot = marcar_disputadas(df.drop_duplicates("votacion_id"))
    return vot[vot["fecha"].dt.normalize() == f].sort_values("margen")


def ultimo_dia_con_votaciones(df: pd.DataFrame):
    return None if df.empty else df["fecha"].max().normalize()
