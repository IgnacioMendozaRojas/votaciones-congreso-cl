"""Estilo común de gráficos (historias 1080×1920 y boletín web).

Reglas (validadas con un chequeo de daltonismo sobre fondo oscuro #191919):
- Sí = azul, No = naranjo, Abstención / No vota = grises. Nunca verde/rojo ("bueno/malo").
- Cada bloque tiene un color FIJO según `bloques_orden` (config/partidos.yaml): el color
  sigue al bloque, no a su lugar en un ranking. "Sin bloque" = gris.
- Siempre hay etiqueta de texto además del color.
"""
from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from . import analysis as A  # noqa: E402

BG, INK, INK2, GRID = "#191919", "#efefef", "#a8a8a8", "#383838"
VOTO = {"Si": "#338ced", "No": "#e76624", "Abstencion": "#7a7a7a", "No vota": "#454545"}
VOTO_ETQ = {"Si": "Sí", "No": "No", "Abstencion": "Abstención", "No vota": "No vota"}
PALETA = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#9887ef"]
GRIS = "#8a8a8a"
DIVERGENTE = ["#eb6263", "#a84a4b", "#383838", "#1f5fa8", "#338ced"]  # No-dominante … Sí-dominante

W, H, DPI = 1080, 1920, 100
SAFE = 250 / H  # zonas reservadas por la interfaz de Instagram (arriba y abajo)
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(f) -> str:
    return f"{f.day} de {MESES[f.month - 1]} de {f.year}"


def colores_bloque(bloques) -> dict:
    """Color estable por bloque: primero los de config en su orden, luego el resto alfabético."""
    orden = [b for b in A.bloques_orden() if b != "Sin bloque"]
    extra = sorted(b for b in set(bloques) if b not in orden and b not in ("Sin bloque", None))
    out = {b: PALETA[i % len(PALETA)] for i, b in enumerate(orden)}
    libres = [c for i, c in enumerate(PALETA) if not (i < len(orden) and orden[i] in set(bloques))]
    for i, b in enumerate(extra):  # bloques fuera de config toman los colores que no se usan
        out[b] = libres[i % len(libres)]
    out["Sin bloque"] = GRIS
    return out


def estilo():
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID})


def lienzo(titulo: str, subtitulo: str = "", conclusion: str = "", marca: str | None = None):
    """Historia vertical con título, bajada y una frase-conclusión destacada."""
    estilo()
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    y = 1 - SAFE
    tl = textwrap.wrap(titulo, 24)
    fig.text(0.07, y, "\n".join(tl), fontsize=44, fontweight="bold", va="top", linespacing=1.1)
    y -= 0.0365 * len(tl) + 0.012
    if subtitulo:
        sl = textwrap.wrap(subtitulo, 48)
        fig.text(0.07, y, "\n".join(sl), fontsize=22, va="top", color=INK2, linespacing=1.3)
        y -= 0.0165 * len(sl) + 0.012
    if conclusion:
        cl = textwrap.wrap(conclusion, 40)
        fig.patches.append(plt.Rectangle((0.07, y - 0.021 * len(cl) - 0.006), 0.006, 0.021 * len(cl),
                                         color=PALETA[0], transform=fig.transFigure))
        fig.text(0.09, y - 0.003, "\n".join(cl), fontsize=27, va="top", fontweight="bold", linespacing=1.25)
        y -= 0.021 * len(cl) + 0.02
    if marca:
        fig.text(0.5, 0.5, marca, fontsize=80, color="#ffffff", alpha=0.10, rotation=35,
                 ha="center", va="center", fontweight="bold", zorder=100)
    fig._y_libre = y  # dónde puede empezar el gráfico
    return fig


def firma(fig, nota: str = "", fuente: str = "Datos Abiertos de la Cámara de Diputadas y Diputados"):
    cuenta = A.config().get("cuenta_ig", "")
    lineas = [l for parte in nota.split("\n") for l in textwrap.wrap(parte, 92)] if nota else []
    txt = "\n".join(lineas + [f"Fuente: {fuente}"])
    fig.text(0.07, SAFE + 0.006, txt, fontsize=17, color=INK2, va="bottom", linespacing=1.4)
    if cuenta:
        fig.text(0.07, SAFE - 0.004, cuenta, fontsize=22, va="top", fontweight="bold")


def ejes(fig, rect):
    ax = fig.add_axes(rect, facecolor=BG)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, labelsize=20)
    return ax


def zona_grafico(fig, abajo: float = 0.21, margen_izq: float = 0.30, ancho: float = 0.62):
    """Rectángulo disponible entre el encabezado y la firma."""
    top = fig._y_libre - 0.015
    return [margen_izq, abajo, ancho, max(0.2, top - abajo)]


def leyenda_fila(fig, items: list[tuple[str, str]], y: float, x0: float = 0.07, tam: int = 20):
    """Leyenda horizontal con cuadros de color + texto (texto siempre en tinta, no en color)."""
    x = x0
    for etq, col in items:
        fig.patches.append(plt.Rectangle((x, y - 0.006), 0.02, 0.012, color=col, transform=fig.transFigure))
        fig.text(x + 0.027, y, etq, fontsize=tam, va="center")
        x += 0.055 + 0.0145 * len(etq) * tam / 20
        if x > 0.85:
            x, y = x0, y - 0.025
    return y


def guardar(fig, carpeta: Path, nombre: str) -> Path:
    carpeta.mkdir(parents=True, exist_ok=True)
    p = carpeta / f"{nombre}.png"
    fig.savefig(p, dpi=DPI, facecolor=BG)
    plt.close(fig)
    return p
