"""Genera el sitio completo (GitHub Pages) con tres niveles: resumen → detalle → fichas.

    python -m congreso.sitio --out site                       # todos los días
    python -m congreso.sitio --out site --semanal             # además, paquete de contenido semanal (contenido/)
    python -m congreso.sitio --data /tmp/demo --out /tmp/site --marca "DATOS DE PRUEBA"

Estructura:
    index.html                 HOY: cifras, claves del día y de la semana
    dia/AAAA-MM-DD.html        detalle del día (votaciones, personas, partidos, temas, proyectos, costo)
    semana/AAAA-MM-DD.html     resumen de la semana que termina ese día (+ paquete de contenido si se generó)
    proyecto/<boletín>.html    reporte por proyecto
    diputado/<id>.html         ficha por diputado/a
    partido/<slug>.html        ficha por partido
    hallazgos.html             historial de hallazgos
    proyectos.html, diputados.html, partidos.html, archivo.html, metodo.html
    datos/AAAA-MM-DD/*.csv     tablas descargables
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as A
from . import hallazgos as H
from . import store
from . import web as W

VENTANA = 90  # días para rankings de personas/partidos


class Sitio:
    def __init__(self, data: Path, out: Path, fecha=None, marca=None):
        self.data, self.out, self.marca = data, out, marca
        self.df = A.cargar(data)
        self.df = self.df[self.df["fecha"] >= A.periodo_desde()]  # solo el periodo legislativo actual
        self.f = pd.Timestamp(fecha).normalize() if fecha else A.ultimo_dia_con_votaciones(self.df)
        self.dstr = str(self.f.date())
        self.rec = self.df[self.df["fecha"] >= self.f - pd.Timedelta(days=VENTANA)]
        self.vot = A.marcar_disputadas(self.df.drop_duplicates("votacion_id"))
        self.dim = A.parlamentarios(data)
        self.proy = A.relevancia(A.proyectos_enriquecidos(data))
        proys = store.read("proyectos", data)
        self.nombres = dict(zip(proys.get("boletin", []), proys.get("nombre", [])))
        self.prod = A.productividad(data, self.df)
        self.asis = A.asistencia(data)
        self.disc = A.disciplina(self.df) if not self.df.empty else pd.DataFrame()

    # ------------------------------------------------------------------ util
    def escribir(self, rel: str, titulo: str, cuerpo: str, sub: str = "", ante: str = ""):
        prof = "../" * rel.count("/")
        p = self.out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(W.pagina(titulo, cuerpo, prof, self.marca, sub, ante), encoding="utf-8")
        return p

    def hallazgos(self, desde, etq):
        ctx = H.contexto(self.data, self.df, desde, self.f, etq)
        return H.detectar(ctx, n=5), ctx

    def _vot_periodo(self, desde):
        v = self.vot[(self.vot["fecha"] >= desde) & (self.vot["fecha"] < self.f + pd.Timedelta(days=1))].copy()
        v["tema"] = v["boletin"].map(A.tema_de).where(v["boletin"].notna(), v["tipo"].fillna("Otros"))
        v["proyecto"] = v["boletin"].map(self.nombres).fillna(v["descripcion"].map(A.desc_legible))
        return v.sort_values("fecha")

    def _kpis_periodo(self, v, desde):
        a = store.read_anual("asistencia", self.data)
        asis = None
        if not a.empty:
            ses = store.read("sesiones", self.data)
            a = a.merge(ses[["sesion_id", "inicio"]], on="sesion_id")
            a["inicio"] = pd.to_datetime(a["inicio"])
            a = a[(a["inicio"] >= desde) & (a["inicio"] < self.f + pd.Timedelta(days=1))]
            asis = a["asiste"].astype(bool).mean() if len(a) else None
        n = len(v)
        return W.kpis([(n, "votaciones en Sala"),
                       (W.pct(v["resultado"].fillna("").str.startswith("Aprob").mean()) if n else "–", "aprobadas"),
                       (int(v["disputada"].sum()) if n else 0, "disputadas (minoría ≥10%)"),
                       (v["boletin"].nunique() if n else 0, "proyectos distintos"),
                       (W.pct(asis) if asis is not None else "–", "asistencia a Sala")])

    def _tabla_votaciones(self, v, prof, max_filas=80):
        return W.leyenda_voto() + W.tabla(v, {
            "fecha": "Fecha", "boletin": "Boletín", "proyecto": "Proyecto", "tema": "Tema",
            "barra": "Votos", "total_si": "Sí", "total_no": "No", "resultado": "Resultado"}, {
            "fecha": lambda x, r: x.strftime("%d-%m %H:%M"),
            "boletin": W.f_bol(prof),
            "proyecto": lambda x, r: W.e(str(x)[:90]) + (' <span class="chip">disputada</span>' if r["disputada"] else ""),
            "barra": lambda x, r: W.barra_voto(r["total_si"], r["total_no"], r["total_abstencion"]),
            "resultado": lambda x, r: f'<a href="{W.URL_VOTACION.format(int(r["votacion_id"]))}" target="_blank" rel="noopener">{W.e(x)}</a>',
        }, max_filas=max_filas, vacio="No hubo votaciones en Sala en este periodo.")

    def _posicion_partidos(self, votacion_id, prof):
        v = self.df[self.df["votacion_id"] == votacion_id]
        pp = A.posicion_grupo(v, "partido")
        pp = pp[pp["partido"] != "Sin dato"].copy()
        pp["total"] = pp[["Si", "No", "Abstencion", "No vota"]].sum(axis=1)
        pp = pp.sort_values(["Si", "total"], ascending=False)
        return W.tabla(pp, {"partido": "Partido", "barra": "", "Si": "Sí", "No": "No", "Abstencion": "Abst.", "No vota": "No vota"}, {
            "partido": W.f_partido(prof),
            "barra": lambda x, r: W.barra_voto(r["Si"], r["No"], r["Abstencion"], r["No vota"]),
        }, max_filas=40)

    # ------------------------------------------------------------------ secciones del detalle
    def sec_personas(self, prof, base):
        pv = A.perfil_voto(base, "parlamentario", solo_disputadas=True, min_votaciones=15).reset_index()
        disc = A.disciplina(base).query("votaciones >= 15") if not base.empty else pd.DataFrame()
        asi = self.asis
        if not asi.empty:
            asi = A.asistencia(self.data, desde=self.f - pd.Timedelta(days=VENTANA))
            asi = asi[asi["sesiones"] >= 5]
        cols = lambda c, t: {"parlamentario": "Diputado/a", "partido": "Partido", c: t, "participacion": "Particip."}  # noqa: E731
        fm = {"parlamentario": W.f_dip(prof), "partido": W.f_partido(prof), "pct_no": W.f_pct, "pct_si": W.f_pct,
              "participacion": W.f_pct}
        return f"""<p class="nota">Últimos {VENTANA} días. % sobre votos emitidos en votaciones disputadas (mín. 15).</p>
<div class="dos"><div><h3>Votan más «No»</h3>{W.tabla(pv.sort_values("pct_no", ascending=False), cols("pct_no", "% No"), fm, 10)}</div>
<div><h3>Votan más «Sí»</h3>{W.tabla(pv.sort_values("pct_si", ascending=False), cols("pct_si", "% Sí"), fm, 10)}</div>
<div><h3>Más votan distinto a su partido</h3>{W.tabla(disc, {"nombre_corto": "Diputado/a", "partido": "Partido", "tasa": "% contra partido", "veces": "Veces"},
            {"nombre_corto": W.f_dip(prof), "partido": W.f_partido(prof), "tasa": W.f_pct, "veces": W.f_int}, 10)}</div>
<div><h3>Menor asistencia a Sala</h3>{W.tabla(asi, {"parlamentario": "Diputado/a", "partido": "Partido", "asistencia": "Asistencia", "ausencias_sin_justificar": "Sin justificar"},
            {"parlamentario": W.f_dip(prof), "partido": W.f_partido(prof), "asistencia": W.f_pct, "ausencias_sin_justificar": W.f_int}, 10)}</div></div>"""

    def sec_partidos(self, prof, base):
        out = []
        for grupo, tit in [("bloque", "Por bloque"), ("partido", "Por partido")]:
            t = A.perfil_voto(base, grupo, solo_disputadas=True, min_votaciones=1).join(
                A.cohesion(base, grupo)[["cohesion", "miembros"]]).reset_index()
            t = t[~t[grupo].isin(["Sin dato"])].sort_values("miembros", ascending=False)
            out.append(f"<h3>{tit}</h3>" + W.tabla(t, {grupo: tit.split()[-1].capitalize(), "miembros": "Diputados",
                                                         "cohesion": "Cohesión", "pct_si": "% Sí", "pct_no": "% No",
                                                         "participacion": "Particip."},
                                                    {"bloque": W.f_bloque, "partido": W.f_partido(prof), "pct_si": W.f_pct, "pct_no": W.f_pct,
                                                     "participacion": W.f_pct, "miembros": W.f_int,
                                                     "cohesion": lambda v, r: f'<td>{W.hbar(v, 1, f"{v:.2f}", 90)}</td>' if pd.notna(v) else "<td></td>"},
                                                    30))
        m = A.acuerdo(base, "bloque")
        if not m.empty and len(m) > 1:
            th = "".join(f"<th>{W.e(A.bloque_corto(c))}</th>" for c in m.columns)
            filas = "".join(f"<tr><th>{W.f_bloque(i)}</th>" + "".join(
                (W.calor(m.loc[i, c], divergente=False) if i != c else "<td></td>") for c in m.columns) + "</tr>" for i in m.index)
            out.append(f'<h3>¿Qué bloques votan juntos?</h3><p class="nota">% de votaciones disputadas en que la mayoría de ambos votó igual.</p>'
                       f'<div class="tabla"><table><tr><th></th>{th}</tr>{filas}</table></div>')
        return "".join(out)

    def sec_temas(self, base):
        t = A.tema_por_grupo(base, "bloque", min_votaciones=5)
        out = ['<p class="nota">% de votos a favor de cada bloque en votaciones disputadas, por tema. Más contraste = más votos a favor; 50% = mitad y mitad.</p>']
        if not t.empty:
            orden = [b for b in W.orden_bloques(t.columns)]
            t = t[orden]
            th = "".join(f"<th>{W.f_bloque(c)}</th>" for c in t.columns)
            filas = "".join(f"<tr><td>{W.e(i)}</td>" + "".join(W.calor(t.loc[i, c]) for c in t.columns) + "</tr>" for i in t.index)
            out.append(f'<div class="tabla"><table><tr><th>Tema</th>{th}</tr>{filas}</table></div>')
        ini = A.iniciativa_por_grupo(base, "bloque")
        if not ini.empty:
            ini = ini[[c for c in W.orden_bloques(ini.columns)]]
            th = "".join(f"<th>{W.f_bloque(c)}</th>" for c in ini.columns)
            filas = "".join(f"<tr><td>{W.e(i)}</td>" + "".join(W.calor(ini.loc[i, c]) for c in ini.columns) + "</tr>" for i in ini.index)
            out.append(f'<h3>Proyectos del Gobierno (mensaje) vs. de parlamentarios (moción)</h3>'
                       f'<div class="tabla"><table><tr><th></th>{th}</tr>{filas}</table></div>')
        for g, tit in [("rango_edad", "Por rango etario"), ("zona", "Por zona")]:
            pv = A.perfil_voto(base, g, solo_disputadas=True, min_votaciones=1).reset_index()
            out.append(f"<h3>{tit}</h3>" + W.tabla(pv.sort_values(g), {g: tit.split()[-1].capitalize(), "pct_si": "% Sí", "pct_no": "% No",
                                                                      "participacion": "Particip.", "votaciones": "Votos"},
                                                    {"pct_si": W.f_pct, "pct_no": W.f_pct, "participacion": W.f_pct, "votaciones": W.f_int}))
        return "".join(out)

    def sec_proyectos(self, prof):
        p = self.proy
        cb = A.cuellos_de_botella(p).reset_index() if not p.empty else pd.DataFrame()
        est = A.estancados(p) if not p.empty else pd.DataFrame()
        fm = {"boletin": W.f_bol(prof), "nombre": lambda v, r: W.e(str(v)[:80])}
        mx = cb["mediana_dias_a_sala"].max() if not cb.empty else 1
        return f"""<p class="nota">Índice de relevancia = <b>proxy</b> para priorizar (Ejecutivo, urgencia, quórum especial, Hacienda,
volumen de votaciones, disputa, autores de varios bloques). No mide impacto real.</p>
<h3>Más relevantes</h3>{W.tabla(p, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "tipo_iniciativa": "Iniciativa", "n_votaciones": "Votaciones", "relevancia": "Relevancia"}, fm, 10)}
<h3>Dónde se atascan (días desde ingreso hasta la primera votación en Sala)</h3>
{W.tabla(cb, {"tema": "Tema", "proyectos": "Proyectos", "mediana_dias_a_sala": "Mediana", "p75_dias_a_sala": "p75", "pct_publicados": "% ya es ley"},
         {"mediana_dias_a_sala": lambda v, r: f'<td>{W.hbar(v, mx, f"{v:.0f} días", 140)}</td>' if pd.notna(v) else "<td></td>",
          "p75_dias_a_sala": W.f_int, "pct_publicados": W.f_pct, "proyectos": W.f_int}, 20)}
<h3>Estancados (sin votarse hace más de 120 días y sin publicarse)</h3>
{W.tabla(est, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "dias_desde_ultima_votacion": "Días sin votarse"}, {**fm, "dias_desde_ultima_votacion": W.f_int}, 10)}"""

    def sec_costo(self, prof):
        pr = self.prod.copy()
        if pr.empty:
            return '<p class="nota">Sin datos.</p>'
        dieta = A._yaml("temas.yaml").get("dieta_bruta_mensual_clp")
        cols = {"parlamentario": "Diputado/a", "partido": "Partido", "mociones": "Mociones", "mociones_en_sala": "En Sala",
                "mociones_ley": "Son ley", "participacion": "Particip.", "asistencia": "Asistencia", "gasto_mensual_prom": "Gasto op. mensual"}
        fm = {"parlamentario": W.f_dip(prof), "partido": W.f_partido(prof), "participacion": W.f_pct, "asistencia": W.f_pct,
              "gasto_mensual_prom": lambda v, r: f'<td class="n">${W.num(v)}</td>' if pd.notna(v) else "<td></td>"}
        return f"""<p class="nota">Descriptivo, no un ranking de calidad. Dieta bruta mensual igual para todos: ${W.num(dieta)}.
El gasto operacional financia oficina distrital, traslados y difusión; compáralo dentro de la misma zona.</p>
{W.tabla(pr.sort_values("mociones", ascending=False) if "mociones" in pr else pr, {k: v for k, v in cols.items() if k in pr}, fm, 25)}
<p class="nota">Tabla completa en <a href="{prof}diputados.html">Diputados</a>.</p>"""

    # ------------------------------------------------------------------ páginas
    def pagina_dia(self, claves_dia):
        prof = "../"
        v = self._vot_periodo(self.f)
        top = v.sort_values("margen").iloc[0] if not v.empty else None
        dest = ""
        if top is not None:
            dest = (f'<h3>Votación destacada: {W.e(top["resultado"])} {int(top["total_si"])}–{int(top["total_no"])}</h3>'
                    f'<p class="nota"><a href="{prof}proyecto/{W.e(top["boletin"])}.html">{W.e(top["proyecto"])}</a> · {W.e(top["tema"])}</p>'
                    + W.leyenda_voto() + self._posicion_partidos(top["votacion_id"], prof))
        cuerpo = f"""{self._kpis_periodo(v, self.f)}
<h2 id="claves">Claves del día</h2>{W.claves(claves_dia, prof)}
<h2 id="sala">1. Votaciones en Sala</h2>{self._tabla_votaciones(v, prof)}{dest}
<h2 id="personas">2. Personas</h2>{self.sec_personas(prof, self.rec)}
<h2 id="partidos">3. Partidos y bloques</h2>{self.sec_partidos(prof, self.rec)}
<h2 id="temas">4. Temas, edad y territorio</h2>{self.sec_temas(self.rec)}
<h2 id="proyectos">5. Proyectos</h2>{self.sec_proyectos(prof)}
<h2 id="costo">6. Trabajo y costo</h2>{self.sec_costo(prof)}"""
        return self.escribir(f"dia/{self.dstr}.html", f"Detalle del {fecha_larga(self.f)}", cuerpo, ante="DETALLE · CÁMARA · DÍA", sub=
                             f'Votaciones del día y contexto de los últimos {VENTANA} días · <a href="../semana/{self.dstr}.html">Ver la semana</a>')

    def pagina_semana(self, claves_sem, paquete=None):
        prof = "../"
        desde = self.f - pd.Timedelta(days=6)
        v = self._vot_periodo(desde)
        base = self.df[self.df["fecha"] >= desde]
        avanzan = self.proy[(self.proy["ultima_votacion"] >= desde)].sort_values("relevancia", ascending=False) if not self.proy.empty else self.proy
        gal = ""
        if paquete:
            gal = (f'<h2 id="contenido">Paquete de contenido de la semana</h2><p>{len(paquete["piezas"])} piezas propuestas para Instagram, '
                   f'con textos, cifras, fuentes y datos para los gráficos: <a href="{prof}contenido/{self.dstr}/paquete.md">paquete.md</a> · '
                   f'<a href="{prof}contenido/{self.dstr}/paquete.json">paquete.json</a></p>' + W.tabla(
                       pd.DataFrame(paquete["piezas"]), {"id": "Pieza", "pilar": "Pilar", "titular": "Titular"}, max_filas=20))
        cuerpo = f"""{self._kpis_periodo(v, desde)}
<h2>Claves de la semana</h2>{W.claves(claves_sem, prof)}
<h2>Proyectos que se votaron</h2>{W.tabla(avanzan, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "n_votaciones": "Votaciones (total)", "relevancia": "Relevancia"},
                                         {"boletin": W.f_bol(prof), "nombre": lambda x, r: W.e(str(x)[:90])}, 25)}
<h2>Votaciones más reñidas</h2>{self._tabla_votaciones(v.sort_values("margen"), prof, 15)}
<h2>Partidos y bloques esta semana</h2>{self.sec_partidos(prof, base)}
{gal}"""
        return self.escribir(f"semana/{self.dstr}.html", f"Semana del {fecha_larga(desde)} al {fecha_larga(self.f)}", cuerpo, ante="RESUMEN · CÁMARA · SEMANA")

    def pagina_proyecto(self, b):
        prof = "../"
        r = self.proy[self.proy["boletin"] == b]
        r = r.iloc[0] if not r.empty else pd.Series({"boletin": b})
        v = self.vot[self.vot["boletin"] == b].sort_values("fecha").copy()
        if v.empty:
            return None
        vp = store.read("votaciones_proyecto", self.data)
        if not vp.empty:
            v = v.merge(vp[["votacion_id", "articulo", "tramite_constitucional"]], on="votacion_id", how="left")
        au = store.read("autores", self.data)
        autores = au[au["boletin"] == b].merge(self.dim[["diputado_id", "parlamentario", "partido", "bloque"]], on="diputado_id", how="left") if not au.empty else pd.DataFrame()
        d = self.df[self.df["boletin"] == b]
        clave = v.sort_values("margen").iloc[0]
        pb = d[d["opcion"].isin(["Si", "No"])].groupby("bloque")["opcion"].apply(lambda s: (s == "Si").mean())
        ficha = W.kpis([
            (W.e(A.tema_de(b)), "tema"), (W.e(r.get("tipo_iniciativa") or "–"), "iniciativa"),
            (W.e(pd.to_datetime(r.get("fecha_ingreso")).strftime("%d-%m-%Y") if pd.notna(r.get("fecha_ingreso")) else "–"), "ingreso"),
            (len(v), "votaciones en Sala"),
            ("Sí" if r.get("publicado") is True else "No", "publicado como ley"),
            (W.num(r.get("relevancia"), 1) if pd.notna(r.get("relevancia")) else "–", "relevancia (proxy)")])
        senado = ""
        if pd.notna(r.get("etapa")) or pd.notna(r.get("urgencia_actual")):
            senado = f'<p>Estado en el Senado: <b>{W.e(r.get("etapa"))}</b> {W.e(r.get("subetapa") or "")} · urgencia: {W.e(r.get("urgencia_actual") or "sin urgencia")}</p>'
        cuerpo = f"""{ficha}{senado}
<p><a href="{W.URL_TRAMITACION.format(b)}" target="_blank" rel="noopener">Ver tramitación oficial</a></p>
<h2>Cómo votó cada bloque (todas las votaciones del proyecto)</h2>
{W.tabla(pb.reset_index().rename(columns={"opcion": "pct_si"}), {"bloque": "Bloque", "pct_si": "% Sí"}, {"bloque": W.f_bloque, "pct_si": lambda x, r_: W.calor(x)})}
<h2>Votación clave: {W.e(clave["descripcion"])} ({int(clave["total_si"])}–{int(clave["total_no"])}, {W.e(clave["resultado"])})</h2>
<p class="nota">La votación más reñida del proyecto. {W.e(clave.get("articulo") or "")}</p>
{W.leyenda_voto()}{self._posicion_partidos(clave["votacion_id"], prof)}
<h2>Todas las votaciones</h2>
{W.tabla(v, {"fecha": "Fecha", "tramite_constitucional": "Trámite", "articulo": "Artículo / tipo", "barra": "Votos", "total_si": "Sí", "total_no": "No", "resultado": "Resultado"}, {
            "fecha": lambda x, r_: x.strftime("%d-%m-%Y"),
            "articulo": lambda x, r_: W.e(str(x)[:60]) if pd.notna(x) else W.e(r_["descripcion"]),
            "barra": lambda x, r_: W.barra_voto(r_["total_si"], r_["total_no"], r_["total_abstencion"]),
            "resultado": lambda x, r_: f'<a href="{W.URL_VOTACION.format(int(r_["votacion_id"]))}" target="_blank" rel="noopener">{W.e(x)}</a>'}, 200)}
<h2>Autores</h2>
{W.tabla(autores, {"parlamentario": "Diputado/a", "partido": "Partido", "bloque": "Bloque"}, {"parlamentario": W.f_dip(prof), "partido": W.f_partido(prof), "bloque": W.f_bloque}, 30,
         vacio="Sin autores diputados (mensaje del Ejecutivo o moción del Senado).")}"""
        return self.escribir(f"proyecto/{b}.html", str(self.nombres.get(b) or f"Boletín {b}")[:160], cuerpo,
                             ante=f"PROYECTO · BOLETÍN {b} · {A.tema_de(b).upper()}")

    def pagina_diputado(self, fila):
        prof = "../"
        did = int(fila["diputado_id"])
        d = self.df[self.df["diputado_id"] == did]
        pvd = A.perfil_voto(self.df[self.df["votacion_id"].isin(self.vot.loc[self.vot["disputada"], "votacion_id"])
                                    & (self.df["diputado_id"] == did)], "diputado_id", min_votaciones=1)
        pr = self.prod[self.prod["diputado_id"] == did]
        pr = pr.iloc[0] if not pr.empty else pd.Series(dtype=object)
        dsc = self.disc[self.disc["diputado_id"] == did]
        prom_part = self.prod[self.prod["partido"] == fila.get("partido")][["participacion", "asistencia"]].mean(numeric_only=True)
        prom_cam = self.prod[["participacion", "asistencia"]].mean(numeric_only=True)
        g = lambda s, k: s.get(k) if isinstance(s, pd.Series) else None  # noqa: E731
        k = [(W.pct(g(pr, "participacion")), "participación en votaciones"),
             (W.pct(g(pr, "asistencia")), "asistencia a Sala"),
             (W.pct(pvd["pct_no"].iloc[0]) if not pvd.empty else "–", "% No en disputadas"),
             (W.pct(dsc["tasa"].iloc[0]) if not dsc.empty else "–", "votos contra su partido"),
             (W.num(g(pr, "mociones")) or "0", "mociones firmadas"),
             (W.num(g(pr, "mociones_ley")) or "0", "de ellas son ley"),
             ("$" + W.num(g(pr, "gasto_mensual_prom")) if pd.notna(g(pr, "gasto_mensual_prom")) else "–", "gasto op. mensual")]
        comp = pd.DataFrame([
            {"m": "Participación", "yo": g(pr, "participacion"), "partido": prom_part.get("participacion"), "camara": prom_cam.get("participacion")},
            {"m": "Asistencia", "yo": g(pr, "asistencia"), "partido": prom_part.get("asistencia"), "camara": prom_cam.get("asistencia")}])
        # votos contra el partido (últimos)
        contra = pd.DataFrame()
        if not d.empty:
            dd = d[d["votacion_id"].isin(self.vot.loc[self.vot["disputada"], "votacion_id"]) & d["opcion"].isin(["Si", "No", "Abstencion"])]
            pp = A.posicion_grupo(self.df[self.df["votacion_id"].isin(dd["votacion_id"]) & (self.df["partido"] == fila.get("partido"))], "partido")
            dd = dd.merge(pp[["votacion_id", "posicion"]], on="votacion_id", how="left")
            contra = dd[(dd["posicion"].isin(["Si", "No", "Abstencion"])) & (dd["opcion"] != dd["posicion"])].sort_values("fecha", ascending=False)
            contra["proyecto"] = contra["boletin"].map(self.nombres).fillna(contra["descripcion"])
        recientes = d.sort_values("fecha", ascending=False).head(25).copy() if not d.empty else d
        if not recientes.empty:
            recientes["proyecto"] = recientes["boletin"].map(self.nombres).fillna(recientes["descripcion"])
        au = store.read("autores", self.data)
        mociones = (au[au["diputado_id"] == did].merge(self.proy[["boletin", "nombre", "tema", "primera_votacion", "publicado"]], on="boletin", how="left")
                    if not au.empty else pd.DataFrame())
        info = " · ".join(x for x in [
            f'<a href="../partido/{W.slug(fila.get("partido"))}.html">{W.e(fila.get("partido"))}</a>',
            W.f_bloque(fila.get("bloque")),
            f'Distrito {int(fila["distrito"])}' if pd.notna(fila.get("distrito")) else "",
            W.e(fila.get("region") or ""), f'{int(fila["edad"])} años' if pd.notna(fila.get("edad")) else "",
            W.e(fila.get("bancada") or "")] if x)
        fmv = {"fecha": lambda x, r: x.strftime("%d-%m-%Y"), "boletin": W.f_bol(prof),
               "proyecto": lambda x, r: W.e(str(x)[:80])}
        fmv["opcion"] = lambda x, r: W.punto_voto(x)
        cuerpo = f"""<p>{info}</p>{W.kpis(k)}
<h3>Comparado con su partido y la Cámara</h3>
{W.tabla(comp, {"m": "", "yo": "Este diputado/a", "partido": "Su partido", "camara": "Cámara"}, {"yo": W.f_pct, "partido": W.f_pct, "camara": W.f_pct})}
<h2>Votó distinto a su partido</h2>
{W.tabla(contra, {"fecha": "Fecha", "boletin": "Boletín", "proyecto": "Proyecto", "opcion": "Su voto", "posicion": "Su partido"}, {**fmv, "posicion": fmv["opcion"]}, 15, vacio="No registra votos distintos a su partido en votaciones disputadas.")}
<h2>Mociones que firmó</h2>
{W.tabla(mociones, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "primera_votacion": "Llegó a Sala", "publicado": "Es ley"},
         {"boletin": W.f_bol(prof), "nombre": lambda x, r: W.e(str(x)[:80]),
          "primera_votacion": lambda x, r: "Sí" if pd.notna(x) else "No", "publicado": lambda x, r: "Sí" if x is True else "No"}, 50, vacio="Sin mociones registradas.")}
<h2>Últimas votaciones</h2>
{W.tabla(recientes, {"fecha": "Fecha", "boletin": "Boletín", "proyecto": "Proyecto", "opcion": "Su voto", "resultado": "Resultado"}, fmv, 25)}"""
        return self.escribir(f"diputado/{did}.html", str(fila.get("nombre") or fila.get("parlamentario")), cuerpo,
                             ante="¿Y MI DIPUTADO? · FICHA" + (f' · DISTRITO {int(fila["distrito"])}' if pd.notna(fila.get("distrito")) else ""))

    def pagina_partido(self, partido, miembros):
        prof = "../"
        d = self.df[self.df["partido"] == partido]
        co = A.cohesion(self.df, "partido")
        ac = A.acuerdo(self.rec, "partido")
        fila_ac = ac.loc[partido].drop(partido).sort_values(ascending=False).reset_index() if partido in ac.index else pd.DataFrame()
        if not fila_ac.empty:
            fila_ac.columns = ["otro", "acuerdo"]
        tm = A.tema_por_grupo(self.rec, "partido", min_votaciones=5)
        tm = tm[[partido]].dropna().reset_index().rename(columns={partido: "pct_si"}) if partido in tm.columns else pd.DataFrame()
        pr = self.prod[self.prod["partido"] == partido]
        dd = d[d["votacion_id"].isin(self.vot.loc[self.vot["disputada"], "votacion_id"])].copy()
        mensual = pd.DataFrame()
        if not dd.empty:
            dd["mes"] = dd["fecha"].dt.to_period("M").astype(str)
            mensual = A.posicion_grupo(dd, "partido").merge(dd[["votacion_id", "mes"]].drop_duplicates(), on="votacion_id").groupby("mes")["rice"].mean().reset_index()
        bloque = miembros["bloque"].mode().iat[0] if not miembros.empty else ""
        cuerpo = f"""<p>{W.f_bloque(bloque)} · {len(miembros)} diputados/as</p>
{W.kpis([(f'{co.loc[partido, "cohesion"]:.2f}' if partido in co.index else "–", "cohesión (disputadas)"),
         (W.pct(pr["participacion"].mean()), "participación promedio"), (W.pct(pr["asistencia"].mean()) if "asistencia" in pr else "–", "asistencia promedio"),
         (W.num(pr["mociones"].sum()) if "mociones" in pr else "–", "mociones firmadas")])}
<div class="dos"><div><h3>Con quién vota (últimos {VENTANA} días)</h3>
{W.tabla(fila_ac, {"otro": "Partido", "acuerdo": "% coincidencia"}, {"otro": W.f_partido(prof), "acuerdo": lambda v, r: f'<td>{W.hbar(v, 1, W.pct(v), 120)}</td>'}, 20)}</div>
<div><h3>Cohesión mes a mes</h3>
{W.tabla(mensual, {"mes": "Mes", "rice": "Cohesión"}, {"rice": lambda v, r: f'<td>{W.hbar(v, 1, f"{v:.2f}", 120)}</td>'}, 24)}
<h3>% Sí por tema</h3>{W.tabla(tm, {"tema": "Tema", "pct_si": "% Sí"}, {"pct_si": lambda x, r: W.calor(x)}, 20)}</div></div>
<h2>Integrantes</h2>
{W.tabla(pr.sort_values("participacion", ascending=False), {"parlamentario": "Diputado/a", "distrito": "Distrito", "participacion": "Particip.", "asistencia": "Asistencia", "pct_no": "% No", "mociones": "Mociones", "gasto_mensual_prom": "Gasto op. mensual"},
         {"parlamentario": W.f_dip(prof), "participacion": W.f_pct, "asistencia": W.f_pct, "pct_no": W.f_pct, "distrito": W.f_int,
          "gasto_mensual_prom": lambda v, r: f'<td class="n">${W.num(v)}</td>' if pd.notna(v) else "<td></td>"}, 80)}"""
        return self.escribir(f"partido/{W.slug(partido)}.html", partido, cuerpo, ante="PARTIDO · FICHA")

    # ------------------------------------------------------------------ índices
    def indices(self):
        pr = self.prod.copy()
        self.escribir("diputados.html", "Diputados y diputadas", W.tabla(
            pr.sort_values("parlamentario"), {"parlamentario": "Diputado/a", "partido": "Partido", "bloque": "Bloque", "distrito": "Distrito", "rango_edad": "Edad",
                                              "participacion": "Particip.", "asistencia": "Asistencia", "pct_no": "% No", "mociones": "Mociones", "mociones_ley": "Son ley",
                                              "gasto_mensual_prom": "Gasto op. mensual"},
            {"parlamentario": W.f_dip(""), "partido": W.f_partido(""), "bloque": W.f_bloque, "participacion": W.f_pct, "asistencia": W.f_pct, "pct_no": W.f_pct,
             "distrito": W.f_int, "gasto_mensual_prom": lambda v, r: f'<td class="n">${W.num(v)}</td>' if pd.notna(v) else "<td></td>"}, 400),
            "Todo el periodo con datos. Haz clic en un nombre para ver su ficha.")
        t = A.perfil_voto(self.df, "partido", solo_disputadas=True, min_votaciones=1).join(A.cohesion(self.df, "partido")[["cohesion", "miembros"]]).reset_index()
        t = t[t["partido"] != "Sin dato"].sort_values("miembros", ascending=False)
        t["bloque"] = t["partido"].map(self.dim.groupby("partido")["bloque"].agg(lambda s: s.mode().iat[0]))
        self.escribir("partidos.html", "Partidos", W.tabla(t, {"partido": "Partido", "bloque": "Bloque", "miembros": "Diputados", "cohesion": "Cohesión", "pct_si": "% Sí", "pct_no": "% No", "participacion": "Particip."},
                                                         {"partido": W.f_partido(""), "bloque": W.f_bloque, "pct_si": W.f_pct, "pct_no": W.f_pct, "participacion": W.f_pct, "miembros": W.f_int}, 60))
        p = self.proy
        self.escribir("proyectos.html", "Proyectos votados", W.tabla(
            p, {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "tipo_iniciativa": "Iniciativa", "ultima_votacion": "Última votación",
                "n_votaciones": "Votaciones", "publicado": "Es ley", "relevancia": "Relevancia"},
            {"boletin": W.f_bol(""), "nombre": lambda x, r: W.e(str(x)[:90]),
             "ultima_votacion": lambda x, r: x.strftime("%d-%m-%Y") if pd.notna(x) else "", "publicado": lambda x, r: "Sí" if x is True else ""}, 1000),
            "Ordenados por relevancia (proxy). Haz clic en el boletín para ver su reporte.")

    def pagina_hallazgos(self):
        h = H.historial(self.data)
        if h.empty:
            cuerpo = '<p class="nota">Aún no hay hallazgos guardados.</p>'
        else:
            bloques = []
            for fecha, g in h.groupby("fecha", sort=False):
                bloques.append(f"<h2>{W.e(fecha_larga(pd.Timestamp(fecha)))}</h2>" + W.claves(g.to_dict("records")))
            cuerpo = "".join(bloques[:60])
        self.escribir("hallazgos.html", "Hallazgos", cuerpo, "Lo más interesante que detecta el sistema cada día, del más reciente al más antiguo.")

    def archivo(self):
        dias = sorted((p.stem for p in (self.out / "dia").glob("*.html")), reverse=True)
        sems = sorted((p.stem for p in (self.out / "semana").glob("*.html")), reverse=True)
        cuerpo = ('<div class="dos"><div><h2>Semanas</h2><div class="grid-links">' + "".join(f'<a href="semana/{d}.html">Semana al {d}</a>' for d in sems)
                  + '</div></div><div><h2>Días</h2><div class="grid-links">' + "".join(f'<a href="dia/{d}.html">{d}</a>' for d in dias) + "</div></div></div>")
        self.escribir("archivo.html", "Archivo", cuerpo)

    def metodo(self):
        self.escribir("metodo.html", "Método y fuentes", """<ul>
<li><b>Fuentes.</b> Datos Abiertos de la Cámara (votaciones, voto a voto, proyectos, autores, asistencia, militancias); sitio web de la Cámara
(distrito, bancada, pacto, gastos operacionales); servicio público de tramitación del Senado.</li>
<li><b>Votación disputada.</b> La minoría (Sí o No) obtuvo al menos 10% de los votos emitidos. Las unanimidades no distinguen a los grupos.</li>
<li><b>Partido</b> vigente a la fecha de cada votación. <b>Bloque</b> = pacto electoral de las parlamentarias 2025. <b>Tema</b> = comisión de destino según el código del boletín.</li>
<li><b>Cohesión</b> (índice de Rice) = |Sí − No| / (Sí + No) dentro del grupo; 1 = todos votan igual.</li>
<li><b>Hallazgos.</b> Detectores automáticos (votaciones reñidas, quórum no alcanzado, bloques divididos, alianzas inusuales, votos contra el
partido, proyectos que llegan a Sala tras larga espera, leyes publicadas, mensajes rechazados, asistencia). Se ordenan por un puntaje de interés.</li>
<li><b>Relevancia</b> de un proyecto: índice proxy que suma señales visibles (Ejecutivo, urgencia, quórum especial, Hacienda, volumen, disputa,
transversalidad de autores). Sirve para priorizar qué mirar; no mide impacto.</li>
<li><b>Trabajo y costo</b> es descriptivo. Firmar mociones no equivale a legislar bien y el gasto depende del distrito.</li>
<li>Código y datos: el repositorio de este sitio en GitHub.</li></ul>""")

    # ------------------------------------------------------------------ todo
    def generar(self, semanal: bool = False, max_proyectos: int = 400) -> Path:
        claves_dia, _ = self.hallazgos(self.f, "dia")
        claves_sem, _ = self.hallazgos(self.f - pd.Timedelta(days=6), "semana")
        H.guardar(claves_dia + claves_sem, self.data)
        imgs = []
        if semanal:
            from . import contenido as C
            self.paquete = C.generar(self, claves_sem)
        self.pagina_dia(claves_dia)
        sem_existente = (self.out / "semana" / f"{self.dstr}.html").exists()
        if semanal or not sem_existente:
            self.pagina_semana(claves_sem, getattr(self, "paquete", None))
        # fichas
        recientes = self.proy[self.proy["ultima_votacion"] >= self.f - pd.Timedelta(days=30)]["boletin"] if not self.proy.empty else []
        objetivo = list(dict.fromkeys(list(recientes) + list(self.proy["boletin"].head(max_proyectos)) if not self.proy.empty else []))
        for b in objetivo:
            self.pagina_proyecto(b)
        for _, fila in self.dim.merge(self.prod[["diputado_id", "distrito"]].rename(columns={"distrito": "_d"}), on="diputado_id", how="left").iterrows():
            self.pagina_diputado(fila)
        for partido, m in self.dim.groupby("partido"):
            if partido not in ("Sin dato", None):
                self.pagina_partido(partido, m)
        self.indices()
        self.pagina_hallazgos()
        self.metodo()
        # portada
        v = self._vot_periodo(self.f)
        portada = f"""<p class="sub">Qué se votó, quién votó qué y cómo te afecta. Último día con votaciones en Sala: {fecha_larga(self.f)}.</p>
{self._kpis_periodo(v, self.f)}
<h2>Claves del día</h2>{W.claves(claves_dia)}
<p><a href="dia/{self.dstr}.html">Ver el detalle completo del día →</a></p>
<h2>Lo destacado de la semana</h2>{W.claves(claves_sem)}
<p><a href="semana/{self.dstr}.html">Ver el resumen de la semana →</a> · <a href="hallazgos.html">Todos los hallazgos →</a></p>
<h2>Proyectos más relevantes votados en los últimos 30 días</h2>
{W.tabla(self.proy[self.proy["ultima_votacion"] >= self.f - pd.Timedelta(days=30)] if not self.proy.empty else self.proy,
         {"boletin": "Boletín", "nombre": "Proyecto", "tema": "Tema", "n_votaciones": "Votaciones", "relevancia": "Relevancia"},
         {"boletin": W.f_bol(""), "nombre": lambda x, r: W.e(str(x)[:90])}, 8)}"""
        self.escribir("index.html", "Lo que se vota te toca", portada, ante=f"HOY · CÁMARA · {fecha_larga(self.f).upper()}")
        self.archivo()
        # datos descargables
        dd = self.out / "datos" / self.dstr
        dd.mkdir(parents=True, exist_ok=True)
        v.to_csv(dd / "votaciones_dia.csv", index=False)
        self.prod.to_csv(dd / "diputados.csv", index=False)
        self.proy.to_csv(dd / "proyectos.csv", index=False)
        return self.out / "index.html"


def fecha_larga(f) -> str:
    return W.fecha_es(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=store.DATA)
    ap.add_argument("--out", type=Path, default=Path("site"))
    ap.add_argument("--fecha")
    ap.add_argument("--marca", default=None)
    ap.add_argument("--semanal", action="store_true", help="Generar además el paquete de contenido semanal para Instagram")
    a = ap.parse_args()
    print(Sitio(a.data, a.out, a.fecha, a.marca).generar(semanal=a.semanal))


if __name__ == "__main__":
    main()
