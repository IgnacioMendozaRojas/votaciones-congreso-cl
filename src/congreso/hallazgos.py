"""Motor de hallazgos: detecta automáticamente lo más interesante de un periodo y lo
redacta como frases cortas, ordenadas por interés.

Cada detector devuelve hallazgos con:
    tipo, titulo (frase lista para publicar), detalle, puntaje (0–1), enlace, clave única
El puntaje mezcla rareza y magnitud; luego se eligen los mejores con diversidad
(máximo 2 del mismo tipo) y se guardan en data/hallazgos.csv como historial.

Para agregar un detector: escribir una función `det_x(ctx) -> list[dict]` y sumarla a DETECTORES.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

from . import analysis as A
from . import store


@dataclass
class Hallazgo:
    tipo: str
    titulo: str
    detalle: str
    puntaje: float
    enlace: str = ""
    clave: str = ""
    fecha: str = ""


def _bol_link(b):
    return f"proyecto/{b}.html" if isinstance(b, str) else ""


def _nombre_proy(ctx, b, desc=None, n=70):
    nom = ctx["nombres"].get(b) if isinstance(b, str) else None
    nom = nom or A.desc_legible(desc) or b or "una votación"
    nom = str(nom)
    return nom if len(nom) <= n else nom[: n - 1].rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------------- detectores
def det_renidas(ctx):
    v = ctx["vot"]
    v = v[v["disputada"] & (v["total_si"] + v["total_no"] >= 60)
          & ~A.desc_legible_serie(v["descripcion"]).isin(["Votación de trámite", "Cambio de trámite"])]
    out = []
    for _, r in v.nsmallest(3, "margen").iterrows():
        if r["margen"] > 8:
            continue
        b = r["boletin"]
        nom = _nombre_proy(ctx, b, r["descripcion"])
        if r["margen"] == 0:
            tit = f"Empate {int(r['total_si'])}–{int(r['total_no'])}, {str(r['resultado']).lower()}: {nom}"
        else:
            tit = (f"{r['resultado']} por solo {int(r['margen'])} voto{'s' if r['margen'] != 1 else ''}: "
                   f"{nom} ({int(r['total_si'])}–{int(r['total_no'])})")
        out.append(Hallazgo(
            "votacion_renida", tit,
            f"{A.tema_de(b) if isinstance(b, str) else r.get('tipo') or ''} · {r['fecha']:%d-%m}", 0.55 + 0.4 * (1 - r["margen"] / 8),
            _bol_link(b), f"renida-{r['votacion_id']}"))
    return out


def det_quorum(ctx):
    """Más votos a favor que en contra, pero rechazado. Dos causas distintas en los datos:
    - quórum simple: los votos a favor no superaron a en contra + abstenciones (así se comporta el
      99,8% de las votaciones de quórum simple de 2026: la abstención pesa como un voto en contra);
    - quórum especial (calificado, reforma constitucional, etc.): no alcanzó el mínimo exigido."""
    v = ctx["vot"]
    v = v[(v["total_si"] > v["total_no"]) & v["resultado"].fillna("").str.startswith("Rechaz")
          & ~A.desc_legible_serie(v["descripcion"]).isin(["Votación de trámite", "Cambio de trámite"])]
    out = []
    for _, r in v.head(2).iterrows():
        nom = _nombre_proy(ctx, r["boletin"], r["descripcion"])
        q = str(r.get("quorum") or "")
        if "simple" in q.lower():
            det = (f"Quórum simple: {int(r['total_si'])} a favor no superaron a {int(r['total_no'])} en contra "
                   f"+ {int(r['total_abstencion'])} {'abstención' if int(r['total_abstencion']) == 1 else 'abstenciones'}. "
                   "En la práctica, la abstención pesó como un voto en contra.")
        else:
            det = f"Necesitaba un quórum especial ({q}) y no lo alcanzó."
        out.append(Hallazgo("mas_favor_pero_rechazado",
                            f"Más votos a favor ({int(r['total_si'])}) que en contra ({int(r['total_no'])}), y aun así se rechazó: {nom}",
                            det, 0.85, _bol_link(r["boletin"]), f"quorum-{r['votacion_id']}"))
    return out


def det_bloque_dividido(ctx):
    d = ctx["df"]
    d = d[d["votacion_id"].isin(ctx["vot"].loc[ctx["vot"]["disputada"], "votacion_id"])]
    if d.empty:
        return []
    pp = A.posicion_grupo(d, "bloque")
    pp = pp[(pp["Si"] + pp["No"] >= 8) & ~pp["bloque"].isin(A.no_partidos())]
    pp = pp.merge(ctx["vot"][["votacion_id", "boletin", "descripcion"]], on="votacion_id")
    pp = pp[~A.desc_legible_serie(pp["descripcion"]).isin(["Votación de trámite", "Cambio de trámite"])]
    out = []
    for _, r in pp.nsmallest(2, "rice").iterrows():
        if r["rice"] > 0.5:
            continue
        out.append(Hallazgo(
            "bloque_dividido",
            f"{A.bloque_corto(r['bloque'])} se dividió: {int(r['Si'])} votaron a favor y {int(r['No'])} en contra en "
            f"{_nombre_proy(ctx, r['boletin'], r['descripcion'], 55)}",
            "Cohesión del bloque en esa votación: " + f"{r['rice']:.2f}", 0.6 + 0.35 * (1 - r["rice"] / 0.5),
            _bol_link(r["boletin"]), f"div-{r['votacion_id']}-{r['bloque']}"))
    return out


def det_alianzas(ctx):
    """Pares de bloques que en el periodo coincidieron mucho más (o menos) que en la línea base."""
    if ctx["df"]["votacion_id"].nunique() < 5:
        return []
    m_p = A.acuerdo(ctx["df"], "bloque")
    m_b = A.acuerdo(ctx["base"], "bloque")
    out = []
    comunes = [b for b in m_p.index if b in m_b.index]
    for i, a in enumerate(comunes):
        for b in comunes[i + 1:]:
            p, base = m_p.loc[a, b], m_b.loc[a, b]
            if pd.isna(p) or pd.isna(base) or abs(p - base) < 0.2:
                continue
            sube = p > base
            out.append(Hallazgo(
                "alianza_inusual",
                f"{A.bloque_corto(a)} y {A.bloque_corto(b)} votaron {'juntos' if sube else 'separados'} "
                f"más de lo habitual: {p:.0%} de coincidencia (normalmente {base:.0%})",
                "Votaciones disputadas del periodo vs. los 90 días previos", min(1, 0.5 + abs(p - base)),
                "", f"alianza-{a}-{b}-{ctx['etq_clave']}"))
    return out


def det_rebeldes(ctx):
    d = ctx["df"]
    if d.empty:
        return []
    dis = A.disciplina(d)
    dis = dis[(dis["veces"] >= 2) & (dis["tasa"] >= 0.25)]
    out = []
    for _, r in dis.sort_values(["veces", "tasa"], ascending=False).head(2).iterrows():
        out.append(Hallazgo(
            "voto_contra_partido",
            f"{r['nombre_corto']} ({r['partido']}) votó distinto a su partido {int(r['veces'])} veces",
            f"{r['tasa']:.0%} de sus votos en votaciones disputadas del periodo",
            min(0.9, 0.45 + 0.05 * r["veces"]), f"diputado/{int(r['diputado_id'])}.html",
            f"rebelde-{r['diputado_id']}-{ctx['etq_clave']}"))
    return out


def det_proyectos(ctx):
    """Proyectos que llegan a Sala tras una larga espera, leyes publicadas y mensajes rechazados."""
    p = ctx["proy"]
    if p.empty:
        return []
    out = []
    d0, d1 = ctx["desde"], ctx["hasta"]
    llega = p[(p["primera_votacion"] >= d0) & (p["primera_votacion"] <= d1 + pd.Timedelta(days=1))]
    umbral = p["dias_a_primera_votacion"].quantile(0.75)
    for _, r in llega[llega["dias_a_primera_votacion"] > umbral].nlargest(2, "dias_a_primera_votacion").iterrows():
        out.append(Hallazgo("espera_larga",
                            f"Tras {int(r['dias_a_primera_votacion'])} días en trámite, llegó a la Sala: "
                            f"{_nombre_proy(ctx, r['boletin'])}",
                            f"{r['tema']} · {r.get('tipo_iniciativa') or ''}", 0.7, _bol_link(r["boletin"]),
                            f"espera-{r['boletin']}"))
    pub = p[(p["fecha_publicacion"] >= d0) & (p["fecha_publicacion"] <= d1 + pd.Timedelta(days=1))]
    for _, r in pub.head(3).iterrows():
        dias = f" tras {int(r['dias_a_publicacion'])} días" if pd.notna(r.get("dias_a_publicacion")) else ""
        out.append(Hallazgo("nueva_ley", f"Nueva ley{dias}: {_nombre_proy(ctx, r['boletin'])}",
                            f"{r['tema']}", 0.8, _bol_link(r["boletin"]), f"ley-{r['boletin']}"))
    v = ctx["vot"]
    if "tipo_iniciativa" not in v:
        v = v.merge(p[["boletin", "tipo_iniciativa"]], on="boletin", how="left")
    rech = v[v["tipo_iniciativa"].fillna("").str.contains("Mensaje") & v["resultado"].fillna("").str.startswith("Rechaz")]
    for _, r in rech.head(2).iterrows():
        out.append(Hallazgo("mensaje_rechazado",
                            f"La Sala rechazó una votación de un proyecto del Ejecutivo: {_nombre_proy(ctx, r['boletin'], r['descripcion'])} "
                            f"({int(r['total_si'])}–{int(r['total_no'])})",
                            r["descripcion"], 0.75, _bol_link(r["boletin"]), f"msjrech-{r['votacion_id']}"))
    return out


def det_asistencia(ctx):
    a = store.read_anual("asistencia", ctx["data"])
    if a.empty:
        return []
    ses = store.read("sesiones", ctx["data"])
    a = a.merge(ses[["sesion_id", "inicio"]], on="sesion_id")
    a["inicio"] = pd.to_datetime(a["inicio"])
    per = a[(a["inicio"] >= ctx["desde"]) & (a["inicio"] < ctx["hasta"] + pd.Timedelta(days=1))]
    base = a[(a["inicio"] < ctx["desde"]) & (a["inicio"] >= ctx["desde"] - pd.Timedelta(days=90))]
    if per.empty or base.empty:
        return []
    tp, tb = per["asiste"].astype(bool).mean(), base["asiste"].astype(bool).mean()
    out = []
    if tp < tb - 0.04:
        out.append(Hallazgo("asistencia", f"La asistencia a la Sala bajó a {tp:.0%} (promedio de 90 días: {tb:.0%})",
                            f"{per['sesion_id'].nunique()} sesiones en el periodo", 0.55 + min(0.35, (tb - tp) * 3),
                            "", f"asis-{ctx['etq_clave']}"))
    sj = per[~per["asiste"].astype(bool) & per["justificacion"].isna()].groupby("diputado_id").size()
    sj = sj[sj >= 2].sort_values(ascending=False)
    if len(sj):
        dim = A.parlamentarios(ctx["data"]).set_index("diputado_id")
        did = sj.index[0]
        nom = dim.loc[did, "parlamentario"] if did in dim.index else did
        out.append(Hallazgo("ausencias", f"{nom} acumuló {int(sj.iloc[0])} ausencias sin justificar en el periodo",
                            f"{len(sj)} diputados con 2 o más", 0.5, f"diputado/{int(did)}.html",
                            f"aus-{did}-{ctx['etq_clave']}"))
    return out


def det_tema(ctx):
    v = ctx["vot"]
    if len(v) < 5:
        return []
    t = v["boletin"].map(A.tema_de).value_counts()
    t = t[~t.index.str.startswith(("Otro", "Sin"))]
    if t.empty:
        return []
    return [Hallazgo("tema_dominante", f"El tema que más se votó fue {t.index[0]}: {int(t.iloc[0])} de {len(v)} votaciones",
                     "", 0.35, "", f"tema-{ctx['etq_clave']}")]


DETECTORES = [det_quorum, det_renidas, det_bloque_dividido, det_alianzas, det_proyectos,
              det_rebeldes, det_asistencia, det_tema]


# ---------------------------------------------------------------------- orquestación
def contexto(data: Path, df_total: pd.DataFrame, desde, hasta, etq_clave: str) -> dict:
    desde, hasta = pd.Timestamp(desde).normalize(), pd.Timestamp(hasta).normalize()
    df_total = df_total[df_total["fecha"] >= A.periodo_desde()]
    m = (df_total["fecha"] >= desde) & (df_total["fecha"] < hasta + pd.Timedelta(days=1))
    df = df_total[m]
    base = df_total[(df_total["fecha"] < desde) & (df_total["fecha"] >= desde - pd.Timedelta(days=90))]
    vot = A.marcar_disputadas(df.drop_duplicates("votacion_id")) if not df.empty else df
    proys = store.read("proyectos", data)
    return {"data": data, "df": df, "base": base, "vot": vot, "desde": desde, "hasta": hasta,
            "etq_clave": etq_clave, "proy": A.proyectos_enriquecidos(data),
            "nombres": dict(zip(proys.get("boletin", []), proys.get("nombre", [])))}


def detectar(ctx, n: int = 5, max_por_tipo: int = 2) -> list[Hallazgo]:
    todos: list[Hallazgo] = []
    for det in DETECTORES:
        try:
            todos.extend(det(ctx))
        except Exception as e:  # un detector roto no bota el reporte
            print(f"[aviso] detector {det.__name__} falló: {e}")
    todos.sort(key=lambda h: h.puntaje, reverse=True)
    elegidos, cuenta, vistos = [], {}, set()
    for h in todos:
        if cuenta.get(h.tipo, 0) >= max_por_tipo:
            continue
        ref = h.clave.split("-")[1] if h.tipo in ("votacion_renida", "mas_favor_pero_rechazado", "bloque_dividido", "mensaje_rechazado") else None
        if ref and ref in vistos:  # una misma votación aparece una sola vez
            continue
        if ref:
            vistos.add(ref)
        cuenta[h.tipo] = cuenta.get(h.tipo, 0) + 1
        h.fecha = str(ctx["hasta"].date())
        elegidos.append(h)
        if len(elegidos) >= n:
            break
    return elegidos


def guardar(hallazgos: list[Hallazgo], data: Path = store.DATA) -> pd.DataFrame:
    if not hallazgos:
        return store.read("hallazgos", data)
    return store.upsert("hallazgos", [asdict(h) for h in hallazgos], data)


def historial(data: Path = store.DATA) -> pd.DataFrame:
    h = store.read("hallazgos", data)
    return h.sort_values(["fecha", "puntaje"], ascending=[False, False]) if not h.empty else h


def frase_seccion(hallazgos: list[Hallazgo], tipos: tuple) -> str:
    for h in hallazgos:
        if h.tipo in tipos:
            return h.titulo
    return ""

