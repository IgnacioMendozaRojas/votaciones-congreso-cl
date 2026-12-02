"""Datos del sitio web de la Cámara que NO están en la API de datos abiertos.

1. Perfil de cada diputado (distrito, región, comunas, partido, bancada y pacto electoral)
   desde https://www.camara.cl/diputados/detalle/biografia.aspx?prmId=<id>
2. Gastos operacionales mensuales (EXPERIMENTAL)
   desde https://www.camara.cl/diputados/detalle/gastosoperacionales.aspx?prmId=<id>
   La Cámara publica cada mes con ~2 meses de desfase.

El HTML puede cambiar: los parsers buscan etiquetas de texto ("Distrito:", "Bancada:")
en vez de depender de la estructura exacta.
"""
from __future__ import annotations

import io
import logging
import re

import pandas as pd
from bs4 import BeautifulSoup

BASE = "https://www.camara.cl/diputados/detalle"
log = logging.getLogger(__name__)

_CAMPOS = {
    "comunas": r"Comunas:\s*(.+?)\s*(?=Distrito:|Regi[oó]n:|Per[ií]odo:|Partido:|$)",
    "distrito": r"Distrito:\s*N?[º°o]?\s*(\d+)",
    "region": r"Regi[oó]n:\s*(.+?)\s*(?=Per[ií]odo:|Partido:|Bancada:|Comunas:|$)",
    "partido_web": r"Partido:\s*(.+?)\s*(?=Bancada:|Per[ií]odo|Sitio web|$)",
    "bancada": r"Bancada:\s*(.+?)\s*(?=Sitio web|Per[ií]odos? parlamentarios|Partido:|$)",
}
_PACTO = re.compile(r"\ben el pacto\s+[«\"“]?([A-ZÁÉÍÓÚÑ][^.;\"”»(]+?)[»\"”]?\s*(?:[.;(]|,\s|$)")


def _texto(html: bytes | str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for s in soup(["script", "style"]):
        s.decompose()
    return re.sub(r"\s+", " ", soup.get_text(" ")).strip()


def parse_perfil(html: bytes | str, diputado_id: int) -> dict:
    txt = _texto(html)
    row = {"diputado_id": diputado_id}
    for k, pat in _CAMPOS.items():
        m = re.search(pat, txt)
        row[k] = m.group(1).strip() if m else None
    if row["distrito"]:
        row["distrito"] = int(row["distrito"])
    if row["region"]:
        row["region"] = re.sub(r"^Regi[oó]n (de la |de |del )?", "", row["region"]).replace(" de Santiago", "")
    # El pacto aparece en la reseña: "...en representación de X y en el pacto Cambio por Chile."
    pactos = _PACTO.findall(txt)
    row["pacto"] = pactos[-1].strip() if pactos else None  # el último = periodo más reciente
    return row


def perfil(api, diputado_id: int) -> dict:
    html = api.get_url(f"{BASE}/biografia.aspx", prmId=diputado_id)
    return parse_perfil(html, diputado_id)


# --------------------------------------------------------------------------- gastos
_MONTO = re.compile(r"^\$?\s*-?[\d\.]+(,\d+)?$")


def _a_numero(x) -> float | None:
    if pd.isna(x):
        return None
    s = str(x).replace("$", "").replace(".", "").replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def parse_gastos(html: bytes | str, diputado_id: int, anno: int, mes: int) -> list[dict]:
    """Busca la tabla de gastos (columna de texto + columna de montos)."""
    try:
        tablas = pd.read_html(io.StringIO(html.decode("utf-8", "ignore") if isinstance(html, bytes) else html),
                              decimal=",", thousands=".")
    except ValueError:
        return []
    out = []
    for t in tablas:
        if t.shape[1] < 2 or t.shape[0] < 2:
            continue
        num_cols = [c for c in t.columns if t[c].map(lambda v: _MONTO.match(str(v).strip()) is not None).mean() > 0.6]
        txt_cols = [c for c in t.columns if c not in num_cols]
        if not num_cols or not txt_cols:
            continue
        for _, r in t.iterrows():
            concepto = str(r[txt_cols[0]]).strip()
            monto = _a_numero(r[num_cols[-1]])
            if monto is None or concepto.lower().startswith("total"):
                continue
            out.append({"diputado_id": diputado_id, "anno": anno, "mes": mes,
                        "concepto": concepto, "monto": monto})
        if out:
            break
    return out


def gastos_mes(api, diputado_id: int, anno: int, mes: int) -> list[dict]:
    """EXPERIMENTAL. La página es ASP.NET: se intenta primero por parámetros de URL y,
    si no, simulando el formulario (postback) con los selectores de año y mes."""
    url = f"{BASE}/gastosoperacionales.aspx"
    html = api.get_url(url, prmId=diputado_id, prmAnno=anno, prmMes=mes)
    filas = parse_gastos(html, diputado_id, anno, mes)
    if filas:
        return filas
    soup = BeautifulSoup(html, "lxml")
    form = {i.get("name"): i.get("value", "") for i in soup.select("input[type=hidden]") if i.get("name")}
    sels = soup.select("select")
    sel_anno = next((s for s in sels if re.search(r"a(n|ñ)o", s.get("name", ""), re.I)), None)
    sel_mes = next((s for s in sels if re.search(r"mes", s.get("name", ""), re.I)), None)
    if not (sel_anno and sel_mes):
        log.warning("Gastos: no se encontraron selectores de año/mes para %s", diputado_id)
        return []
    form[sel_anno["name"]] = str(anno)
    form[sel_mes["name"]] = str(mes)
    form["__EVENTTARGET"] = sel_mes["name"]
    r = api.s.post(url, params={"prmId": diputado_id}, data=form, timeout=api.timeout)
    r.raise_for_status()
    return parse_gastos(r.content, diputado_id, anno, mes)
