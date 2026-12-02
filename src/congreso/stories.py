"""Genera historias de Instagram (PNG 1080×1920) a partir de los datos.

    python -m congreso.stories                    # último día con votaciones
    python -m congreso.stories --fecha 2026-12-01 --out stories/
    python -m congreso.stories --data /tmp/demo_data   # con datos de prueba

Paleta: fondo oscuro; Sí = azul, No = naranjo (validados para daltonismo),
abstención y "no vota" en grises. Nunca se usa verde/rojo para no sugerir
"bueno/malo". Las zonas de 250 px arriba y abajo quedan libres para la UI de IG.
"""
from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import analysis as A  # noqa: E402
from . import store  # noqa: E402

W, H, DPI = 1080, 1920, 100
BG, INK, INK2, GRID = "#191919", "#efefef", "#9c9c9c", "#383838"
COL = {"Si": "#338ced", "No": "#e76624", "Abstencion": "#7a7a7a", "No vota": "#454545"}
ETQ = {"Si": "Sí", "No": "No", "Abstencion": "Abstención", "No vota": "No vota"}
SEQ = ["#383838", "#0e3d7e", "#1757ac", "#2370cd", "#338ced", "#6aabf1", "#9dc8f7"]
SAFE_TOP, SAFE_BOTTOM = 250 / H, 250 / H

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(f: pd.Timestamp) -> str:
    return f"{f.day} de {MESES[f.month - 1]} de {f.year}"


def lienzo(titulo: str, subtitulo: str = ""):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    y = 1 - SAFE_TOP
    fig.text(0.07, y, "\n".join(textwrap.wrap(titulo, 22)), fontsize=46, fontweight="bold",
             va="top", color=INK, linespacing=1.1)
    if subtitulo:
        n = len(textwrap.wrap(titulo, 22))
        fig.text(0.07, y - 0.039 * n - 0.012, "\n".join(textwrap.wrap(subtitulo, 44)),
                 fontsize=24, va="top", color=INK2, linespacing=1.3)
    return fig


def firma(fig, cfg: dict, extra: str = ""):
    cuenta = cfg.get("cuenta_ig", "")
    txt = "Fuente: Datos Abiertos, Cámara de Diputadas y Diputados de Chile"
    if extra:
        txt = extra + "\n" + txt
    if cuenta:
        fig.text(0.07, SAFE_BOTTOM - 0.005, cuenta, fontsize=22, color=INK, va="top", fontweight="bold")
    fig.text(0.07, SAFE_BOTTOM + 0.005, txt, fontsize=17, color=INK2, va="bottom", linespacing=1.4)


def _ax(fig, rect):
    ax = fig.add_axes(rect, facecolor=BG)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, labelsize=20)
    return ax


def guardar(fig, out: Path, nombre: str) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{nombre}.png"
    fig.savefig(p, dpi=DPI, facecolor=BG)
    plt.close(fig)
    return p


# --------------------------------------------------------------- 1. resumen del día
def historia_resumen_dia(df, fecha, out, cfg):
    dia = A.votaciones_del_dia(df, fecha)
    n = len(dia)
    aprob = (dia["resultado"].str.startswith("Aprob")).mean() if n else 0
    unan = dia["unanime"].mean() if n else 0
    disp = int(dia["disputada"].sum()) if n else 0
    fig = lienzo("Hoy en la Sala de la Cámara", fecha_es(fecha))
    cifras = [(f"{n}", "votaciones"), (f"{aprob:.0%}", "aprobadas"),
              (f"{unan:.0%}", "sin votos en contra\nni abstenciones"), (f"{disp}", "disputadas\n(la minoría sacó ≥10%)")]
    for i, (num, lab) in enumerate(cifras):
        y = 0.64 - i * 0.12
        fig.text(0.07, y, num, fontsize=92, fontweight="bold", color=INK, va="center")
        fig.text(0.50, y, lab, fontsize=28, color=INK2, va="center", linespacing=1.2)
    if n:
        top = dia.iloc[0]
        fig.text(0.07, 0.19, "La más reñida:", fontsize=24, color=INK2)
        fig.text(0.07, 0.175, f"{top['descripcion']}  ·  {int(top['total_si'])} a {int(top['total_no'])}",
                 fontsize=26, color=INK, fontweight="bold", va="top")
    firma(fig, cfg)
    return guardar(fig, out, f"{fecha.date()}_1_resumen")


# --------------------------------------------------------------- 2. votación destacada
def historia_votacion(df, votacion_id, out, cfg, nombre_proyecto=None, sufijo="2_votacion"):
    v = df[df["votacion_id"] == votacion_id]
    h = v.iloc[0]
    pp = A.posicion_partidos(v)
    pp["total"] = pp[["Si", "No", "Abstencion", "No vota"]].sum(axis=1)
    pp = pp[pp["total"] >= 2].copy()
    pp["share_si"] = pp["Si"] / pp["total"]
    pp = pp.sort_values(["share_si", "total"]).reset_index(drop=True)
    titulo = f"{h['resultado']}: {int(h['total_si'])} a {int(h['total_no'])}"
    sub = nombre_proyecto or h["descripcion"]
    sub = textwrap.shorten(str(sub), 150, placeholder="…")
    fig = lienzo(titulo, f"{h['descripcion']} · {fecha_es(h['fecha'])}\n{sub}" if nombre_proyecto else sub)
    # leyenda arriba del gráfico
    xs = 0.07
    for k in ["Si", "No", "Abstencion", "No vota"]:
        fig.patches.append(plt.Rectangle((xs, 0.655), 0.022, 0.0125, color=COL[k], transform=fig.transFigure))
        fig.text(xs + 0.03, 0.661, ETQ[k], fontsize=21, va="center", color=INK)
        xs += 0.06 + 0.017 * len(ETQ[k])
    ax = _ax(fig, [0.25, 0.20, 0.68, 0.43])
    left = np.zeros(len(pp))
    for k in ["Si", "No", "Abstencion", "No vota"]:
        ax.barh(pp.index, pp[k], left=left, color=COL[k], height=0.7, edgecolor=BG, linewidth=2)
        left += pp[k].values
    ax.set_yticks(pp.index, pp["partido"], fontsize=21, color=INK)
    for i, r in pp.iterrows():
        ax.text(r["total"] + 0.3, i, f"{int(r['Si'])}–{int(r['No'])}", va="center", fontsize=18, color=INK2)
    ax.set_xlim(0, pp["total"].max() * 1.18)
    ax.set_xticks([])
    firma(fig, cfg, "Votos por partido (Sí–No). Partido según militancia registrada a la fecha.")
    return guardar(fig, out, f"{h['fecha'].date()}_{sufijo}")


# --------------------------------------------------------------- 3. cohesión
def historia_cohesion(df, out, cfg, etiqueta):
    c = A.cohesion(df).drop(index="Sin dato", errors="ignore").sort_values("cohesion")
    fig = lienzo("¿Qué partidos votan en bloque?",
                 f"Índice de cohesión en votaciones disputadas · {etiqueta}")
    ax = _ax(fig, [0.25, 0.22, 0.66, 0.50])
    ax.barh(range(len(c)), c["cohesion"], color=COL["Si"], height=0.62)
    ax.set_yticks(range(len(c)), c.index, fontsize=22, color=INK)
    for i, val in enumerate(c["cohesion"]):
        ax.text(val + 0.01, i, f"{val:.2f}", va="center", fontsize=20, color=INK)
    ax.set_xlim(0, 1.12)
    ax.set_xticks([0, 0.5, 1]); ax.xaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
    firma(fig, cfg, "1 = todos votan igual · 0 = el partido se divide en mitades.\n"
                    "Disputada: la minoría (Sí o No) obtuvo al menos 10% de los votos.")
    return guardar(fig, out, "cohesion")


# --------------------------------------------------------------- 4. quién vota con quién
def historia_acuerdo(df, out, cfg, etiqueta):
    m = A.acuerdo_partidos(df)
    pos = A.mapa_ideologico(df)
    if not pos.empty:  # ordenar partidos por su posición media para que se vean los bloques
        orden = pos.groupby("partido")["eje1"].mean().sort_values().index
        orden = [p for p in orden if p in m.index] + [p for p in m.index if p not in set(orden)]
        m = m.loc[orden, orden]
    fig = lienzo("¿Quién vota con quién?",
                 f"% de votaciones disputadas en que la mayoría de ambos partidos votó igual · {etiqueta}")
    ax = _ax(fig, [0.17, 0.24, 0.78, 0.44])
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq", SEQ[1:])
    vals = m.values.astype(float)
    np.fill_diagonal(vals, np.nan)
    ax.imshow(vals, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    n = len(m)
    ax.set_xticks(range(n), m.columns, rotation=90, fontsize=17, color=INK)
    ax.set_yticks(range(n), m.index, fontsize=17, color=INK)
    if n <= 14:
        for i in range(n):
            for j in range(n):
                if i != j and not np.isnan(vals[i, j]):
                    ax.text(j, i, f"{vals[i, j]*100:.0f}", ha="center", va="center", fontsize=13,
                            color=BG if vals[i, j] > 0.7 else INK)
    ax.set_xticks(np.arange(-.5, n), minor=True); ax.set_yticks(np.arange(-.5, n), minor=True)
    ax.grid(which="minor", color=BG, lw=2); ax.tick_params(which="minor", length=0)
    firma(fig, cfg, "Más oscuro = votan distinto · más claro = votan igual.")
    return guardar(fig, out, "acuerdo")


# --------------------------------------------------------------- 5. mapa ideológico
def historia_mapa(df, out, cfg, etiqueta):
    pos = A.mapa_ideologico(df)
    if pos.empty:
        return None
    orden = pos.groupby("partido")["eje1"].median().sort_values().index.tolist()
    fig = lienzo("El mapa de la Cámara según sus votos",
                 f"Cada punto es un diputado/a. Posición estimada solo con votaciones disputadas · {etiqueta}")
    ax = _ax(fig, [0.20, 0.24, 0.74, 0.46])
    rng = np.random.default_rng(0)
    for i, p in enumerate(orden):
        x = pos.loc[pos["partido"] == p, "eje1"]
        ax.scatter(x, i + rng.uniform(-0.18, 0.18, len(x)), s=95, color=COL["Si"],
                   edgecolor=BG, linewidth=2, alpha=0.9, zorder=3)
        ax.plot([x.median()] * 2, [i - 0.32, i + 0.32], color=INK, lw=2.5, zorder=4)
    ax.set_yticks(range(len(orden)), orden, fontsize=20, color=INK)
    ax.set_xticks([]); ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
    et = cfg.get("etiquetas_eje") or {}
    lo, hi = et.get("negativo") or "", et.get("positivo") or ""
    if lo or hi:
        ax.set_xlabel(f"← {lo}" + " " * 30 + f"{hi} →", fontsize=20)
    var = pos.attrs.get("varianza_explicada", [np.nan])[0]
    firma(fig, cfg, f"Línea blanca = mediana del partido. El eje resume\n"
                    f"el {var:.0%} de la variación en los votos (análisis de componentes principales).")
    return guardar(fig, out, "mapa")


# --------------------------------------------------------------- 6. tiempos
def historia_tiempos(data, out, cfg):
    t = A.tiempos_tramitacion(data)
    if t.empty:
        return None
    d = t["dias_a_primera_votacion"].dropna()
    d = d[d >= 0]
    if d.empty:
        return None
    med = d.median()
    fig = lienzo("¿Cuánto tarda un proyecto en llegar a votarse?",
                 "Días desde su ingreso hasta su primera votación en la Sala de la Cámara")
    fig.text(0.07, 0.62, f"{med:.0f} días", fontsize=120, fontweight="bold", color=INK, va="center")
    fig.text(0.07, 0.565, "es la mediana: la mitad de los proyectos tarda más", fontsize=26, color=INK2, va="center")
    ax = _ax(fig, [0.09, 0.24, 0.84, 0.27])
    ax.hist(d, bins=np.arange(0, d.quantile(0.97) + 60, 60), color=COL["Si"], edgecolor=BG, linewidth=2)
    ax.axvline(med, color=INK, lw=2, ls="--")
    ax.set_xlabel("días (barras de 60 días)", fontsize=20)
    ax.set_yticks([]); ax.tick_params(labelsize=18)
    firma(fig, cfg, f"Basado en {len(d)} proyectos con votación en Sala.")
    return guardar(fig, out, "tiempos")


def generar(data: Path = store.DATA, out: Path = Path("stories"), fecha: str | None = None) -> list[Path]:
    cfg = A.config()
    df = A.cargar(data)
    f = pd.Timestamp(fecha) if fecha else A.ultimo_dia_con_votaciones(df)
    hechos = []
    dia = A.votaciones_del_dia(df, f)
    out_dia = out / str(f.date())
    hechos.append(historia_resumen_dia(df, f, out_dia, cfg))
    if not dia.empty:
        proys = store.read("proyectos", data)
        nombres = dict(zip(proys.get("boletin", []), proys.get("nombre", [])))
        top = dia.iloc[0]
        hechos.append(historia_votacion(df, top["votacion_id"], out_dia, cfg, nombres.get(top["boletin"])))
    # Historias de contexto: últimos 90 días
    reciente = df[df["fecha"] >= f - pd.Timedelta(days=90)]
    et = "últimos 90 días"
    hechos += [historia_cohesion(reciente, out_dia, cfg, et), historia_acuerdo(reciente, out_dia, cfg, et),
               historia_mapa(reciente, out_dia, cfg, et), historia_tiempos(data, out_dia, cfg)]
    return [h for h in hechos if h]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=store.DATA)
    ap.add_argument("--out", type=Path, default=Path("stories"))
    ap.add_argument("--fecha")
    a = ap.parse_args()
    for p in generar(a.data, a.out, a.fecha):
        print(p)


if __name__ == "__main__":
    main()
