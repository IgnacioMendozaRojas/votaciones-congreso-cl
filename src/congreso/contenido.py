"""Paquete de contenido semanal para Instagram (sin diseño).

Lo consume la conversación/equipo de diseño de Cívico, que lo convierte en piezas con la
identidad de marca. Este módulo solo entrega: qué contar, con qué cifras, de qué fuente,
con qué datos para el gráfico y qué hay que verificar antes de publicar.

Salida (por semana, fecha = último día con votaciones):
    contenido/AAAA-MM-DD/paquete.json      estructura completa (máquina)
    contenido/AAAA-MM-DD/paquete.md        lo mismo, legible (persona / otra conversación)
    contenido/AAAA-MM-DD/<id>.csv          datos de cada gráfico

Pilares (manual de marca Cívico): La votación de la semana · Ojo al dato · ¿Y mi diputado? ·
Explicado simple · Tu turno. Tono: hechos primero, cifras concretas, jerga traducida,
máx. ~40 palabras por lámina, fuente siempre, pregunta de cierre.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from . import analysis as A
from . import store
from . import web as W

HASHTAGS = "#CongresoChile #civicocl #DatosAbiertos #Chile"

# Traducción de jerga legislativa (regla de tono 4)
JERGA = [
    (r"primer tr[aá]mite", "primer paso: se vota en la cámara donde ingresó"),
    (r"segundo tr[aá]mite", "segundo paso: lo revisa la otra cámara"),
    (r"tercer tr[aá]mite", "tercer paso: la cámara de origen vota los cambios que hizo la otra"),
    (r"comisi[oó]n mixta", "una comisión de diputados y senadores busca un acuerdo"),
    (r"veto|observaciones", "el Presidente propuso cambios y el Congreso los vota"),
    (r"en general", "se votó la idea del proyecto"),
    (r"en particular", "se votaron los detalles, artículo por artículo"),
]


def traducir(texto: str | None) -> str:
    t = (texto or "").lower()
    for pat, simple in JERGA:
        if re.search(pat, t):
            return simple
    return ""


def _nombre(s, b, n=110):
    nom = str(s.nombres.get(b) or f"Boletín {b}")
    return nom if len(nom) <= n else nom[: n - 1].rsplit(" ", 1)[0] + "…"


def _conteo_partidos(s, votacion_id) -> pd.DataFrame:
    v = s.df[s.df["votacion_id"] == votacion_id]
    pp = A.posicion_grupo(v, "partido")
    pp = pp[pp["partido"] != "Sin dato"].rename(columns={"Si": "a_favor", "No": "en_contra", "Abstencion": "abstencion",
                                                         "No vota": "ausente_o_no_voto"})
    pp["total"] = pp[["a_favor", "en_contra", "abstencion", "ausente_o_no_voto"]].sum(axis=1)
    pp["bloque"] = pp["partido"].map(s.dim.groupby("partido")["bloque"].agg(lambda x: x.mode().iat[0]))
    orden = {b: i for i, b in enumerate(W.orden_bloques(pp["bloque"].dropna().unique()))}
    pp["_o"] = pp["bloque"].map(orden)
    return pp.sort_values(["_o", "partido"])[["partido", "bloque", "a_favor", "en_contra", "abstencion",
                                              "ausente_o_no_voto", "total", "posicion"]]


def _ausentes(s, votacion_id) -> int:
    v = s.df[s.df["votacion_id"] == votacion_id]
    return int((v["opcion"] == "No vota").sum())


# ---------------------------------------------------------------------- piezas
def pieza_votacion_semana(s, desde, dirp):
    base = s.vot[(s.vot["fecha"] >= desde) & (s.vot["fecha"] < s.f + pd.Timedelta(days=1)) & s.vot["boletin"].notna()]
    v = base[base["disputada"]]
    if v.empty:
        v = base
    if v.empty:
        return None
    rel = s.proy.set_index("boletin")["relevancia"] if not s.proy.empty else pd.Series(dtype=float)
    v = v.assign(_rel=v["boletin"].map(rel).fillna(0), _score=lambda d: d["_rel"] + 3 * d["minoria"].fillna(0))
    r = v.sort_values("_score", ascending=False).iloc[0]
    b, vid = r["boletin"], int(r["votacion_id"])
    vp = store.read("votaciones_proyecto", s.data)
    tram = ""
    if not vp.empty and vid in set(vp["votacion_id"]):
        x = vp[vp["votacion_id"] == vid].iloc[0]
        tram = " · ".join(str(t) for t in [x.get("tramite_constitucional"), x.get("tipo_votacion_proyecto")] if pd.notna(t))
    tabla = _conteo_partidos(s, vid)
    tabla.to_csv(dirp / "P1_votacion_por_partido.csv", index=False)
    aus = _ausentes(s, vid)
    nom = _nombre(s, b)
    res = str(r["resultado"])
    favor = tabla.loc[tabla["posicion"] == "Si", "partido"].tolist()
    contra = tabla.loc[tabla["posicion"] == "No", "partido"].tolist()
    divididos = tabla.loc[tabla["posicion"] == "Dividido", "partido"].tolist()
    no_votaron = tabla.loc[tabla["posicion"] == "No votó", "partido"].tolist()
    quorum = str(r.get("quorum") or "")
    especial = quorum and "simple" not in quorum.lower()
    simple = traducir(tram) or traducir(r.get("descripcion"))
    laminas = [
        {"n": 1, "rol": "portada", "antetitulo": f"VOTACIÓN · CÁMARA · {W.fecha_es(r['fecha']).upper()}",
         "titular": f"{res} {int(r['total_si'])} a {int(r['total_no'])}",
         "bajada": f"{A.tema_de(b)}: {nom}"},
        {"n": 2, "rol": "qué se votó", "texto": f"La Cámara votó el proyecto «{nom}» (boletín {b})."
         + (f" En simple: {simple}." if simple else "")},
        {"n": 3, "rol": "el resultado", "texto": f"{int(r['total_si'])} a favor, {int(r['total_no'])} en contra, "
         f"{int(r['total_abstencion'])} abstenciones y {aus} que no votaron. Resultado: {res.lower()}."
         + (f" Necesitaba un quórum especial ({quorum})." if especial else ""),
         "grafico": "barra de votación o hemiciclo con los 4 estados en escala neutra (componentes BarraVotacion / Hemiciclo del sistema de diseño)"},
        {"n": 4, "rol": "quién votó qué", "texto": "Así votó cada partido.", "datos": "P1_votacion_por_partido.csv",
         "grafico": "una barra por partido (a favor · en contra · abstención · ausente), mismo orden y escala para todos"},
        {"n": 5, "rol": "qué sigue", "texto": "El proyecto sigue su tramitación. Revisa en qué va en la ficha oficial.",
         "nota_editorial": "Completar con el paso siguiente real leyendo la tramitación (ver fuente)."},
        {"n": 6, "rol": "tu turno", "texto": "¿Tú cómo habrías votado y por qué? Te leemos en los comentarios."},
    ]
    caption = (f"{res} {int(r['total_si'])} a {int(r['total_no'])}: {nom}.\n\n"
               f"Votaron a favor en mayoría: {', '.join(favor) or '—'}. En contra en mayoría: {', '.join(contra) or '—'}."
               + (f" Divididos: {', '.join(divididos)}." if divididos else "")
               + (f" No votaron: {', '.join(no_votaron)}." if no_votaron else "")
               + f"\n\n¿Tú cómo habrías votado y por qué?\n\nFuente: camara.cl · {W.fecha_es(r['fecha'])}\n{HASHTAGS}")
    return {
        "id": "P1", "pilar": "La votación de la semana", "formato": "carrusel 6 láminas",
        "titular": laminas[0]["titular"], "laminas": laminas, "caption": caption,
        "cifras": {"a_favor": int(r["total_si"]), "en_contra": int(r["total_no"]), "abstencion": int(r["total_abstencion"]),
                   "ausente_o_no_voto": aus, "resultado": res, "quorum": quorum, "boletin": b, "votacion_id": vid,
                   "fecha": str(r["fecha"].date())},
        "datos": ["P1_votacion_por_partido.csv"],
        "fuente": [W.URL_VOTACION.format(vid), W.URL_TRAMITACION.format(b)],
        "advertencias": [
            "El nombre del proyecto viene de la API: reescríbelo en lenguaje simple después de leer la ficha.",
            "Mostrar los 4 estados del voto (a favor, en contra, abstención, ausente) para todos los partidos.",
            "Lámina 'qué sigue': confirmar el próximo paso en la tramitación oficial antes de publicar.",
        ] + (["Partidos divididos: no atribuir una posición única a esos partidos."] if divididos else []),
        "_boletin": b, "_votacion_id": vid,
    }


def pieza_ojo_al_dato(s, claves_sem, excluir_bol, dirp, idx):
    """Un hallazgo de la semana convertido en 'Ojo al dato' (cifra protagonista + contexto)."""
    candidatos = [h for h in claves_sem if str(excluir_bol) not in str(h.enlace or "")]
    if len(candidatos) < idx:
        return None
    h = candidatos[idx - 1]
    cifra = (re.findall(r"\d+(?:[.,]\d+)?%?", h.titulo) or [""])[0]
    return {
        "id": f"P2{chr(96 + idx)}", "pilar": "Ojo al dato", "formato": "post único",
        "titular": h.titulo, "cifra_protagonista": cifra, "contexto": h.detalle,
        "laminas": [{"n": 1, "antetitulo": f"OJO AL DATO · {W.fecha_es(s.f).upper()}", "cifra": cifra,
                     "texto": h.titulo, "nota": h.detalle}],
        "caption": f"{h.titulo}.\n\n{h.detalle}\n\n¿Te sorprende? Cuéntanos por qué.\n\nFuente: camara.cl\n{HASHTAGS}",
        "tipo_hallazgo": h.tipo, "datos": [], "fuente": ["camara.cl", f"sitio: {h.enlace}" if h.enlace else "sitio: hallazgos.html"],
        "advertencias": ["Hallazgo automático: verifica la cifra en la fuente enlazada antes de publicar.",
                         "Dar contexto: un dato aislado puede sugerir más de lo que muestra."],
    }


def pieza_dato_estructural(s, dirp):
    """Ojo al dato fijo: cuánto tardan los proyectos en llegar a votarse, por tema."""
    cb = A.cuellos_de_botella(s.proy) if not s.proy.empty else pd.DataFrame()
    cb = cb[cb["proyectos"] >= 3] if not cb.empty else cb
    if cb.empty:
        return None
    cb.reset_index().to_csv(dirp / "P2c_dias_a_sala_por_tema.csv", index=False)
    d = s.proy.loc[s.proy["dias_a_primera_votacion"] >= 0, "dias_a_primera_votacion"]
    med = int(d.median())
    lento = cb.index[0]
    return {
        "id": "P2c", "pilar": "Ojo al dato", "formato": "post único o carrusel corto",
        "titular": f"Un proyecto tarda {med} días en llegar a votarse",
        "cifra_protagonista": f"{med} días",
        "contexto": f"Es la mediana entre que un proyecto ingresa y su primera votación en la Sala de la Cámara. "
                    f"El tema más lento: {lento} ({int(cb['mediana_dias_a_sala'].iloc[0])} días).",
        "laminas": [{"n": 1, "antetitulo": "OJO AL DATO · TRAMITACIÓN", "cifra": f"{med}", "texto": "días tarda, en mediana, un proyecto en llegar a votarse en la Sala."},
                    {"n": 2, "texto": "Por tema:", "datos": "P2c_dias_a_sala_por_tema.csv", "grafico": "barras horizontales, misma escala"}],
        "caption": f"{med} días: eso tarda, en mediana, un proyecto desde que ingresa hasta que la Sala lo vota por primera vez. "
                   f"El tema más lento es {lento}.\n\n¿Qué proyecto crees que debería avanzar más rápido?\n\nFuente: camara.cl\n{HASHTAGS}",
        "datos": ["P2c_dias_a_sala_por_tema.csv"], "fuente": ["camara.cl (proyectos y votaciones)"],
        "advertencias": ["Solo cuenta proyectos que ya tuvieron votación en Sala: los que nunca llegan no están (el tiempo real es mayor).",
                         "Mediana, no promedio: explicar 'la mitad tarda más'."],
    }


def pieza_mi_diputado(s, voto_clave, dirp):
    """¿Y mi diputado?: un distrito por semana, rotando los 28 (mismo formato para todos)."""
    if s.dim.empty or "distrito" not in s.dim or s.dim["distrito"].isna().all():
        return None
    semana = s.f.isocalendar().week
    distrito = int(semana % 28) + 1
    m = s.dim[s.dim["distrito"] == distrito]
    if m.empty:
        return None
    pr = s.prod[s.prod["diputado_id"].isin(m["diputado_id"])][
        [c for c in ["diputado_id", "parlamentario", "partido", "bloque", "participacion", "asistencia", "mociones", "mociones_ley"] if c in s.prod]]
    dis = s.disc[["diputado_id", "tasa"]].rename(columns={"tasa": "pct_contra_su_partido"}) if not s.disc.empty else None
    if dis is not None:
        pr = pr.merge(dis, on="diputado_id", how="left")
    if voto_clave:
        vv = s.df[(s.df["votacion_id"] == voto_clave) & s.df["diputado_id"].isin(m["diputado_id"])][["diputado_id", "opcion"]]
        pr = pr.merge(vv.rename(columns={"opcion": "voto_en_votacion_de_la_semana"}), on="diputado_id", how="left")
    pr = pr.sort_values("parlamentario")
    pr.to_csv(dirp / "P3_distrito.csv", index=False)
    region = m["region"].dropna().iloc[0] if m["region"].notna().any() else ""
    comunas = m["comunas"].dropna().iloc[0] if "comunas" in m and m["comunas"].notna().any() else ""
    return {
        "id": "P3", "pilar": "¿Y mi diputado?", "formato": "carrusel o historia",
        "titular": f"Distrito {distrito}: así votan tus diputados",
        "laminas": [{"n": 1, "antetitulo": f"¿Y MI DIPUTADO? · DISTRITO {distrito}", "titular": f"Distrito {distrito}",
                     "bajada": f"{region}. {comunas}".strip(". ")},
                    {"n": 2, "texto": f"Son {len(m)} diputados. Su participación en votaciones, asistencia y cuántas veces votaron distinto a su partido.",
                     "datos": "P3_distrito.csv", "grafico": "tabla o barras, mismas métricas y escala para cada uno"},
                    {"n": 3, "texto": "¿Cómo votó cada uno en la votación de la semana?", "datos": "P3_distrito.csv (columna voto_en_votacion_de_la_semana)"},
                    {"n": 4, "texto": "¿Es tu distrito? Revisa la ficha completa de tus diputados en el link de la bio."}],
        "caption": f"Distrito {distrito} ({region}): {len(m)} diputados. Participación, asistencia y cómo votaron esta semana.\n\n"
                   f"Cada semana revisamos un distrito distinto, con las mismas métricas para todos.\n\n¿Quieres que revisemos el tuyo?\n\nFuente: camara.cl\n{HASHTAGS}",
        "cifras": {"distrito": distrito, "region": region, "diputados": len(m)},
        "datos": ["P3_distrito.csv"], "fuente": ["camara.cl (votaciones, asistencia, fichas)"],
        "advertencias": ["Mismo formato y escala para todos los diputados del distrito (regla de imparcialidad).",
                         "Si se destaca a un diputado, usar 'foco' (rosa) solo para él; el resto en la escala neutra.",
                         "Sin fotos de parlamentarios: nombre, partido y distrito en texto.",
                         "Una ausencia puede estar justificada (licencia, misión oficial): no presentarla como falta sin ese matiz."],
    }


def pieza_explicado(s, desde, excluir_bol, dirp):
    p = s.proy[(s.proy["ultima_votacion"] >= desde) & (s.proy["boletin"] != excluir_bol)] if not s.proy.empty else s.proy
    if p is None or p.empty:
        return None
    r = p.sort_values("relevancia", ascending=False).iloc[0]
    b = r["boletin"]
    v = s.vot[s.vot["boletin"] == b].sort_values("fecha")
    v[["fecha", "descripcion", "total_si", "total_no", "total_abstencion", "resultado", "quorum"]].to_csv(dirp / "P4_votaciones_proyecto.csv", index=False)
    ini = str(r.get("tipo_iniciativa") or "")
    quien = "el Gobierno (mensaje)" if "ensaje" in ini else ("diputados (moción)" if ini else "—")
    au = store.read("autores", s.data)
    if "oci" in ini and not au.empty:
        n_aut = au[au["boletin"] == b]["diputado_id"].nunique()
        quien = f"{n_aut} diputados (moción)" + (f" de {int(r['bloques_autores'])} bloques distintos" if r.get("bloques_autores", 0) >= 2 else "")
    dias = int(r["dias_a_primera_votacion"]) if pd.notna(r.get("dias_a_primera_votacion")) else None
    estado = "ya es ley" if r.get("publicado") is True else (str(r.get("etapa")) if pd.notna(r.get("etapa")) else "en tramitación")
    nom = _nombre(s, b)
    return {
        "id": "P4", "pilar": "Explicado simple", "formato": "carrusel",
        "titular": f"¿Qué es el proyecto de {A.tema_de(b).lower()} que se votó esta semana?",
        "laminas": [{"n": 1, "antetitulo": f"EXPLICADO SIMPLE · BOLETÍN {b}", "titular": nom},
                    {"n": 2, "texto": f"Lo presentó {quien}. Tema: {A.tema_de(b)}."},
                    {"n": 3, "texto": f"Ingresó hace tiempo: tardó {dias} días en llegar a votarse en la Sala." if dias else "Fechas en la ficha oficial."},
                    {"n": 4, "texto": f"Lleva {len(v)} votaciones en la Sala. Estado: {estado}.", "datos": "P4_votaciones_proyecto.csv"},
                    {"n": 5, "rol": "qué cambia para ti", "texto": "[COMPLETAR leyendo el proyecto: qué cambia en la vida diaria y a quién afecta]"}],
        "caption": f"{nom}: qué es, quién lo presentó y en qué va.\n\n¿Qué otro proyecto quieres que expliquemos?\n\nFuente: camara.cl · senado.cl\n{HASHTAGS}",
        "cifras": {"boletin": b, "votaciones": len(v), "dias_a_sala": dias, "iniciativa": ini, "estado": estado},
        "datos": ["P4_votaciones_proyecto.csv"], "fuente": [W.URL_TRAMITACION.format(b), "https://www.bcn.cl/leyfacil (si ya es ley)"],
        "advertencias": ["La lámina 'qué cambia para ti' NO se puede generar con datos: requiere leer el proyecto.",
                         "Explicar sin evaluar: qué hace, no si es bueno o malo."],
    }


def pieza_tu_turno(p1, p2):
    if not p1:
        return None
    nom = p1["laminas"][0]["bajada"]
    encuestas = [{"pregunta": f"¿Tú cómo habrías votado? {nom[:80]}", "opciones": ["A favor", "En contra"],
                  "respuesta_real": f"{p1['cifras']['resultado']} {p1['cifras']['a_favor']}–{p1['cifras']['en_contra']}"}]
    if p2:
        encuestas.append({"pregunta": "¿Lo sabías?", "opciones": ["Sí", "No"], "dato": p2["titular"]})
    return {"id": "P5", "pilar": "Tu turno", "formato": "historias con encuesta", "titular": "¿Tú cómo habrías votado?",
            "encuestas": encuestas, "datos": [], "fuente": ["camara.cl"],
            "advertencias": ["Publicar la respuesta real en la historia siguiente, con la fuente."]}


# ---------------------------------------------------------------------- orquestación
def generar(s, claves_sem) -> dict:
    """s = instancia de sitio.Sitio (reutiliza datos ya cargados)."""
    desde = s.f - pd.Timedelta(days=6)
    dirp = s.out / "contenido" / s.dstr
    dirp.mkdir(parents=True, exist_ok=True)
    piezas = []
    p1 = _seguro(lambda: pieza_votacion_semana(s, desde, dirp))
    bol1 = p1["_boletin"] if p1 else "—"
    p2a = _seguro(lambda: pieza_ojo_al_dato(s, claves_sem, bol1, dirp, 1))
    p2b = _seguro(lambda: pieza_ojo_al_dato(s, claves_sem, bol1, dirp, 2))
    p2c = _seguro(lambda: pieza_dato_estructural(s, dirp))
    p3 = _seguro(lambda: pieza_mi_diputado(s, p1["_votacion_id"] if p1 else None, dirp))
    p4 = _seguro(lambda: pieza_explicado(s, desde, bol1, dirp))
    p5 = _seguro(lambda: pieza_tu_turno(p1, p2a))
    piezas = [p for p in [p1, p2a, p2b, p2c, p3, p4, p5] if p]
    for p in piezas:
        for k in [k for k in p if k.startswith("_")]:
            p.pop(k)
    paquete = {
        "version": 1, "semana_desde": str(desde.date()), "semana_hasta": s.dstr, "cuenta": A.config().get("cuenta_ig"),
        "ritmo_sugerido": "1 carrusel 'La votación de la semana' + 1 pieza extra (Ojo al dato o Explicado simple) + historias 3–4 días",
        "reglas": ["Hechos primero, opinión nunca", "Cifras concretas, no adjetivos", "Fuente visible en la pieza",
                   "Votos completos: a favor, en contra, abstención, no votó", "Mismo formato para todos los sectores",
                   "Votos y sectores en escala neutra de grises (a favor = mayor contraste), siempre rotulados",
                   "El único tono en un gráfico es 'foco' (rosa), para UNA persona o ítem, nunca un sector",
                   "Oxblood solo en bloques (portadas, chips, resaltador), nunca dentro de los datos",
                   "Máx. ~40 palabras por lámina", "Cerrar con una pregunta"],
        "piezas": piezas,
    }
    (dirp / "paquete.json").write_text(json.dumps(paquete, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    (dirp / "paquete.md").write_text(a_markdown(paquete), encoding="utf-8")
    return paquete


def _seguro(fn):
    try:
        return fn()
    except Exception as e:  # una pieza rota no impide las demás
        print(f"[aviso] pieza de contenido falló: {e}")
        return None


def a_markdown(paq: dict) -> str:
    out = [f"# Paquete de contenido Cívico · semana {paq['semana_desde']} → {paq['semana_hasta']}", "",
           f"Ritmo sugerido: {paq['ritmo_sugerido']}.", "", "Reglas: " + " · ".join(paq["reglas"]), ""]
    for p in paq["piezas"]:
        out += [f"## {p['id']} · {p['pilar']} ({p['formato']})", "", f"**Titular sugerido:** {p['titular']}", ""]
        if p.get("cifra_protagonista"):
            out += [f"**Cifra protagonista:** {p['cifra_protagonista']}", ""]
        if p.get("contexto"):
            out += [f"**Contexto:** {p['contexto']}", ""]
        for lam in p.get("laminas", []):
            partes = [f"{k}: {v}" for k, v in lam.items() if k != "n"]
            out.append(f"- Lámina {lam.get('n')}: " + " · ".join(partes))
        for enc in p.get("encuestas", []):
            out.append(f"- Encuesta: {enc['pregunta']} → {' / '.join(enc['opciones'])}"
                       + (f" (respuesta real: {enc['respuesta_real']})" if enc.get("respuesta_real") else "")
                       + (f" (dato: {enc['dato']})" if enc.get("dato") else ""))
        if p.get("cifras"):
            out += ["", "**Cifras:** " + " · ".join(f"{k}: {v}" for k, v in p["cifras"].items())]
        if p.get("datos"):
            out += ["", "**Datos para el gráfico:** " + ", ".join(p["datos"])]
        if p.get("caption"):
            out += ["", "**Caption (borrador):**", "", "```", p["caption"], "```"]
        out += ["", "**Fuente:** " + " · ".join(p.get("fuente", [])), "",
                "**Verificar antes de publicar:**", ""] + [f"- {a}" for a in p.get("advertencias", [])] + [""]
    return "\n".join(out)
