"""Piezas HTML del sitio con la identidad de Cívico (@civicocl).

Identidad (manual de marca Cívico v1):
- Temas: papel (claro) y tinta (oscuro), según el dispositivo.
- Votos: a favor = pizarra · en contra = cobre · abstención = gris cálido · ausente = punto vacío.
  Se distinguen por luminosidad y siempre van con número y palabra.
- Sin rojo/azul ni colores por partido o bloque (imparcialidad): los bloques van como etiquetas neutras.
- Fraunces (titulares) · IBM Plex Sans (texto) · IBM Plex Mono (cifras y antetítulos).
Todo es HTML/CSS estático, sin JavaScript ni imágenes.
"""
from __future__ import annotations

import html
import re
import unicodedata

import pandas as pd

from . import analysis as A

# Tokens de marca (tema papel / tema tinta)
TOK = {
    "papel": ("#F4F0E8", "#14171C"), "papel2": ("#EAE4D8", "#1E232A"), "linea": ("#D6CFC1", "#2E343C"),
    "tinta": ("#14171C", "#F4F0E8"), "tinta2": ("#5A5F66", "#A3A7AD"), "cobre": ("#AA4A23", "#E07A4A"),
    "cobre_suave": ("#F1DCCD", "#3A2418"), "pizarra": ("#1F5C63", "#5FB3B5"), "abst": ("#8F887C", "#7A766E"),
}
VOTO_VAR = {"Si": "var(--favor)", "No": "var(--contra)", "Abstencion": "var(--abst)", "No vota": "transparent"}
VOTO_ETQ = {"Si": "A favor", "No": "En contra", "Abstencion": "Abstención", "No vota": "Ausente / no votó"}
URL_VOTACION = "https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion={}"
URL_TRAMITACION = "https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini={}"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=IBM+Plex+Mono:wght@500;600'
           '&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">')


def _vars(i: int) -> str:
    t = {k: v[i] for k, v in TOK.items()}
    return (f"--papel:{t['papel']};--papel2:{t['papel2']};--linea:{t['linea']};--tinta:{t['tinta']};--tinta2:{t['tinta2']};"
            f"--cobre:{t['cobre']};--cobre-suave:{t['cobre_suave']};--pizarra:{t['pizarra']};"
            f"--favor:{t['pizarra']};--contra:{t['cobre']};--abst:{t['abst']};--resaltador:#F2C230")


CSS = f"""
:root{{{_vars(0)}}}
@media (prefers-color-scheme:dark){{:root{{{_vars(1)}}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--papel);color:var(--tinta);font:16px/1.55 "IBM Plex Sans",system-ui,sans-serif}}
main{{max-width:1060px;margin:auto;padding:18px 20px 80px}}
a{{color:var(--pizarra);text-underline-offset:2px}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding-bottom:10px;border-bottom:1px solid var(--linea)}}
.logo{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.7rem;color:var(--tinta);text-decoration:none;letter-spacing:-.01em;line-height:1}}
.logo .i{{position:relative;display:inline-block}}
.logo .i b{{position:absolute;left:50%;top:-.42em;transform:translateX(-50%);color:var(--cobre);font-size:.62em;font-weight:600}}
.lema{{font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.08em;color:var(--tinta2);margin-left:10px;text-transform:uppercase}}
.top nav a{{margin-left:14px;color:var(--tinta2);text-decoration:none;font-size:.9rem}}.top nav a:hover{{color:var(--cobre)}}
.ante{{font-family:"IBM Plex Mono",monospace;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--tinta2);margin:28px 0 0}}
h1{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:2.4rem;line-height:1.08;letter-spacing:-.015em;margin:.15em 0 .2em}}
h2{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.55rem;letter-spacing:-.01em;margin-top:2em;padding-top:.6em;border-top:2px solid var(--tinta)}}
h3{{font-family:Fraunces,Georgia,serif;font-weight:500;font-size:1.2rem;margin:1.4em 0 .3em}}
.sub{{color:var(--tinta2);margin:0}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:18px 0}}
.kpi{{background:var(--papel2);border-radius:12px;padding:14px 16px}}
.kpi b{{display:block;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:1.9rem;line-height:1.1;letter-spacing:-.02em}}
.kpi span{{color:var(--tinta2);font-size:.85rem}}
.claves{{list-style:none;padding:0;margin:10px 0;counter-reset:c}}
.claves li{{counter-increment:c;padding:12px 0 12px 46px;border-bottom:1px solid var(--linea);position:relative}}
.claves li:before{{content:counter(c);position:absolute;left:0;top:11px;width:30px;height:30px;border-radius:999px;background:var(--cobre);
  color:#fff;display:flex;align-items:center;justify-content:center;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:.85rem}}
.claves .det{{display:block;color:var(--tinta2);font-size:.85rem}}
.nota{{color:var(--tinta2);font-size:.86rem}}
.tabla{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:.88rem;margin:6px 0}}
th,td{{padding:7px 8px;border-bottom:1px solid var(--linea);text-align:left;vertical-align:middle}}
th{{font-family:"IBM Plex Mono",monospace;font-weight:500;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--tinta2);white-space:nowrap}}
td.n{{text-align:right;font-family:"IBM Plex Mono",monospace;font-variant-numeric:tabular-nums;white-space:nowrap;font-size:.84rem}}
.dos{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}}
.bar{{display:flex;height:14px;border-radius:4px;overflow:hidden;min-width:120px;gap:2px}}
.bar i{{display:block;height:100%}}.bar i.aus{{box-shadow:inset 0 0 0 1.5px var(--linea);border-radius:3px}}
.leyenda{{display:flex;gap:14px;flex-wrap:wrap;font-size:.82rem;color:var(--tinta2);margin:6px 0}}
.leyenda i{{display:inline-block;width:11px;height:11px;border-radius:999px;margin-right:5px;vertical-align:-1px}}
.leyenda i.aus{{box-shadow:inset 0 0 0 1.5px var(--tinta2)}}
.hbar{{display:flex;align-items:center;gap:8px;font-family:"IBM Plex Mono",monospace;font-size:.82rem}}.hbar i{{display:block;height:12px;border-radius:4px;background:var(--pizarra)}}
.chip{{display:inline-block;font-size:.74rem;padding:1px 8px;border-radius:4px;background:var(--cobre-suave);color:var(--tinta);white-space:nowrap}}
.bloque{{display:inline-block;font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.04em;padding:1px 7px;border:1px solid var(--linea);border-radius:4px;white-space:nowrap}}
.voto{{display:inline-block;width:10px;height:10px;border-radius:999px;margin-right:6px;vertical-align:-1px}}
td.calor{{text-align:center;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:.8rem;width:88px;min-width:70px}}
.grid-links{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:4px 16px;font-size:.9rem}}
.aviso{{background:var(--resaltador);color:#14171C;padding:3px 8px;border-radius:4px;font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.06em;margin-left:10px}}
footer{{margin-top:3em;color:var(--tinta2);font-size:.8rem;border-top:1px solid var(--linea);padding-top:10px;font-family:"IBM Plex Mono",monospace}}
section{{scroll-margin-top:20px}}
"""

LOGO = '<span>c</span><span class="i">ı<b>✓</b></span><span>vico</span>'


def e(x) -> str:
    if x is None or x is pd.NaT or (isinstance(x, float) and pd.isna(x)):
        return ""
    return html.escape(str(x))


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"


def fecha_es(f) -> str:
    f = pd.Timestamp(f)
    return f"{f.day} de {MESES[f.month - 1]} de {f.year}"


def pct(x, dec=0) -> str:
    return "" if x is None or pd.isna(x) else f"{x * 100:.{dec}f}%"


def num(x, dec=0) -> str:
    if x is None or pd.isna(x):
        return ""
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def orden_bloques(cols) -> list:
    """Orden fijo de config (no un ranking), luego el resto alfabético."""
    cfg = [b for b in A.bloques_orden() if b in set(cols)]
    return cfg + sorted(c for c in cols if c not in cfg)


def pagina(titulo: str, cuerpo: str, prof: str = "", marca: str | None = None, sub: str = "", ante: str = "") -> str:
    """prof = prefijo para volver a la raíz ('' en la raíz, '../' en subcarpetas). ante = antetítulo Mono."""
    cuenta = A.config().get("cuenta_ig", "@civicocl")
    aviso = f'<span class="aviso">{e(marca)} · DATOS SIMULADOS</span>' if marca else ""
    nav = "".join(f'<a href="{prof}{u}">{t}</a>' for u, t in [
        ("index.html", "Hoy"), ("hallazgos.html", "Hallazgos"), ("proyectos.html", "Proyectos"),
        ("diputados.html", "Diputados"), ("partidos.html", "Partidos"), ("archivo.html", "Archivo")])
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titulo)} · Cívico</title>
<meta name="description" content="El Congreso, en simple. Qué se votó, quién votó qué y cómo te afecta.">
{FUENTES}<style>{CSS}</style></head><body><main>
<div class="top"><div><a class="logo" href="{prof}index.html" aria-label="cívico">{LOGO}</a><span class="lema">El Congreso, en simple</span>{aviso}</div><nav>{nav}</nav></div>
{f'<p class="ante">{e(ante)}</p>' if ante else '<p class="ante">&nbsp;</p>'}
<h1>{e(titulo)}</h1>{f'<p class="sub">{sub}</p>' if sub else ''}
{cuerpo}
<footer>Fuente: camara.cl · senado.cl · datos abiertos · {e(cuenta)}<br>
Generado automáticamente. Revisa la fuente oficial antes de citar una cifra · <a href="{prof}metodo.html">Método</a></footer></main></body></html>"""


def kpis(items: list[tuple]) -> str:
    return '<div class="kpis">' + "".join(f'<div class="kpi"><b>{v}</b><span>{e(t)}</span></div>' for v, t in items) + "</div>"


def claves(hallazgos, prof="") -> str:
    if not hallazgos:
        return '<p class="nota">Sin hallazgos destacados en este periodo.</p>'
    li = []
    for h in hallazgos:
        g = (lambda k: getattr(h, k)) if hasattr(h, "titulo") else (lambda k: h.get(k, ""))
        tit, enl, det = e(g("titulo")), g("enlace"), g("detalle")
        tit = f'<a href="{prof}{e(enl)}">{tit}</a>' if isinstance(enl, str) and enl else tit
        li.append(f'<li>{tit}<span class="det">{e(det)}</span></li>')
    return f'<ol class="claves">{"".join(li)}</ol>'


def barra_voto(si, no, ab=0, nv=0) -> str:
    vals = [("Si", si), ("No", no), ("Abstencion", ab), ("No vota", nv)]
    tot = sum((v or 0) for _, v in vals)
    if not tot:
        return ""
    seg = "".join(f'<i class="{"aus" if k == "No vota" else ""}" style="flex:{v};background:{VOTO_VAR[k]}" title="{VOTO_ETQ[k]}: {int(v)}"></i>'
                  for k, v in vals if v)
    return f'<div class="bar">{seg}</div>'


def leyenda_voto() -> str:
    return '<div class="leyenda">' + "".join(
        f'<span><i class="{"aus" if k == "No vota" else ""}" style="background:{c}"></i>{VOTO_ETQ[k]}</span>'
        for k, c in VOTO_VAR.items()) + "</div>"


def punto_voto(x) -> str:
    est = ' style="box-shadow:inset 0 0 0 1.5px var(--tinta2)"' if x == "No vota" else f' style="background:{VOTO_VAR.get(x, "var(--abst)")}"'
    return f'<span class="voto"{est}></span>{e(VOTO_ETQ.get(x, x))}'


def hbar(valor, maximo, texto=None, ancho=160) -> str:
    if valor is None or pd.isna(valor):
        return ""
    w = max(1, ancho * (valor / maximo if maximo else 0))
    return f'<div class="hbar"><i style="width:{w:.0f}px"></i><span>{texto or e(valor)}</span></div>'


def _mezcla(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(a[i] + (b[i] - a[i]) * t):02x}" for i in range(3))


def calor(v, divergente=True) -> str:
    """Celda coloreada. Divergente: en contra (cobre) ← 50% gris → a favor (pizarra). Secuencial: gris → pizarra."""
    if v is None or pd.isna(v):
        return "<td></td>"
    gris, piz, cob = "#8F887C", "#1F5C63", "#AA4A23"
    if divergente:
        t = max(-1, min(1, (v - 0.5) * 2))
        col = _mezcla(gris, piz if t >= 0 else cob, abs(t))
    else:
        col = _mezcla("#B9B2A6", piz, max(0, min(1, v)))
    return f'<td class="calor" style="background:{col};color:#fff">{v * 100:.0f}%</td>'


def tabla(df: pd.DataFrame, cols: dict, fmt: dict | None = None, max_filas: int = 20,
          vacio: str = "Sin datos suficientes todavía.") -> str:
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
    return f'<span class="bloque">{e(A.bloque_corto(v) if v else "")}</span>'
