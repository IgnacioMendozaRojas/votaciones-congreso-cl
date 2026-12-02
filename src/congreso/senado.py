"""Senado: servicio XML público de tramitación (https://tramitacion.senado.cl/wspublico/).

EXPERIMENTAL: formato tomado de la documentación del servicio; no pudo verificarse en
vivo al construir el repo. El parser no distingue mayúsculas y aplana cada nodo, así
que tolera variaciones menores. Revisa el primer resultado real.

- senadores_vigentes.php            senadores en ejercicio (región, circunscripción, partido)
- votaciones.php?boletin=NNNNN       votaciones de Sala de un boletín, con voto nominal
- tramitacion.php?boletin=NNNNN      ficha y estado del proyecto (etapa, urgencia, ley)

Las votaciones del Senado se consultan por boletín, así que cubrimos los proyectos que
también pasan por la Cámara (la gran mayoría) y los que agregues en config.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
import xml.etree.ElementTree as ET

import pandas as pd

BASE = "https://tramitacion.senado.cl/wspublico"


def clave_nombre(s: str | None) -> str:
    """'Núñez Arancibia, Paulina' y 'Paulina Núñez Arancibia' -> misma clave."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(sorted(re.findall(r"[a-z]+", s)))


def _root(xml: bytes) -> ET.Element:
    xml = re.sub(rb"<\?xml[^>]*encoding=[\"']?iso-8859-1[\"']?[^>]*\?>", b"", xml)
    try:
        return ET.fromstring(xml)
    except ET.ParseError:
        return ET.fromstring(xml.decode("latin-1").encode("utf-8"))


def _flat(el: ET.Element) -> dict:
    return {c.tag.lower(): (c.text or "").strip() for c in el if len(c) == 0}


def _fecha(s: str | None):
    return pd.to_datetime(s, dayfirst=True, errors="coerce") if s else pd.NaT


def senadores(xml: bytes) -> list[dict]:
    out = []
    for s in _root(xml).iter():
        if s.tag.lower() != "senador":
            continue
        f = _flat(s)
        nombre = " ".join(x for x in [f.get("parlnombre"), f.get("parlapellidopaterno"),
                                      f.get("parlapellidomaterno")] if x)
        out.append({
            "senador_id": int(f["parlid"]) if f.get("parlid", "").isdigit() else None,
            "nombre": nombre,
            "region": f.get("region"),
            "circunscripcion": int(f["circunscripcion"]) if f.get("circunscripcion", "").isdigit() else None,
            "partido": f.get("partido"),
            "clave": clave_nombre(nombre),
        })
    return out


def votaciones(xml: bytes, boletin: str) -> tuple[list[dict], list[dict]]:
    cab, votos = [], []
    for i, v in enumerate(e for e in _root(xml).iter() if e.tag.lower() == "votacion"):
        f = _flat(v)
        raw = f"{boletin}|{f.get('fecha')}|{f.get('tema')}|{f.get('etapa')}|{i}"
        vid = "S" + hashlib.md5(raw.encode()).hexdigest()[:10]
        cab.append({
            "sen_votacion_id": vid, "boletin": boletin, "fecha": _fecha(f.get("fecha")),
            "sesion": f.get("sesion"), "tema": f.get("tema"), "etapa": f.get("etapa"),
            "tipo": f.get("tipovotacion"), "quorum": f.get("quorum"),
            "total_si": pd.to_numeric(f.get("si"), errors="coerce"),
            "total_no": pd.to_numeric(f.get("no"), errors="coerce"),
            "total_abstencion": pd.to_numeric(f.get("abstencion"), errors="coerce"),
            "total_pareo": pd.to_numeric(f.get("pareo"), errors="coerce"),
        })
        for voto in (e for e in v.iter() if e.tag.lower() == "voto"):
            g = _flat(voto)
            sel = (g.get("seleccion") or "").strip().lower()
            opcion = {"si": "Si", "sí": "Si", "no": "No", "abstencion": "Abstencion",
                      "abstención": "Abstencion", "pareo": "Pareo"}.get(sel, sel.title() or None)
            votos.append({"sen_votacion_id": vid, "parlamentario": g.get("parlamentario"),
                          "clave": clave_nombre(g.get("parlamentario")), "opcion": opcion})
    return cab, votos


def tramitacion(xml: bytes, boletin: str) -> dict:
    root = _root(xml)
    d = next((e for e in root.iter() if e.tag.lower() == "descripcion"), None)
    f = _flat(d) if d is not None else {}
    return {
        "boletin": boletin,
        "titulo": f.get("titulo"),
        "fecha_ingreso_sen": _fecha(f.get("fecha_ingreso")),
        "iniciativa": f.get("iniciativa"),
        "camara_origen": f.get("camara_origen"),
        "urgencia_actual": f.get("urgencia_actual"),
        "etapa": f.get("etapa"),
        "subetapa": f.get("subetapa"),
        "ley": f.get("leynro"),
        "diario_oficial": _fecha(f.get("diariooficial")),
        "estado": f.get("estado"),
    }


class SenadoAPI:
    def __init__(self, camara_api):
        self.api = camara_api  # reutiliza la sesión HTTP con reintentos

    @staticmethod
    def numero(boletin: str) -> str:
        return boletin.split("-")[0].replace(".", "")

    def senadores(self) -> list[dict]:
        return senadores(self.api.get_url(f"{BASE}/senadores_vigentes.php"))

    def votaciones(self, boletin: str):
        return votaciones(self.api.get_url(f"{BASE}/votaciones.php", boletin=self.numero(boletin)), boletin)

    def tramitacion(self, boletin: str) -> dict:
        return tramitacion(self.api.get_url(f"{BASE}/tramitacion.php", boletin=self.numero(boletin)), boletin)
