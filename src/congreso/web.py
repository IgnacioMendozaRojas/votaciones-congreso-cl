"""Piezas HTML del sitio con la identidad de Cívico (@civicocl), v2 "Oxblood nocturno".

Identidad (sistema de diseño Cívico v2, 2-dic-2026):
- Temas: noche (principal, oscuro) y marfil (claro, lectura larga), según el dispositivo.
- Oxblood (#7C2230) solo en BLOQUES (chips, cifras destacadas, resaltador), nunca como texto.
- Rosa viejo = acento: enlaces y `foco` (lo ÚNICO con tono en un gráfico, para destacar una persona o ítem).
- Votos en escala NEUTRA de grises cálidos, por luminosidad y siempre rotulados:
  a favor = mayor contraste · en contra = gris medio · abstención = gris bajo · no votó = vacío con contorno.
- Sin rojo/azul ni colores de partidos o bloques (imparcialidad).
- Fraunces 600 (titulares y nombre) · IBM Plex Sans (texto) · IBM Plex Mono (cifras y antetítulos).
Todo es HTML/CSS estático, sin JavaScript ni imágenes.
"""
from __future__ import annotations

import html
import re
import unicodedata

import pandas as pd

from . import analysis as A

# Tokens de marca v2 (tema noche / tema marfil)
TOK = {
    "fondo": ("#1A1416", "#EFE7DC"), "fondo2": ("#2A2124", "#E3D9CB"), "linea": ("#3A2F32", "#CFC3B3"),
    "texto": ("#EFE7DC", "#1A1416"), "texto2": ("#B3A79F", "#5E5450"),
    "oxblood_suave": ("#3A1C22", "#E8CFCF"), "rosa": ("#D47A84", "#A8434F"), "escano": ("#D47A84", "#7C2230"),
    "favor": ("#EFE7DC", "#1A1416"), "contra": ("#A39893", "#6A605D"), "abst": ("#6E6461", "#8C8079"),
    "sector2": ("#C8BAB3", "#4A4142"), "sector3": ("#9F948F", "#6E6461"),
}
VOTO_VAR = {"Si": "var(--favor)", "No": "var(--contra)", "Abstencion": "var(--abst)", "No vota": "transparent"}
VOTO_ETQ = {"Si": "A favor", "No": "En contra", "Abstencion": "Abstención", "No vota": "No votó"}
URL_VOTACION = "https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion={}"
URL_TRAMITACION = "https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini={}"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=IBM+Plex+Mono:wght@500;600'
           '&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">')


def _vars(i: int) -> str:
    return ";".join(f"--{k.replace('_', '-')}:{v[i]}" for k, v in TOK.items()) + ";--oxblood:#7C2230;--en-oxblood:#EFE7DC"


CSS = f"""
:root{{{_vars(0)}}}
@media (prefers-color-scheme:light){{:root{{{_vars(1)}}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--fondo);color:var(--texto);font:16px/1.55 "IBM Plex Sans",system-ui,sans-serif}}
main{{max-width:1060px;margin:auto;padding:18px 20px 80px}}
a{{color:var(--rosa);text-underline-offset:2px}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding-bottom:12px;border-bottom:1px solid var(--linea)}}
.logo{{display:inline-flex;align-items:flex-end;gap:9px;color:var(--texto);text-decoration:none}}
.logo .iso{{display:block}}
.logo span{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.65rem;line-height:.9;letter-spacing:-.01em}}
.lema{{font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.08em;color:var(--texto2);margin-left:12px;text-transform:uppercase}}
.top nav a{{margin-left:14px;color:var(--texto2);text-decoration:none;font-size:.9rem}}.top nav a:hover{{color:var(--rosa)}}
.ante{{font-family:"IBM Plex Mono",monospace;font-size:.78rem;font-weight:500;letter-spacing:.08em;text-transform:uppercase;color:var(--texto2);margin:28px 0 0}}
h1{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:2.5rem;line-height:1.08;letter-spacing:-.015em;margin:.15em 0 .25em}}
h2{{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.55rem;letter-spacing:-.01em;margin-top:2em;padding-top:.6em;border-top:2px solid var(--texto)}}
h3{{font-family:Fraunces,Georgia,serif;font-weight:500;font-size:1.2rem;margin:1.4em 0 .3em}}
.res{{background:var(--oxblood);color:var(--en-oxblood);border-radius:4px;padding:0 .14em;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.sub{{color:var(--texto2);margin:0}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:18px 0}}
.kpi{{background:var(--fondo2);border-radius:12px;padding:14px 16px}}
.kpi b{{display:block;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:1.9rem;line-height:1.1;letter-spacing:-.02em}}
.kpi span{{color:var(--texto2);font-size:.85rem}}
.claves{{list-style:none;padding:0;margin:10px 0;counter-reset:c}}
.claves li{{counter-increment:c;padding:12px 0 12px 46px;border-bottom:1px solid var(--linea);position:relative}}
.claves li:before{{content:counter(c);position:absolute;left:0;top:11px;width:30px;height:30px;border-radius:4px;background:var(--oxblood);
  color:var(--en-oxblood);display:flex;align-items:center;justify-content:center;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:.85rem}}
.claves .det{{display:block;color:var(--texto2);font-size:.85rem}}
.nota{{color:var(--texto2);font-size:.86rem}}
.tabla{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:.88rem;margin:6px 0}}
th,td{{padding:7px 8px;border-bottom:1px solid var(--linea);text-align:left;vertical-align:middle}}
th{{font-family:"IBM Plex Mono",monospace;font-weight:500;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--texto2);white-space:nowrap}}
td.n{{text-align:right;font-family:"IBM Plex Mono",monospace;font-variant-numeric:tabular-nums;white-space:nowrap;font-size:.84rem}}
.dos{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}}
.bar{{display:flex;height:14px;border-radius:4px;overflow:hidden;min-width:120px;gap:2px}}
.bar i{{display:block;height:100%}}.bar i.aus{{box-shadow:inset 0 0 0 1.5px var(--linea);border-radius:3px}}
.leyenda{{display:flex;gap:14px;flex-wrap:wrap;font-size:.82rem;color:var(--texto2);margin:6px 0}}
.leyenda i{{display:inline-block;width:11px;height:11px;border-radius:999px;margin-right:5px;vertical-align:-1px}}
.leyenda i.aus{{box-shadow:inset 0 0 0 1.5px var(--texto2)}}
.hbar{{display:flex;align-items:center;gap:8px;font-family:"IBM Plex Mono",monospace;font-size:.82rem}}.hbar i{{display:block;height:12px;border-radius:4px;background:var(--sector2)}}
.chip{{display:inline-block;font-size:.74rem;padding:1px 8px;border-radius:4px;background:var(--oxblood-suave);color:var(--texto);white-space:nowrap}}
.bloque{{display:inline-block;font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.04em;padding:1px 7px;border:1px solid var(--linea);border-radius:4px;white-space:nowrap}}
.voto{{display:inline-block;width:10px;height:10px;border-radius:999px;margin-right:6px;vertical-align:-1px}}
td.calor{{text-align:center;font-family:"IBM Plex Mono",monospace;font-weight:600;font-size:.8rem;width:88px;min-width:70px}}
.grid-links{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:4px 16px;font-size:.9rem}}
.aviso{{background:var(--oxblood);color:var(--en-oxblood);padding:3px 8px;border-radius:4px;font-family:"IBM Plex Mono",monospace;font-size:.72rem;letter-spacing:.06em;margin-left:10px}}
footer{{margin-top:3em;color:var(--texto2);font-size:.8rem;border-top:1px solid var(--linea);padding-top:10px;font-family:"IBM Plex Mono",monospace}}
section{{scroll-margin-top:20px}}
"""

LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" width="44" height="22" aria-hidden="true" class="iso"><path fill="currentColor" d="M152.265 100.000A52.26548672566372 52.26548672566372 0 0 0 148.246 79.899L138.980 84.362A42.0 42.0 0 0 1 142.000 100.000Z"></path><path fill="currentColor" d="M145.796 74.813A52.26548672566372 52.26548672566372 0 0 0 134.747 60.957L128.334 68.997A42.0 42.0 0 0 1 136.530 79.275Z"></path><path fill="currentColor" d="M130.332 57.437A52.26548672566372 52.26548672566372 0 0 0 114.365 49.747L112.077 59.774A42.0 42.0 0 0 1 123.920 65.477Z"></path><path fill="currentColor" d="M108.861 48.491A52.26548672566372 52.26548672566372 0 0 0 91.139 48.491L93.427 58.517A42.0 42.0 0 0 1 106.573 58.517Z"></path><path fill="currentColor" d="M85.635 49.747A52.26548672566372 52.26548672566372 0 0 0 69.668 57.437L76.080 65.477A42.0 42.0 0 0 1 87.923 59.774Z"></path><path fill="currentColor" d="M65.253 60.957A52.26548672566372 52.26548672566372 0 0 0 54.204 74.813L63.470 79.275A42.0 42.0 0 0 1 71.666 68.997Z"></path><path fill="currentColor" d="M51.754 79.899A52.26548672566372 52.26548672566372 0 0 0 47.735 100.000L58.000 100.000A42.0 42.0 0 0 1 61.020 84.362Z"></path><path fill="currentColor" d="M168.177 100.000A68.17699115044248 68.17699115044248 0 0 0 162.598 72.988L153.339 77.446A57.91150442477876 57.91150442477876 0 0 1 157.912 100.000Z"></path><path fill="currentColor" d="M160.148 67.901A68.17699115044248 68.17699115044248 0 0 0 144.678 48.503L138.271 56.537A57.91150442477876 57.91150442477876 0 0 1 150.890 72.360Z"></path><path fill="currentColor" d="M140.264 44.983A68.17699115044248 68.17699115044248 0 0 0 117.910 34.218L115.623 44.236A57.91150442477876 57.91150442477876 0 0 1 133.857 53.017Z"></path><path fill="currentColor" d="M112.406 32.961A68.17699115044248 68.17699115044248 0 0 0 87.594 32.961L89.881 42.979A57.91150442477876 57.91150442477876 0 0 1 110.119 42.979Z"></path><path fill="currentColor" d="M82.090 34.218A68.17699115044248 68.17699115044248 0 0 0 59.736 44.983L66.143 53.017A57.91150442477876 57.91150442477876 0 0 1 84.377 44.236Z"></path><path fill="currentColor" d="M55.322 48.503A68.17699115044248 68.17699115044248 0 0 0 39.852 67.901L49.110 72.360A57.91150442477876 57.91150442477876 0 0 1 61.729 56.537Z"></path><path fill="currentColor" d="M37.402 72.988A68.17699115044248 68.17699115044248 0 0 0 31.823 100.000L42.088 100.000A57.91150442477876 57.91150442477876 0 0 1 46.661 77.446Z"></path><path fill="currentColor" d="M184.088 100.000A84.08849557522124 84.08849557522124 0 0 0 176.943 66.079L167.688 70.536A73.82300884955752 73.82300884955752 0 0 1 173.823 100.000Z"></path><path fill="currentColor" d="M174.494 60.992A84.08849557522124 84.08849557522124 0 0 0 154.606 36.054L148.201 44.085A73.82300884955752 73.82300884955752 0 0 1 165.239 65.449Z"></path><path fill="currentColor" d="M150.192 32.534A84.08849557522124 84.08849557522124 0 0 0 121.453 18.694L119.167 28.709A73.82300884955752 73.82300884955752 0 0 1 143.787 40.565Z"></path><path fill="currentColor" d="M115.949 17.438A84.08849557522124 84.08849557522124 0 0 0 84.051 17.438L86.337 27.452A73.82300884955752 73.82300884955752 0 0 1 113.663 27.452Z"></path><path fill="currentColor" d="M78.547 18.694A84.08849557522124 84.08849557522124 0 0 0 49.808 32.534L56.213 40.565A73.82300884955752 73.82300884955752 0 0 1 80.833 28.709Z"></path><path fill="currentColor" d="M45.394 36.054A84.08849557522124 84.08849557522124 0 0 0 25.506 60.992L34.761 65.449A73.82300884955752 73.82300884955752 0 0 1 51.799 44.085Z"></path><path fill="currentColor" d="M23.057 66.079A84.08849557522124 84.08849557522124 0 0 0 15.912 100.000L26.177 100.000A73.82300884955752 73.82300884955752 0 0 1 32.312 70.536Z"></path><path fill="currentColor" d="M200.000 100.000A100.0 100.0 0 0 0 191.286 59.172L182.033 63.628A89.73451327433628 89.73451327433628 0 0 1 189.735 100.000Z"></path><path fill="currentColor" d="M188.836 54.085A100.0 100.0 0 0 0 164.531 23.608L158.128 31.638A89.73451327433628 89.73451327433628 0 0 1 179.583 58.541Z"></path><path fill="var(--escano)" d="M160.117 20.088A100.0 100.0 0 0 0 124.995 3.174L122.710 13.187A89.73451327433628 89.73451327433628 0 0 1 153.714 28.117Z"></path><path fill="currentColor" d="M119.491 1.918A100.0 100.0 0 0 0 80.509 1.918L82.794 11.930A89.73451327433628 89.73451327433628 0 0 1 117.206 11.930Z"></path><path fill="currentColor" d="M75.005 3.174A100.0 100.0 0 0 0 39.883 20.088L46.286 28.117A89.73451327433628 89.73451327433628 0 0 1 77.290 13.187Z"></path><path fill="currentColor" d="M35.469 23.608A100.0 100.0 0 0 0 11.164 54.085L20.417 58.541A89.73451327433628 89.73451327433628 0 0 1 41.872 31.638Z"></path><path fill="currentColor" d="M8.714 59.172A100.0 100.0 0 0 0 0.000 100.000L10.265 100.000A89.73451327433628 89.73451327433628 0 0 1 17.967 63.628Z"></path></svg><span>Cívico</span>'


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
    titulo_html = e(titulo).replace("te toca", '<span class="res">te toca</span>', 1)
    aviso = f'<span class="aviso">{e(marca)} · DATOS SIMULADOS</span>' if marca else ""
    nav = "".join(f'<a href="{prof}{u}">{t}</a>' for u, t in [
        ("index.html", "Hoy"), ("hallazgos.html", "Hallazgos"), ("proyectos.html", "Proyectos"),
        ("diputados.html", "Diputados"), ("partidos.html", "Partidos"), ("archivo.html", "Archivo")])
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titulo)} · Cívico</title>
<meta name="description" content="El Congreso, en simple. Qué se votó, quién votó qué y cómo te afecta.">
{FUENTES}<style>{CSS}</style></head><body><main>
<div class="top"><div><a class="logo" href="{prof}index.html" aria-label="Cívico">{LOGO}</a><span class="lema">El Congreso, en simple</span>{aviso}</div><nav>{nav}</nav></div>
{f'<p class="ante">{e(ante)}</p>' if ante else '<p class="ante">&nbsp;</p>'}
<h1>{titulo_html}</h1>{f'<p class="sub">{sub}</p>' if sub else ''}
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


def calor(v, divergente=True) -> str:
    """Celda con escala NEUTRA por luminosidad (regla de marca: sin tonos en los datos).

    El valor siempre va escrito. Más alto = más cerca del color de mayor contraste (`--favor`).
    `divergente` se mantiene por compatibilidad: ambas escalas son la misma rampa neutra.
    """
    if v is None or pd.isna(v):
        return "<td></td>"
    p = int(round(max(0, min(1, v)) * 100))
    txt = "var(--fondo)" if p >= 55 else "var(--texto)"
    return (f'<td class="calor" style="background:color-mix(in srgb, var(--favor) {p}%, var(--fondo2));color:{txt}">'
            f"{v * 100:.0f}%</td>")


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
