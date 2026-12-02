"""Historias de Instagram (PNG 1080×1920). Cada una lleva una frase-conclusión arriba,
el gráfico al medio y la definición + fuente abajo.

    python -m congreso.stories                         # último día con votaciones, todas
    python -m congreso.stories --solo diarias          # solo resumen + votación destacada
    python -m congreso.stories --data /tmp/demo_data --marca "DATOS DE PRUEBA"
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from . import analysis as A
from . import graficos as G
from . import store

pct = lambda x: f"{x:.0%}"  # noqa: E731


def _barras_h(ax, etiquetas, valores, colores, fmt=pct, xmax=None, tam=20):
    y = np.arange(len(valores))
    ax.barh(y, valores, color=colores, height=0.66)
    ax.set_yticks(y, etiquetas, fontsize=tam, color=G.INK)
    xmax = xmax or (max(valores) * 1.2 if len(valores) else 1)
    for i, v in enumerate(valores):
        ax.text(v + xmax * 0.015, i, fmt(v), va="center", fontsize=tam - 1, color=G.INK)
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    ax.invert_yaxis()


def _leyenda_bloques(fig, bloques, y):
    col = G.colores_bloque(bloques)
    presentes = [b for b in list(col) if b in set(bloques)]
    return G.leyenda_fila(fig, [(A.bloque_corto(b), col[b]) for b in presentes], y, tam=18)


# ------------------------------------------------------------------ 1. resumen del día
def _periodo(c):
    v = A.marcar_disputadas(c["df"].drop_duplicates("votacion_id"))
    return v[(v["fecha"] >= c["desde"]) & (v["fecha"] < c["fecha"] + pd.Timedelta(days=1))].sort_values("margen")


def resumen_dia(c):
    dia = _periodo(c)
    n = len(dia)
    aprob = dia["resultado"].fillna("").str.startswith("Aprob").mean() if n else 0
    disp = int(dia["disputada"].sum()) if n else 0
    concl = (f"{disp} de {n} votaciones dividieron a la Sala" if n else "No hubo votaciones en Sala")
    sem = c["desde"] < c["fecha"]
    fig = G.lienzo("Esta semana en la Cámara" if sem else "Hoy en la Cámara",
                   f"Del {G.fecha_es(c['desde'])} al {G.fecha_es(c['fecha'])}" if sem else G.fecha_es(c["fecha"]),
                   concl, c["marca"])
    cifras = [(f"{n}", "votaciones en Sala"), (pct(aprob), "se aprobaron"),
              (pct(dia["unanime"].mean() if n else 0), "sin votos en contra\nni abstenciones"),
              (f"{disp}", "disputadas\n(la minoría sacó ≥10%)")]
    y0 = c_y = fig._y_libre - 0.06
    for i, (num, lab) in enumerate(cifras):
        y = y0 - i * 0.105
        fig.text(0.07, y, num, fontsize=84, fontweight="bold", va="center")
        fig.text(0.47, y, lab, fontsize=27, color=G.INK2, va="center", linespacing=1.2)
    if n:
        temas = dia["boletin"].map(A.tema_de).value_counts().head(3)
        fig.text(0.07, c_y - 4 * 0.105 + 0.01, "Temas del día: " + " · ".join(temas.index), fontsize=22, color=G.INK2)
    G.firma(fig)
    return G.guardar(fig, c["out"], "01_resumen_dia")


# ------------------------------------------------------------------ 2. votación destacada
def votacion_destacada(c):
    dia = _periodo(c)
    if dia.empty:
        return None
    top = dia.iloc[0]
    v = c["df"][c["df"]["votacion_id"] == top["votacion_id"]]
    pp = A.posicion_grupo(v, "partido")
    pp["total"] = pp[["Si", "No", "Abstencion", "No vota"]].sum(axis=1)
    pp = pp[(pp["total"] >= 2) & (pp["partido"] != "Sin dato")].copy()
    pp["share_si"] = pp["Si"] / pp["total"]
    pp = pp.sort_values(["share_si", "total"], ascending=[False, False]).reset_index(drop=True)
    nombre = c["nombres"].get(top["boletin"]) or top["descripcion"]
    a_favor = pp.loc[pp["posicion"] == "Si", "partido"].tolist()
    en_contra = pp.loc[pp["posicion"] == "No", "partido"].tolist()
    concl = (f"A favor: {', '.join(a_favor[:5]) or '—'}. En contra: {', '.join(en_contra[:5]) or '—'}")
    fig = G.lienzo(f"{top['resultado']} {int(top['total_si'])} a {int(top['total_no'])}",
                   f"{str(nombre)[:140]} · {top['descripcion']} · tema: {A.tema_de(top['boletin'])}",
                   concl, c["marca"])
    yl = G.leyenda_fila(fig, [(G.VOTO_ETQ[k], G.VOTO[k]) for k in G.VOTO], fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig, margen_izq=0.27, ancho=0.62))
    left = np.zeros(len(pp))
    for k in G.VOTO:
        ax.barh(pp.index, pp[k], left=left, color=G.VOTO[k], height=0.68, edgecolor=G.BG, linewidth=2)
        left += pp[k].values
    ax.set_yticks(pp.index, pp["partido"], fontsize=20, color=G.INK)
    for i, r in pp.iterrows():
        ax.text(r["total"] + 0.4, i, f"{int(r['Si'])}–{int(r['No'])}", va="center", fontsize=18, color=G.INK2)
    ax.set_xlim(0, pp["total"].max() * 1.22)
    ax.set_xticks([])
    ax.invert_yaxis()
    G.firma(fig, "Votos de cada partido (Sí–No), según militancia a la fecha.")
    return G.guardar(fig, c["out"], "02_votacion_destacada")


# ------------------------------------------------------------------ 3–4. ranking Sí / No
def ranking_voto(c, opcion="No", n=10):
    pv = A.perfil_voto(c["rec"], "parlamentario", solo_disputadas=True, min_votaciones=15)
    if pv.empty:
        return None
    col = "pct_no" if opcion == "No" else "pct_si"
    t = pv.sort_values(col, ascending=False).head(n)
    colmap = G.colores_bloque(pv["bloque"].dropna())
    etq = [f"{i}  ({p})" for i, p in zip(t.index, t["partido"])]
    prom = pv[col].mean()
    fig = G.lienzo(f"Quiénes votan más {'«No»' if opcion == 'No' else '«Sí»'}",
                   f"% de votos {opcion} sobre sus votos emitidos, solo en votaciones disputadas · {c['etq']}",
                   f"{t.index[0]} ({t['partido'].iloc[0]}) votó {opcion} el {pct(t[col].iloc[0])} de las veces. "
                   f"Promedio de la Cámara: {pct(prom)}", c["marca"])
    yl = _leyenda_bloques(fig, t["bloque"].fillna("Sin bloque"), fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig, margen_izq=0.42, ancho=0.48))
    _barras_h(ax, etq, t[col].values, [colmap.get(b, G.GRIS) for b in t["bloque"].fillna("Sin bloque")],
              xmax=1.08, tam=18)
    ax.axvline(prom, color=G.INK2, ls=":", lw=1.5)
    G.firma(fig, "Disputada: la minoría (Sí o No) obtuvo ≥10% de los votos. Mín. 15 votaciones.")
    return G.guardar(fig, c["out"], f"0{3 if opcion == 'No' else 4}_ranking_{opcion.lower()}")


# ------------------------------------------------------------------ 5. cohesión
def cohesion(c):
    co = A.cohesion(c["rec"], "partido").join(
        c["rec"].drop_duplicates("diputado_id").groupby("partido")["bloque"].agg(lambda s: s.mode().iat[0]))
    if co.empty:
        return None
    colmap = G.colores_bloque(co["bloque"])
    fig = G.lienzo("¿Qué partidos votan en bloque?",
                   f"Cohesión interna en votaciones disputadas · {c['etq']}",
                   f"{co.index[0]} es el más disciplinado ({co['cohesion'].iloc[0]:.2f}); "
                   f"{co.index[-1]} el más dividido ({co['cohesion'].iloc[-1]:.2f})", c["marca"])
    yl = _leyenda_bloques(fig, co["bloque"], fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig))
    _barras_h(ax, [f"{p} ({int(m)})" for p, m in zip(co.index, co["miembros"])], co["cohesion"].values,
              [colmap[b] for b in co["bloque"]], fmt=lambda v: f"{v:.2f}", xmax=1.15)
    G.firma(fig, "Índice de Rice: 1 = todos votan igual · 0 = mitad y mitad. Entre paréntesis: n.º de diputados.")
    return G.guardar(fig, c["out"], "05_cohesion_partidos")


# ------------------------------------------------------------------ 6. acuerdo entre bloques
def acuerdo_bloques(c):
    m = A.acuerdo(c["rec"], "bloque")
    if m.empty or len(m) < 2:
        return None
    orden = [b for b in G.colores_bloque(m.index) if b in m.index]
    m = m.loc[orden, orden]
    vals = m.values.astype(float).copy()
    np.fill_diagonal(vals, np.nan)
    i, j = np.unravel_index(np.nanargmax(vals), vals.shape)
    k, l_ = np.unravel_index(np.nanargmin(vals), vals.shape)
    cb = A.bloque_corto
    fig = G.lienzo("¿Qué bloques votan juntos?",
                   f"% de votaciones disputadas en que la mayoría de ambos bloques votó igual · {c['etq']}",
                   f"Más cercanos: {cb(m.index[i])} y {cb(m.index[j])} ({vals[i, j]:.0%}). "
                   f"Más lejanos: {cb(m.index[k])} y {cb(m.index[l_])} ({vals[k, l_]:.0%})", c["marca"])
    ax = G.ejes(fig, G.zona_grafico(fig, abajo=0.25, margen_izq=0.27, ancho=0.66))
    cmap = LinearSegmentedColormap.from_list("seq", ["#0e3d7e", "#1757ac", "#2370cd", "#338ced", "#6aabf1",
                                                     "#9dc8f7"]).with_extremes(bad=G.BG)
    ax.imshow(np.ma.masked_invalid(vals), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    n = len(m)
    nombres = [cb(x) for x in m.index]
    ax.set_xticks(range(n), nombres, rotation=40, ha="right", fontsize=17, color=G.INK)
    ax.set_yticks(range(n), nombres, fontsize=17, color=G.INK)
    for a in range(n):
        for b in range(n):
            if a != b and not np.isnan(vals[a, b]):
                ax.text(b, a, f"{vals[a, b]:.0%}", ha="center", va="center", fontsize=21, fontweight="bold",
                        color=G.BG if vals[a, b] > 0.65 else G.INK)
    ax.set_xticks(np.arange(-.5, n), minor=True)
    ax.set_yticks(np.arange(-.5, n), minor=True)
    ax.grid(which="minor", color=G.BG, lw=3)
    ax.tick_params(which="minor", length=0)
    G.firma(fig, "Más claro = votan más parecido. Bloque = pacto electoral 2025.")
    return G.guardar(fig, c["out"], "06_acuerdo_bloques")


# ------------------------------------------------------------------ 7. mapa
def mapa(c):
    ndisp = len(A._ids_disputadas(c["rec"]))
    pos = A.mapa_ideologico(c["rec"], min_votos=min(30, max(5, ndisp // 3)))
    if pos.empty:
        return None
    pos = pos[pos["partido"] != "Sin dato"]
    orden = pos.groupby("partido")["eje1"].median().sort_values().index.tolist()
    colmap = G.colores_bloque(pos["bloque"].fillna("Sin bloque"))
    var = pos.attrs.get("varianza_explicada", [np.nan])[0]
    fig = G.lienzo("El mapa de la Cámara según cómo vota",
                   f"Cada punto es un diputado/a, ubicado solo según con quién coincide al votar · {c['etq']}",
                   f"Los partidos de los extremos: {orden[0]} y {orden[-1]}", c["marca"])
    yl = _leyenda_bloques(fig, pos["bloque"].fillna("Sin bloque"), fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig, margen_izq=0.22, ancho=0.72))
    rng = np.random.default_rng(0)
    for i, p in enumerate(orden):
        s = pos[pos["partido"] == p]
        ax.scatter(s["eje1"], i + rng.uniform(-0.2, 0.2, len(s)), s=90,
                   c=[colmap.get(b, G.GRIS) for b in s["bloque"].fillna("Sin bloque")],
                   edgecolor=G.BG, linewidth=1.5, zorder=3)
        ax.plot([s["eje1"].median()] * 2, [i - 0.34, i + 0.34], color=G.INK, lw=2.5, zorder=4)
    ax.set_yticks(range(len(orden)), orden, fontsize=19, color=G.INK)
    ax.set_xticks([])
    ax.yaxis.grid(True, color=G.GRID, lw=1)
    ax.set_axisbelow(True)
    et = A.config().get("etiquetas_eje") or {}
    if et.get("negativo") or et.get("positivo"):
        ax.set_xlabel(f"← {et.get('negativo', '')}" + " " * 30 + f"{et.get('positivo', '')} →", fontsize=19)
    G.firma(fig, f"Línea blanca = mediana del partido. El eje resume el {var:.0%} de la variación\n"
                 "en los votos (componentes principales). No es una etiqueta izquierda/derecha.")
    return G.guardar(fig, c["out"], "07_mapa")


# ------------------------------------------------------------------ 8. temas × bloque
def temas_bloques(c):
    t = A.tema_por_grupo(c["rec"], "bloque", min_votaciones=4)
    if t.empty:
        return None
    orden = [b for b in G.colores_bloque(t.columns) if b in t.columns]
    t = t[orden].dropna(how="all")
    t = t.loc[t.std(axis=1).sort_values(ascending=False).index].head(9)
    tema_div = t.index[0]
    fig = G.lienzo("¿Qué temas apoya cada bloque?",
                   f"% de votos Sí de cada bloque por tema, en votaciones disputadas · {c['etq']}",
                   f"Donde más se separan: {tema_div}", c["marca"])
    ax = G.ejes(fig, G.zona_grafico(fig, abajo=0.25, margen_izq=0.33, ancho=0.62))
    cmap = LinearSegmentedColormap.from_list("div", G.DIVERGENTE)
    vals = t.values.astype(float)
    ax.imshow(np.ma.masked_invalid(vals), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(t.shape[1]), [A.bloque_corto(b) for b in t.columns], rotation=40, ha="right",
                  fontsize=16, color=G.INK)
    ax.set_yticks(range(t.shape[0]), t.index, fontsize=18, color=G.INK)
    for a in range(t.shape[0]):
        for b in range(t.shape[1]):
            if not np.isnan(vals[a, b]):
                ax.text(b, a, f"{vals[a, b]:.0%}", ha="center", va="center", fontsize=17, fontweight="bold")
    ax.set_xticks(np.arange(-.5, t.shape[1]), minor=True)
    ax.set_yticks(np.arange(-.5, t.shape[0]), minor=True)
    ax.grid(which="minor", color=G.BG, lw=3)
    ax.tick_params(which="minor", length=0)
    G.firma(fig, "Azul = mayoría Sí · rojo = mayoría No · gris = 50/50. Tema según el código del boletín.")
    return G.guardar(fig, c["out"], "08_temas_bloques")


# ------------------------------------------------------------------ 9. asistencia
def asistencia(c, n=10):
    a = A.asistencia(c["data"], desde=c["fecha"] - pd.Timedelta(days=90))
    if a.empty:
        return None
    a = a[a["sesiones"] >= 5]
    t = a.sort_values(["asistencia", "ausencias_sin_justificar"], ascending=[True, False]).head(n)
    colmap = G.colores_bloque(a["bloque"].fillna("Sin bloque"))
    prom = a["asistencia"].mean()
    fig = G.lienzo("¿Quiénes faltan más a la Sala?",
                   f"% de sesiones a las que asistió · {c['etq']}",
                   f"Asistencia promedio: {pct(prom)}. {int(a['ausencias_sin_justificar'].sum())} "
                   "ausencias sin justificación en el periodo", c["marca"])
    yl = _leyenda_bloques(fig, t["bloque"].fillna("Sin bloque"), fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig, margen_izq=0.42, ancho=0.48))
    _barras_h(ax, [f"{p}  ({q})" for p, q in zip(t["parlamentario"], t["partido"])], t["asistencia"].values,
              [colmap.get(b, G.GRIS) for b in t["bloque"].fillna("Sin bloque")], xmax=1.12, tam=18)
    for i, s in enumerate(t["ausencias_sin_justificar"]):
        ax.text(1.12, i, f"{int(s)} s/j", va="center", ha="right", fontsize=15, color=G.INK2)
    G.firma(fig, "s/j = ausencias sin justificación registrada (licencias y misiones oficiales sí justifican).")
    return G.guardar(fig, c["out"], "09_asistencia")


# ------------------------------------------------------------------ 10. cuellos de botella
def tiempos_tema(c):
    p = A.proyectos_enriquecidos(c["data"])
    cb = A.cuellos_de_botella(p)
    cb = cb[cb["proyectos"] >= 3].head(10)
    if cb.empty:
        return None
    med = p.loc[p["dias_a_primera_votacion"] >= 0, "dias_a_primera_votacion"].median()
    fig = G.lienzo("¿Dónde se atascan los proyectos?",
                   "Mediana de días desde que ingresa un proyecto hasta su primera votación en Sala, por tema",
                   f"Lo más lento: {cb.index[0]} ({cb['mediana_dias_a_sala'].iloc[0]:.0f} días). "
                   f"Mediana general: {med:.0f} días", c["marca"])
    ax = G.ejes(fig, G.zona_grafico(fig, margen_izq=0.38, ancho=0.52))
    _barras_h(ax, [f"{t} ({int(n)})" for t, n in zip(cb.index, cb["proyectos"])],
              cb["mediana_dias_a_sala"].values, [G.PALETA[0]] * len(cb), fmt=lambda v: f"{v:.0f} d", tam=19)
    ax.axvline(med, color=G.INK2, ls=":", lw=1.5)
    G.firma(fig, "Entre paréntesis: n.º de proyectos. Solo proyectos que ya tuvieron votación en Sala.")
    return G.guardar(fig, c["out"], "10_tiempos_tema")


# ------------------------------------------------------------------ 11. edad y zona
def edad_zona(c):
    pe = A.perfil_voto(c["rec"], "rango_edad", solo_disputadas=True, min_votaciones=1)
    pz = A.perfil_voto(c["rec"], "zona", solo_disputadas=True, min_votaciones=1)
    if pe.empty or pz.empty:
        return None
    ter = A._yaml("territorio.yaml")
    pe = pe.reindex([r[2] for r in ter.get("rangos_edad", [])]).dropna(how="all")
    pz = pz.reindex(ter.get("zonas_orden", list(pz.index))).dropna(how="all")
    fig = G.lienzo("¿Votan distinto por edad o por zona?",
                   f"Participación y % de votos No en votaciones disputadas · {c['etq']}",
                   f"Rango que más vota No: {pe['pct_no'].idxmax()} ({pct(pe['pct_no'].max())}). "
                   f"Zona: {pz['pct_no'].idxmax()} ({pct(pz['pct_no'].max())})", c["marca"])
    top = fig._y_libre - 0.03
    alto = (top - 0.25) / 2 - 0.04
    for k, (tabla, tit) in enumerate([(pe, "Por rango etario"), (pz, "Por zona del distrito")]):
        y0 = top - (k + 1) * alto - k * 0.06
        fig.text(0.07, y0 + alto + 0.012, tit, fontsize=24, fontweight="bold")
        ax = G.ejes(fig, [0.25, y0, 0.66, alto])
        _barras_h(ax, list(tabla.index), tabla["pct_no"].values, [G.VOTO["No"]] * len(tabla), xmax=0.95)
        for i, part in enumerate(tabla["participacion"]):
            ax.text(0.95, i, f"particip. {pct(part)}", va="center", ha="right", fontsize=16, color=G.INK2)
    G.firma(fig, "Edad a hoy. Zona según el distrito: Norte, Centro, RM, Sur, Austral.")
    return G.guardar(fig, c["out"], "11_edad_zona")


# ------------------------------------------------------------------ 12. trabajo vs gasto
def trabajo_gasto(c):
    pr = A.productividad(c["data"], c["df"])
    if "gasto_mensual_prom" not in pr or pr["gasto_mensual_prom"].isna().all():
        return None
    pr = pr.dropna(subset=["gasto_mensual_prom", "participacion"])
    colmap = G.colores_bloque(pr["bloque"].fillna("Sin bloque"))
    med_g = pr["gasto_mensual_prom"].median()
    fig = G.lienzo("Lo que gastan vs. lo que votan",
                   "Gasto operacional mensual promedio vs. % de votaciones en que participó",
                   f"Gasto mediano: ${med_g/1e6:.1f} millones al mes por diputado/a, además de la dieta", c["marca"])
    yl = _leyenda_bloques(fig, pr["bloque"].fillna("Sin bloque"), fig._y_libre - 0.01)
    fig._y_libre = yl - 0.012
    ax = G.ejes(fig, G.zona_grafico(fig, abajo=0.27, margen_izq=0.16, ancho=0.76))
    ax.scatter(pr["gasto_mensual_prom"] / 1e6, pr["participacion"], s=80, edgecolor=G.BG, linewidth=1.5,
               c=[colmap.get(b, G.GRIS) for b in pr["bloque"].fillna("Sin bloque")], zorder=3)
    ax.axvline(med_g / 1e6, color=G.INK2, ls=":", lw=1.2)
    ax.axhline(pr["participacion"].median(), color=G.INK2, ls=":", lw=1.2)
    extremos = pd.concat([pr.nlargest(2, "gasto_mensual_prom"), pr.nsmallest(2, "participacion")]).drop_duplicates("diputado_id")
    for _, r in extremos.iterrows():
        der = r["gasto_mensual_prom"] > med_g
        ax.annotate(f"{r['parlamentario']} ({r['partido']})", (r["gasto_mensual_prom"] / 1e6, r["participacion"]),
                    xytext=(-10 if der else 10, 10), textcoords="offset points", fontsize=15, color=G.INK,
                    ha="right" if der else "left")
    ax.set_xlabel("gasto operacional mensual (millones de $)", fontsize=18)
    ax.set_ylabel("participación en votaciones", fontsize=18)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(True, color=G.GRID, lw=1)
    ax.set_axisbelow(True)
    G.firma(fig, "Gastos: asignaciones para oficina, traslados, difusión, etc. (no incluye la dieta).",
            "Cámara de Diputadas y Diputados (datos abiertos y transparencia)")
    return G.guardar(fig, c["out"], "12_trabajo_gasto")


DIARIAS = [resumen_dia, votacion_destacada]
SEMANALES = [lambda c: ranking_voto(c, "No"), lambda c: ranking_voto(c, "Si"), cohesion, acuerdo_bloques,
             mapa, temas_bloques, asistencia, tiempos_tema, edad_zona, trabajo_gasto]


def contexto(data: Path, fecha=None, out=Path("stories"), marca=None, dias=90, dias_periodo=1) -> dict:
    df = A.cargar(data)
    f = pd.Timestamp(fecha).normalize() if fecha else A.ultimo_dia_con_votaciones(df)
    proys = store.read("proyectos", data)
    return {"df": df, "data": data, "fecha": f, "desde": f - pd.Timedelta(days=dias_periodo - 1), "marca": marca,
            "out": out / str(f.date()), "rec": df[df["fecha"] >= f - pd.Timedelta(days=dias)], "etq": f"últimos {dias} días",
            "nombres": dict(zip(proys.get("boletin", []), proys.get("nombre", [])))}


def generar(data: Path = store.DATA, out: Path = Path("stories"), fecha: str | None = None,
            solo: str = "todas", marca: str | None = None) -> list[Path]:
    c = contexto(data, fecha, out, marca)
    funcs = DIARIAS + (SEMANALES if solo == "todas" else [])
    hechos = []
    for f in funcs:
        try:
            p = f(c)
            if p:
                hechos.append(p)
        except Exception as e:  # una historia rota no debe impedir las demás
            print(f"[aviso] historia {getattr(f, '__name__', f)} falló: {e}")
    return hechos


def generar_semana(data: Path = store.DATA, out: Path = Path("stories"), fecha: str | None = None,
                   marca: str | None = None) -> list[Path]:
    """Paquete semanal para Instagram: resumen y votación destacada de los últimos 7 días;
    rankings y mapas con los últimos 30 días (más estables que una sola semana)."""
    c = contexto(data, fecha, out, marca, dias=30, dias_periodo=7)
    hechos = []
    for f in DIARIAS + SEMANALES:
        try:
            p = f(c)
            if p:
                hechos.append(p)
        except Exception as e:
            print(f"[aviso] historia {getattr(f, '__name__', f)} falló: {e}")
    return hechos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=store.DATA)
    ap.add_argument("--out", type=Path, default=Path("stories"))
    ap.add_argument("--fecha")
    ap.add_argument("--solo", choices=["todas", "diarias", "semana"], default="semana")
    ap.add_argument("--marca", default=None, help='Marca de agua, p. ej. "DATOS DE PRUEBA"')
    a = ap.parse_args()
    fn = (lambda: generar_semana(a.data, a.out, a.fecha, a.marca)) if a.solo == "semana" else (lambda: generar(a.data, a.out, a.fecha, a.solo, a.marca))
    for p in fn():
        print(p)


if __name__ == "__main__":
    main()
