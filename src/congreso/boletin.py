"""Boletín diario del Congreso (HTML estático, se publica con GitHub Pages).

    python -m congreso.boletin --out site                 # usa data/ y el último día con votaciones
    python -m congreso.boletin --data /tmp/demo_data --out /tmp/site --marca "DATOS DE PRUEBA"

Genera:
    site/index.html                 último boletín
    site/boletin/AAAA-MM-DD.html     archivo histórico
    site/img/AAAA-MM-DD/*.png        historias (mismas imágenes de Instagram)
    site/datos/*.csv                 tablas del día, descargables
"""
from __future__ import annotations

import argparse
import html
from pathlib import Path

import pandas as pd

from . import analysis as A
from . import stories as S
from . import store

URL_VOTACION = "https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion={}"
URL_PROYECTO = "https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini={}"

CSS = """
:root{--bg:#fff;--ink:#1d1d1d;--ink2:#5c5c5c;--line:#e3e3e3;--acc:#257de0;--card:#f6f6f6}
@media (prefers-color-scheme:dark){:root{--bg:#191919;--ink:#efefef;--ink2:#a8a8a8;--line:#333;--acc:#338ced;--card:#222}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1040px;margin:auto;padding:24px 20px 80px}
header h1{font-size:2rem;margin:.2em 0}header p{color:var(--ink2);margin:0}
nav{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 0;margin:16px 0;
    display:flex;gap:14px;flex-wrap:wrap;font-size:.9rem;z-index:2}
nav a{color:var(--ink2);text-decoration:none}nav a:hover{color:var(--acc)}
h2{margin-top:2.2em;border-top:2px solid var(--ink);padding-top:.5em}h3{margin-bottom:.3em}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.kpi{background:var(--card);border-radius:10px;padding:14px}.kpi b{display:block;font-size:1.9rem}
.kpi span{color:var(--ink2);font-size:.9rem}
.nota{color:var(--ink2);font-size:.88rem}.destacado{border-left:4px solid var(--acc);padding-left:12px;font-weight:600}
table{border-collapse:collapse;width:100%;font-size:.88rem;margin:8px 0 4px}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-weight:600;color:var(--ink2);white-space:nowrap}td.n{text-align:right;font-variant-numeric:tabular-nums}
.tabla{overflow-x:auto}.galeria{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.galeria img,.dos img{width:100%;max-width:420px;border-radius:10px;border:1px solid var(--line)}
section{scroll-margin-top:56px}
.dos{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px}
a{color:var(--acc)}.marca{background:#b00020;color:#fff;padding:6px 10px;border-radius:6px;font-weight:700}
footer{margin-top:3em;color:var(--ink2);font-size:.85rem}
"""


def _e(x) -> str:
    return html.escape("" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x))


def tabla(df: pd.DataFrame, cols: dict, pcts=(), enteros=(), links: dict | None = None, max_filas=15) -> str:
    """cols = {columna: encabezado}. links = {columna: función(fila)->url}."""
    if df is None or df.empty:
        return '<p class="nota">Sin datos suficientes todavía.</p>'
    links = links or {}
    df = df.head(max_filas)
    th = "".join(f"<th>{_e(v)}</th>" for v in cols.values())
    filas = []
    for _, r in df.iterrows():
        tds = []
        for c in cols:
            v = r.get(c)
            if c in pcts and pd.notna(v):
                tds.append(f'<td class="n">{v:.0%}</td>')
            elif c in enteros and pd.notna(v):
                tds.append(f'<td class="n">{int(v):,}'.replace(",", ".") + "</td>")
            elif c in links and pd.notna(v):
                tds.append(f'<td><a href="{_e(links[c](r))}" target="_blank" rel="noopener">{_e(v)}</a></td>')
            elif isinstance(v, (int, float)) and pd.notna(v):
                tds.append(f'<td class="n">{v:,.2f}</td>'.replace(",", "X").replace(".", ",").replace("X", "."))
            else:
                tds.append(f"<td>{_e(v)}</td>")
        filas.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="tabla"><table><thead><tr>{th}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'


def _img(rutas: dict, clave: str, rel: str) -> str:
    p = rutas.get(clave)
    return f'<img src="{rel}/{p.name}" alt="{_e(clave)}" loading="lazy">' if p else ""


def generar(data: Path = store.DATA, out: Path = Path("site"), fecha: str | None = None,
            marca: str | None = None, dias: int = 90) -> Path:
    c = S.contexto(data, fecha, out / "img", marca, dias)
    f, df, rec = c["fecha"], c["df"], c["rec"]
    dstr = str(f.date())
    rutas = {p.stem: p for p in S.generar(data, out / "img", dstr, "todas", marca)}
    rel = f"../img/{dstr}"

    # ---------- datos del día
    dia = A.votaciones_del_dia(df, f).copy()
    dia["hora"] = dia["fecha"].dt.strftime("%H:%M")
    dia["tema"] = dia["boletin"].map(A.tema_de)
    dia["proyecto"] = dia["boletin"].map(c["nombres"]).fillna(dia["descripcion"])
    dia["disputada_txt"] = dia["disputada"].map({True: "Sí", False: ""})
    n = len(dia)

    # ---------- personas
    pv = A.perfil_voto(rec, "parlamentario", solo_disputadas=True, min_votaciones=15).reset_index()
    disc = A.disciplina(rec).query("votaciones >= 15")
    asi = A.asistencia(data, desde=f - pd.Timedelta(days=dias))
    # ---------- grupos
    por_partido = A.perfil_voto(rec, "partido", solo_disputadas=True, min_votaciones=1).join(
        A.cohesion(rec, "partido")[["cohesion", "miembros"]]).reset_index().sort_values("miembros", ascending=False)
    por_bloque = A.perfil_voto(rec, "bloque", solo_disputadas=True, min_votaciones=1).join(
        A.cohesion(rec, "bloque")[["cohesion", "miembros"]]).reset_index()
    ini = A.iniciativa_por_grupo(rec, "bloque")
    # ---------- proyectos
    p = A.relevancia(A.proyectos_enriquecidos(data))
    cb = A.cuellos_de_botella(p).reset_index() if not p.empty else pd.DataFrame()
    est = A.estancados(p) if not p.empty else pd.DataFrame()
    prod = A.productividad(data, df)
    sen = A.cargar_senado(data)

    # ---------- CSV descargables
    dd = out / "datos" / dstr
    dd.mkdir(parents=True, exist_ok=True)
    for nombre, t in {"votaciones_dia": dia, "parlamentarios_perfil_voto": pv, "partidos": por_partido,
                      "proyectos_relevancia": p, "productividad": prod, "asistencia": asi}.items():
        if t is not None and not t.empty:
            t.to_csv(dd / f"{nombre}.csv", index=False)

    link_v = {"descripcion": lambda r: URL_VOTACION.format(int(r["votacion_id"]))}
    link_p = {"boletin": lambda r: URL_PROYECTO.format(r["boletin"])}
    aprob = dia["resultado"].fillna("").str.startswith("Aprob").mean() if n else 0
    sec = []
    sec.append(f"""
<section id="dia"><h2>1. El día en la Sala</h2>
<div class="kpis"><div class="kpi"><b>{n}</b><span>votaciones</span></div>
<div class="kpi"><b>{aprob:.0%}</b><span>aprobadas</span></div>
<div class="kpi"><b>{int(dia['disputada'].sum()) if n else 0}</b><span>disputadas (minoría ≥10%)</span></div>
<div class="kpi"><b>{dia['boletin'].nunique() if n else 0}</b><span>proyectos distintos</span></div></div>
{tabla(dia, {"hora": "Hora", "descripcion": "Votación", "proyecto": "Proyecto", "tema": "Tema", "total_si": "Sí",
             "total_no": "No", "total_abstencion": "Abst.", "resultado": "Resultado", "disputada_txt": "Disputada"},
       enteros=("total_si", "total_no", "total_abstencion"), links=link_v, max_filas=60)}
<div class="dos"><div>{_img(rutas, "02_votacion_destacada", rel)}</div><div>{_img(rutas, "01_resumen_dia", rel)}</div></div>
</section>""")
    sec.append(f"""
<section id="personas"><h2>2. Personas</h2>
<p class="nota">Últimos {dias} días. Porcentajes sobre votos emitidos (Sí+No+Abst.) en votaciones disputadas, mínimo 15 votaciones.</p>
<div class="dos"><div><h3>Votan más «No»</h3>
{tabla(pv.sort_values("pct_no", ascending=False), {"parlamentario": "Diputado/a", "partido": "Partido", "pct_no": "% No", "participacion": "Particip."}, pcts=("pct_no", "participacion"), max_filas=10)}</div>
<div><h3>Votan más «Sí»</h3>
{tabla(pv.sort_values("pct_si", ascending=False), {"parlamentario": "Diputado/a", "partido": "Partido", "pct_si": "% Sí", "participacion": "Particip."}, pcts=("pct_si", "participacion"), max_filas=10)}</div>
<div><h3>Más se desmarcan de su partido</h3>
{tabla(disc, {"nombre_corto": "Diputado/a", "partido": "Partido", "tasa": "% contra su partido", "veces": "Veces"}, pcts=("tasa",), enteros=("veces",), max_filas=10)}</div>
<div><h3>Menor asistencia a Sala</h3>
{tabla(asi[asi["sesiones"] >= 5] if not asi.empty else asi, {"parlamentario": "Diputado/a", "partido": "Partido", "asistencia": "Asistencia", "ausencias_sin_justificar": "Sin justificar"}, pcts=("asistencia",), enteros=("ausencias_sin_justificar",), max_filas=10)}</div></div>
<div class="galeria">{_img(rutas, "03_ranking_no", rel)}{_img(rutas, "04_ranking_si", rel)}{_img(rutas, "09_asistencia", rel)}</div>
</section>""")
    sec.append(f"""
<section id="partidos"><h2>3. Partidos y bloques</h2>
<p class="nota">Bloque = pacto electoral de las parlamentarias 2025. Cohesión = índice de Rice (1 = votan todos igual).</p>
<h3>Por bloque</h3>
{tabla(por_bloque, {"bloque": "Bloque", "miembros": "Diputados", "cohesion": "Cohesión", "pct_si": "% Sí", "pct_no": "% No", "pct_abstencion": "% Abst.", "participacion": "Particip."}, pcts=("pct_si", "pct_no", "pct_abstencion", "participacion"), enteros=("miembros",))}
<h3>Por partido</h3>
{tabla(por_partido, {"partido": "Partido", "miembros": "Diputados", "cohesion": "Cohesión", "pct_si": "% Sí", "pct_no": "% No", "pct_abstencion": "% Abst.", "participacion": "Particip."}, pcts=("pct_si", "pct_no", "pct_abstencion", "participacion"), enteros=("miembros",), max_filas=30)}
<div class="galeria">{_img(rutas, "05_cohesion_partidos", rel)}{_img(rutas, "06_acuerdo_bloques", rel)}{_img(rutas, "07_mapa", rel)}</div>
</section>""")
    ini_t = ini.reset_index() if not ini.empty else ini
    sec.append(f"""
<section id="temas"><h2>4. Temas, edad y territorio</h2>
<h3>Proyectos del Ejecutivo (mensaje) vs. de parlamentarios (moción): % Sí por bloque</h3>
{tabla(ini_t, {k: k for k in ini_t.columns}, pcts=tuple(c for c in ini_t.columns if c != "tipo_iniciativa")) if not ini.empty else ""}
<div class="galeria">{_img(rutas, "08_temas_bloques", rel)}{_img(rutas, "11_edad_zona", rel)}</div>
</section>""")
    sec.append(f"""
<section id="proyectos"><h2>5. Proyectos: relevancia y cuellos de botella</h2>
<p class="nota">El índice de relevancia es un <b>proxy</b> para priorizar qué mirar: suma señales (mensaje del Ejecutivo,
urgencia, quórum especial, Hacienda, volumen de votaciones, nivel de disputa, autores de varios bloques). No mide impacto real.</p>
<h3>Proyectos más relevantes votados</h3>
{tabla(p, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "tipo_iniciativa": "Iniciativa", "n_votaciones": "Votaciones", "relevancia": "Relevancia"}, enteros=("n_votaciones",), links=link_p, max_filas=10)}
<h3>Tiempos por tema</h3>
{tabla(cb, {"tema": "Tema", "proyectos": "Proyectos", "mediana_dias_a_sala": "Días a Sala (mediana)", "p75_dias_a_sala": "Días a Sala (p75)", "pct_publicados": "% ya es ley"}, pcts=("pct_publicados",), enteros=("proyectos", "mediana_dias_a_sala", "p75_dias_a_sala"))}
<h3>Estancados (sin votaciones hace más de 120 días y sin publicarse)</h3>
{tabla(est, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "dias_desde_ultima_votacion": "Días sin votarse", "etapa": "Etapa (Senado)"}, enteros=("dias_desde_ultima_votacion",), links=link_p, max_filas=10)}
<div class="galeria">{_img(rutas, "10_tiempos_tema", rel)}</div>
</section>""")
    cols_prod = {"parlamentario": "Diputado/a", "partido": "Partido", "mociones": "Mociones", "mociones_en_sala": "En Sala",
                 "mociones_ley": "Son ley", "participacion": "Particip.", "asistencia": "Asistencia",
                 "gasto_mensual_prom": "Gasto op. mensual ($)"}
    dieta = f'{A._yaml("temas.yaml").get("dieta_bruta_mensual_clp", 0):,.0f}'.replace(",", ".")
    prod_t = prod.sort_values("mociones", ascending=False) if "mociones" in prod else prod
    sec.append(f"""
<section id="trabajo"><h2>6. Trabajo y costo</h2>
<p class="nota">Descriptivo, no un ranking de calidad: firmar muchas mociones no equivale a legislar bien, y el gasto
operacional financia oficinas y traslados del distrito. Dieta bruta mensual (igual para todos): ${dieta}.</p>
{tabla(prod_t, {k: v for k, v in cols_prod.items() if k in prod}, pcts=("participacion", "asistencia"),
       enteros=("mociones", "mociones_en_sala", "mociones_ley", "gasto_mensual_prom"), max_filas=20)}
<div class="galeria">{_img(rutas, "12_trabajo_gasto", rel)}</div>
</section>""")
    if not sen.empty:
        sp = A.perfil_voto(sen, "partido", min_votaciones=1).join(A.cohesion(sen, "partido")[["cohesion"]]).reset_index()
        sec.append(f"""<section id="senado"><h2>7. Senado</h2>
<p class="nota">Votaciones del Senado de los proyectos que también pasan por la Cámara (fuente experimental).</p>
{tabla(sp, {"partido": "Partido", "votaciones": "Votos", "cohesion": "Cohesión", "pct_si": "% Sí", "pct_no": "% No", "participacion": "Particip."}, pcts=("pct_si", "pct_no", "participacion"), enteros=("votaciones",))}</section>""")
    nav = "".join(f'<a href="#{i}">{t}</a>' for i, t in [("dia", "El día"), ("personas", "Personas"), ("partidos", "Partidos"),
                                                         ("temas", "Temas"), ("proyectos", "Proyectos"), ("trabajo", "Trabajo y costo")]
                  + ([("senado", "Senado")] if not sen.empty else []) + [("metodo", "Método")])
    aviso = f'<p><span class="marca">{_e(marca)}</span> Este boletín usa datos simulados.</p>' if marca else ""
    cuenta = A.config().get("cuenta_ig", "")
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Boletín del Congreso · {dstr}</title>
<style>{CSS}</style></head><body><main>
<header><p>Boletín diario del Congreso de Chile</p><h1>{S.G.fecha_es(f).capitalize()}</h1>
<p>Votaciones de Sala, personas, partidos, temas y proyectos · ventana de análisis: últimos {dias} días</p>{aviso}</header>
<nav>{nav}<a href="../index.html">Último</a><a href="../archivo.html">Archivo</a></nav>
{''.join(sec)}
<section id="metodo"><h2>Método y fuentes</h2><ul class="nota">
<li>Fuente principal: servicios de Datos Abiertos de la Cámara de Diputadas y Diputados (votaciones, votos, proyectos, autores, asistencia, militancias). Perfil (distrito, bancada, pacto) y gastos operacionales: sitio web de la Cámara. Senado: servicio público de tramitación.</li>
<li>Votación disputada: la minoría (Sí o No) obtuvo al menos 10% de los votos emitidos. Las unanimidades no distinguen a los grupos.</li>
<li>Partido: militancia vigente a la fecha de cada votación. Bloque: pacto electoral 2025. Tema: código del boletín (comisión de destino).</li>
<li>Mapa: componentes principales de la matriz diputado × votación disputada. Es una estimación empírica, no una etiqueta ideológica.</li>
<li>Descarga las tablas de este boletín: <a href="../datos/{dstr}/">datos/{dstr}/</a></li></ul></section>
<footer>{_e(cuenta)} · Generado automáticamente a partir de datos públicos.</footer></main></body></html>"""
    (out / "boletin").mkdir(parents=True, exist_ok=True)
    pag = out / "boletin" / f"{dstr}.html"
    pag.write_text(doc, encoding="utf-8")
    # índice = copia del último con rutas relativas ajustadas; archivo = lista de boletines
    (out / "index.html").write_text(doc.replace('"../', '"').replace("'../", "'"), encoding="utf-8")
    fechas = sorted((x.stem for x in (out / "boletin").glob("*.html")), reverse=True)
    lista = "".join(f'<li><a href="boletin/{d}.html">{d}</a></li>' for d in fechas)
    (out / "archivo.html").write_text(f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" '
                                      f'content="width=device-width,initial-scale=1"><title>Archivo</title><style>{CSS}</style></head>'
                                      f'<body><main><h1>Archivo de boletines</h1><ul>{lista}</ul></main></body></html>',
                                      encoding="utf-8")
    return pag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=store.DATA)
    ap.add_argument("--out", type=Path, default=Path("site"))
    ap.add_argument("--fecha")
    ap.add_argument("--marca", default=None)
    a = ap.parse_args()
    print(generar(a.data, a.out, a.fecha, a.marca))


if __name__ == "__main__":
    main()
