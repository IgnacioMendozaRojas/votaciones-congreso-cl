"""Convierte el XML de la Cámara en filas (dicts) listas para pandas.

El parser ignora los namespaces para ser robusto a cambios menores en el esquema.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET

OPCIONES = {"0": "No", "1": "Si", "2": "Abstencion", "3": "Dispensado", "4": "No vota"}


def _strip_ns(root: ET.Element) -> ET.Element:
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
        el.attrib = {k.split("}", 1)[-1]: v for k, v in el.attrib.items()}
    return root


def _root(xml: bytes) -> ET.Element:
    return _strip_ns(ET.fromstring(xml))


def _t(el: ET.Element | None, path: str, default=None):
    if el is None:
        return default
    x = el.find(path)
    if x is None or x.text is None:
        return default
    return x.text.strip()


def _v(el: ET.Element | None, path: str, default=None):
    """Atributo Valor de un nodo tipo <Resultado Valor="1">Aprobado</Resultado>."""
    if el is None:
        return default
    x = el.find(path)
    return x.get("Valor", default) if x is not None else default


def _int(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


BOLETIN_RE = re.compile(r"(\d{1,6}-\d{1,2})")


def boletin_de(descripcion: str | None) -> str | None:
    if not descripcion:
        return None
    m = BOLETIN_RE.search(descripcion.replace(".", ""))
    return m.group(1) if m else None


# La API rotula "Quórum Simple" votaciones que la Constitución (art. 52 1 c) exige con 2/5 de
# los diputados en ejercicio. Verificado con los resultados de 2026: la creación y el informe de
# comisiones investigadoras se aprueban si los Sí alcanzan 2/5 de los en ejercicio, aunque haya
# más No (p. ej. 61 Sí / 40 No aprobada; 60 Sí / 41 No rechazada).
_RE_INVESTIGADORA = re.compile(r"(creaci[oó]n|informe)\s+comisi[oó]n\s+investigadora", re.I)
QUORUM_INVESTIGADORA = "2/5 de los en ejercicio"


def quorum_corregido(descripcion, quorum):
    """Quórum efectivo de la votación (corrige rótulos conocidos de la API)."""
    if isinstance(descripcion, str) and _RE_INVESTIGADORA.search(descripcion) \
            and (not quorum or "simple" in str(quorum).lower()):
        return QUORUM_INVESTIGADORA
    return quorum


def _votacion_base(v: ET.Element) -> dict:
    desc = _t(v, "Descripcion")
    q_api = _t(v, "Quorum")
    return {
        "votacion_id": _int(_t(v, "Id")),
        "fecha": _t(v, "Fecha"),
        "descripcion": desc,
        "boletin": boletin_de(desc),
        "total_si": _int(_t(v, "TotalSi")),
        "total_no": _int(_t(v, "TotalNo")),
        "total_abstencion": _int(_t(v, "TotalAbstencion")),
        "total_dispensado": _int(_t(v, "TotalDispensado")),
        "quorum": quorum_corregido(desc, q_api),
        "quorum_api": q_api,
        "resultado": _t(v, "Resultado"),
        "tipo": _t(v, "Tipo"),
    }


def votaciones(xml: bytes) -> list[dict]:
    """retornarVotacionesXAnno -> lista de votaciones (cabecera)."""
    root = _root(xml)
    nodes = [root] if root.tag == "Votacion" else root.iter("Votacion")
    return [_votacion_base(v) for v in nodes]


def votacion_detalle(xml: bytes) -> tuple[dict, list[dict]]:
    """retornarVotacionDetalle -> (cabecera, votos individuales)."""
    root = _root(xml)
    v = root if root.tag == "Votacion" else root.find(".//Votacion")
    head = _votacion_base(v)
    votos = []
    for voto in v.iter("Voto"):
        d = voto.find("Diputado")
        op_node = voto.find("OpcionVoto")
        if op_node is None:  # ojo: un Element sin hijos es "falsy", no usar `or`
            op_node = voto.find("Opcion")
        op_val = op_node.get("Valor") if op_node is not None else None
        votos.append({
            "votacion_id": head["votacion_id"],
            "diputado_id": _int(_t(d, "Id")),
            "opcion_valor": _int(op_val),
            "opcion": OPCIONES.get(str(op_val), (op_node.text or "").strip() if op_node is not None else None),
        })
    return head, votos


def votaciones_proyecto(xml: bytes) -> list[dict]:
    """retornarVotacionesXProyectoLey -> votaciones con artículo y trámite."""
    root = _root(xml)
    out = []
    for v in root.iter("VotacionProyectoLey"):
        row = _votacion_base(v)
        row.update({
            "articulo": _t(v, "Articulo"),
            "tipo_votacion_proyecto": _t(v, "TipoVotacionProyectoLey"),
            "tramite_constitucional": _t(v, "TramiteConstitucional"),
            "tramite_reglamentario": _t(v, "TramiteReglamentario"),
        })
        out.append(row)
    return out


def proyecto(xml: bytes) -> dict:
    root = _root(xml)
    p = root if root.tag == "ProyectoLey" else root.find(".//ProyectoLey")
    if p is None:
        return {}
    autores = [a for a in p.iter("ParlamentarioAutor")]
    materias = [(_t(m, "Nombre") or (m.text or "").strip()) for m in p.iter("Materia")]
    return {
        "boletin": _t(p, "NumeroBoletin"),
        "proyecto_id": _int(_t(p, "Id")),
        "nombre": _t(p, "Nombre"),
        "fecha_ingreso": _t(p, "FechaIngreso"),
        "tipo_iniciativa": _t(p, "TipoIniciativa"),  # Mensaje (Ejecutivo) / Moción (parlamentarios)
        "camara_origen": _t(p, "CamaraOrigen"),
        "admisible": _t(p, "Admisible"),
        # La API de la Cámara NO entrega estos dos campos (verificado 2026-12-04 incluso con
        # leyes ya publicadas, p. ej. boletín 11077-07). Quedan vacíos hasta sumar otra fuente
        # (BCN / Senado); ver docs/historico/fase0_diagnostico.md.
        "fecha_publicacion": _t(p, "FechaPublicacion"),
        "numero_ley": _t(p, "NumeroLey"),
        "n_autores": len(autores),
        "materias": "; ".join(m for m in materias if m),
    }


def diputados(xml: bytes) -> tuple[list[dict], list[dict]]:
    """retornarDiputadosPeriodoActual -> (diputados, militancias)."""
    root = _root(xml)
    dips, mils = [], []
    for dp in root.iter("DiputadoPeriodo"):
        d = dp.find("Diputado")
        did = _int(_t(d, "Id"))
        nombre = " ".join(x for x in [_t(d, "Nombre"), _t(d, "ApellidoPaterno"), _t(d, "ApellidoMaterno")] if x)
        dips.append({
            "diputado_id": did,
            "nombre": nombre,
            "nombre_corto": " ".join(x for x in [_t(d, "Nombre"), _t(d, "ApellidoPaterno")] if x),
            "sexo": _t(d, "Sexo"),
            "fecha_nacimiento": _t(d, "FechaNacimiento"),
            "periodo_inicio": _t(dp, "FechaInicio"),
            "periodo_termino": _t(dp, "FechaTermino"),
        })
        for m in d.iter("Militancia"):
            p = m.find("Partido")
            mils.append({
                "diputado_id": did,
                "partido_id": _t(p, "Id"),
                "partido": _t(p, "Nombre"),
                "partido_alias": _t(p, "Alias"),
                "desde": _t(m, "FechaInicio"),
                "hasta": _t(m, "FechaTermino"),
            })
    return dips, mils


# ------------------------------------------------------------------ v2
def proyecto_autores(xml: bytes) -> list[dict]:
    """Autores (diputados) de un proyecto. Los mensajes del Ejecutivo no tienen autores."""
    root = _root(xml)
    p = root if root.tag == "ProyectoLey" else root.find(".//ProyectoLey")
    if p is None:
        return []
    bol = _t(p, "NumeroBoletin")
    out = []
    for a in p.iter("ParlamentarioAutor"):
        d = a.find("Diputado")
        did = _int(_t(d, "Id")) if d is not None else _int(_t(a, "Id"))
        if did is None:
            did = _int(_t(a, ".//Id"))
        out.append({"boletin": bol, "diputado_id": did, "orden": _int(_t(a, "Orden"))})
    return [r for r in out if r["diputado_id"] is not None]


def sesiones(xml: bytes) -> list[dict]:
    """retornarSesionesXAnno -> sesiones de Sala."""
    root = _root(xml)
    return [{
        "sesion_id": _int(_t(s, "Id")),
        "numero": _int(_t(s, "Numero")),
        "inicio": _t(s, "FechaInicio"),
        "termino": _t(s, "FechaTermino"),
        "tipo": _t(s, "Tipo"),
        "estado": _t(s, "Estado"),
    } for s in root.iter("Sesion")]


def asistencia(xml: bytes) -> list[dict]:
    """retornarSesionAsistencia -> una fila por diputado (asiste / no asiste + justificación)."""
    root = _root(xml)
    s = root if root.tag == "SesionSala" else root.find(".//SesionSala")
    sid = _int(_t(s, "Id"))
    out = []
    for a in s.iter("Asistencia"):
        d = a.find("Diputado")
        j = a.find("Justificacion")
        out.append({
            "sesion_id": sid,
            "diputado_id": _int(_t(d, "Id")),
            "asiste": _v(a, "TipoAsistencia") == "1",
            "justificacion": _t(j, "Nombre") if j is not None else None,
            "rebaja_asistencia": (_t(j, "RebajaAsistencia") == "true") if j is not None else None,
        })
    return out
