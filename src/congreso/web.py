"""Piezas HTML reutilizables del sitio: plantilla, tablas, barras y celdas de calor.

Todo es HTML/CSS estático (sin JavaScript ni imágenes) para que el sitio sea liviano,
se vea bien en celular y respete modo claro/oscuro.
"""
from __future__ import annotations

import html
import re
import unicodedata

import pandas as pd

from . import analysis as A
from . import graficos as G

VOTO_COL = {"Si": "#2f7fd8", "No": "#e76624", "Abstencion": "#8a8a8a", "No vota": "#c9c9c9"}
URL_VOTACION = "https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion={}"
URL_TRAMITACION = "https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini={}"

CSS = """
:root{--bg:#fff;--ink:#1d1d1d;--ink2:#5f5f5f;--line:#e4e4e4;--acc:#1f6fc5;--card:#f5f5f4;--nv:#d6d6d6}
@media (prefers-color-scheme:dark){:root{--bg:#191919;--ink:#efefef;--ink2:#a8a8a8;--line:#333;--acc:#5aa2f0;--card:#232323;--nv:#4a4a4a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1060px;margin:auto;padding:20px 18px 80px}a{color:var(--acc)}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;font-size:.9rem}
.top b{font-size:1rem}.top nav a{margin-left:14px;color:var(--ink2);text-decoration:none}.top nav a:hover{color:var(--acc)}
h1{font-size:1.9rem;margin:.6em 0 .1em;line-height:1.2}h2{margin-top:2.2em;padding-top:.6em;border-top:2px solid var(--ink);font-size:1.35rem}
h3{margin:1.4em 0 .3em;font-size:1.05rem}.sub{color:var(--ink2);margin:0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:16px 0}
.kpi{background:var(--card);border-radius:10px;padding:12px 14px}.kpi b{display:block;font-size:1.7rem;line-height:1.2}
.kpi span{color:var(--ink2);font-size:.85rem}
.claves{list-style:none;padding:0;margin:10px 0;counter-reset:c}
.claves li{counter-increment:c;padding:10px 0 10px 44px;border-bottom:1px solid var(--line);position:relative}
.claves li:before{content:counter(c);position:absolute;left:0;top:9px;width:30px;height:30px;border-radius:50%;
  background:var(--card);display:flex;align-items:center;justify-content:center;font-weight:600}
.claves .det{display:block;color:var(--ink2);font-size:.85rem}
.lead{border-left:4px solid var(--acc);padding:2px 0 2px 12px;font-weight:600;margin:8px 0 14px}
.nota{color:var(--ink2);font-size:.86rem}
.tabla{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.87rem;margin:6px 0}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{font-weight:600;color:var(--ink2);white-space:nowrap;font-size:.8rem}td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.dos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}
.bar{display:flex;height:14px;border-radius:3px;overflow:hidden;min-width:120px;background:var(--line)}
.bar i{display:block;height:100%}.leyenda{display:flex;gap:14px;flex-wrap:wrap;font-size:.82rem;color:var(--ink2);margin:4px 0}
.leyenda i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.hbar{display:flex;align-items:center;gap:8px}.hbar i{display:block;height:12px;border-radius:2px}
.chip{display:inline-block;font-size:.75rem;padding:1px 8px;border-radius:10px;background:var(--card);color:var(--ink2);white-space:nowrap}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}
td.calor{text-align:center;font-weight:600;color:#fff;font-size:.82rem;width:88px;min-width:70px}
.grid-links{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:4px 16px;font-size:.9rem}
.aviso{background:#b00020;color:#fff;padding:4px 10px;border-radius:6px;font-weight:700;font-size:.85rem}
footer{margin-top:3em;color:var(--ink2);font-size:.82rem;border-top:1px solid var(--line);padding-top:10px}
section{scroll-margin-top:20px}
"""


def e(x) -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NaT:
        return ""
    return html.escape(str(x))


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"


def pct(x, dec=0) -> str:
    return "" if x is None or pd.isna(x) else f"{x * 100:.{dec}f}%"


def num(x, dec=0) -> str:
    if x is None or pd.isna(x):
        return ""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


BLOQUES: list[str] = []  # el sitio fija aquí los bloques presentes, para colores estables


def color_bloque(b: str, todos=None) -> str:
    return G.colores_bloque(todos or BLOQUES or A.bloques_orden() + [b]).get(b, G.GRIS)


def pagina(titulo: str, cuerpo: str, prof: str = "", marca: str | None = None, sub: str = "") -> str:
    """prof = prefijo para volver a la raíz ('' en la raíz, '../' en subcarpetas)."""
    cuenta = A.config().get("cuenta_ig", "")
    aviso = f' <span class="aviso">{e(marca)} · datos simulados</span>' if marca else ""
    nav = "".join(f'<a href="{prof}{u}">{t}</a>' for u, t in [
        ("index.html", "Hoy"), ("hallazgos.html", "Hallazgos"), ("proyectos.html", "Proyectos"),
        ("diputados.html", "Diputados"), ("partidos.html", "Partidos"), ("archivo.html", "Archivo")])
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titulo)} · Observatorio del Congreso</title>
<style>{CSS}</style></head><body><main>
<div class="top"><b><a href="{prof}index.html" style="color:inherit;text-decoration:none">Observatorio del Congreso</a>{aviso}</b><nav>{nav}</nav></div>
<h1>{e(titulo)}</h1>{f'<p class="sub">{sub}</p>' if sub else ''}
{cuerpo}
<footer>{e(cuenta)} · Datos públicos de la Cámara de Diputadas y Diputados y del Senado. Generado automáticamente;
revisa la fuente oficial antes de citar una cifra. <a href="{prof}metodo.html">Método</a></footer></main></body></html>"""


def kpis(items: list[tuple]) -> str:
    return '<div class="kpis">' + "".join(f'<div class="kpi"><b>{v}</b><span>{e(t)}</span></div>' for v, t in items) + "</div>"


def claves(hallazgos, prof="") -> str:
    if not hallazgos:
        return '<p class="nota">Sin hallazgos destacados en este periodo.</p>'
    li = []
    for h in hallazgos:
        tit = e(h.titulo if hasattr(h, "titulo") else h["titulo"])
        enl = h.enlace if hasattr(h, "enlace") else h.get("enlace", "")
        det = h.detalle if hasattr(h, "detalle") else h.get("detalle", "")
        tit = f'<a href="{prof}{e(enl)}">{tit}</a>' if isinstance(enl, str) and enl else tit
        li.append(f'<li>{tit}<span class="det">{e(det)}</span></li>')
    return f'<ol class="claves">{"".join(li)}</ol>'


def barra_voto(si, no, ab=0, nv=0) -> str:
    tot = (si or 0) + (no or 0) + (ab or 0) + (nv or 0)
    if not tot:
        return ""
    seg = "".join(f'<i style="width:{v / tot * 100:.1f}%;background:{VOTO_COL[k]}" title="{k}: {int(v)}"></i>'
                  for k, v in [("Si", si), ("No", no), ("Abstencion", ab), ("No vota", nv)] if v)
    return f'<div class="bar">{seg}</div>'


def leyenda_voto() -> str:
    return '<div class="leyenda">' + "".join(f'<span><i style="background:{c}"></i>{G.VOTO_ETQ[k]}</span>'
                                              for k, c in VOTO_COL.items()) + "</div>"


def hbar(valor, maximo, color="#2f7fd8", texto=None, ancho=160) -> str:
    if valor is None or pd.isna(valor):
        return ""
    w = max(1, ancho * (valor / maximo if maximo else 0))
    return f'<div class="hbar"><i style="width:{w:.0f}px;background:{color}"></i><span>{texto or e(valor)}</span></div>'


def calor(v, divergente=True) -> str:
    """Celda coloreada: divergente (rojo=No ↔ azul=Sí, 50% gris) o secuencial azul."""
    if v is None or pd.isna(v):
        return '<td></td>'
    if divergente:
        t = max(-1, min(1, (v - 0.5) * 2))
        base = (59, 130, 246) if t >= 0 else (220, 80, 80)
        gris = (120, 120, 120)
        a = abs(t)
        rgb = tuple(int(gris[i] * (1 - a) + base[i] * a) for i in range(3))
    else:  # secuencial: gris → azul
        lo, hi = (150, 150, 150), (31, 99, 190)
        rgb = tuple(int(lo[i] + (hi[i] - lo[i]) * max(0, min(1, v))) for i in range(3))
    return f'<td class="calor" style="background:rgb{rgb}">{v * 100:.0f}%</td>'


def tabla(df: pd.DataFrame, cols: dict, fmt: dict | None = None, max_filas: int = 20, vacio: str = "Sin datos suficientes todavía.") -> str:
    """cols = {columna: encabezado}; fmt = {columna: función(valor, fila) -> html}."""
    if df is None or df.empty:
        return f'<p class="nota">{vacio}</p>'
    fmt = fmt or {}
    th = "".join(f"<th>{e(v)}</th>" for v in cols.values())
    filas = []
    for _, r in df.head(max_filas).iterrows():
        tds = []
        for c in cols:
            v = r.get(c)
            if c in fmt:
                out = fmt[c](v, r)
                tds.append(out if out.startswith("<td") else f"<td>{out}</td>")
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and pd.notna(v):
                tds.append(f'<td class="n">{num(v, 0 if float(v).is_integer() else 2)}</td>')
            else:
                tds.append(f"<td>{e(v)}</td>")
        filas.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tabla"><table><thead><tr>{th}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'


# formateadores comunes
def f_pct(v, r=None):
    return f'<td class="n">{pct(v)}</td>'


def f_int(v, r=None):
    return f'<td class="n">{num(v)}</td>'


def f_dip(prof):
    return lambda v, r: f'<a href="{prof}diputado/{int(r["diputado_id"])}.html">{e(v)}</a>' if pd.notna(r.get("diputado_id")) else e(v)


def f_partido(prof):
    return lambda v, r: f'<a href="{prof}partido/{slug(v)}.html">{e(v)}</a>' if v and v not in ("Sin dato",) else e(v)


def f_bol(prof):
    return lambda v, r: f'<a href="{prof}proyecto/{e(v)}.html">{e(v)}</a>' if isinstance(v, str) else ""


def f_bloque(v, r=None):
    return f'<span class="dot" style="background:{color_bloque(v)}"></span>{e(A.bloque_corto(v) if v else "")}'
