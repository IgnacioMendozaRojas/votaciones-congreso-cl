"""Cliente HTTP para los servicios de Datos Abiertos de la Cámara de Diputadas y Diputados.

Documentación oficial: https://www.camara.cl/transparencia/datosAbiertos.aspx
Todos los métodos devuelven XML (namespace http://opendata.camara.cl/camaradiputados/v1).
"""
from __future__ import annotations

import time
import logging

import requests

BASE = "https://opendata.camara.cl/camaradiputados/WServices"
LEGISLATIVO = f"{BASE}/WSLegislativo.asmx"
DIPUTADO = f"{BASE}/WSDiputado.asmx"
SALA = f"{BASE}/WSSala.asmx"

log = logging.getLogger(__name__)


class CamaraAPI:
    def __init__(self, pause: float = 0.4, retries: int = 4, timeout: int = 60):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = "votaciones-congreso-cl (proyecto de análisis ciudadano)"
        self.pause = pause
        self.retries = retries
        self.timeout = timeout

    def _get(self, url: str, **params) -> bytes:
        last = None
        for i in range(self.retries):
            try:
                r = self.s.get(url, params=params, timeout=self.timeout)
                r.raise_for_status()
                time.sleep(self.pause)  # ser amables con el servidor
                return r.content
            except requests.RequestException as e:  # noqa: PERF203
                last = e
                wait = 2 ** i
                log.warning("Fallo %s (%s). Reintento en %ss", url, e, wait)
                time.sleep(wait)
        raise RuntimeError(f"No se pudo obtener {url} {params}: {last}")

    # --- Votaciones ---------------------------------------------------------
    def votaciones_anno(self, anno: int) -> bytes:
        """Todas las votaciones de Sala de un año (sin el detalle de cada voto)."""
        return self._get(f"{LEGISLATIVO}/retornarVotacionesXAnno", prmAnno=anno)

    def votacion_detalle(self, votacion_id: int) -> bytes:
        """Detalle de una votación: cómo votó cada diputado."""
        return self._get(f"{LEGISLATIVO}/retornarVotacionDetalle", prmVotacionId=votacion_id)

    def votaciones_proyecto(self, boletin: str) -> bytes:
        """Votaciones de un proyecto, con artículo y trámite constitucional."""
        return self._get(f"{LEGISLATIVO}/retornarVotacionesXProyectoLey", prmNumeroBoletin=boletin)

    # --- Proyectos ----------------------------------------------------------
    def proyecto(self, boletin: str) -> bytes:
        return self._get(f"{LEGISLATIVO}/retornarProyectoLey", prmNumeroBoletin=boletin)

    # --- Diputados ----------------------------------------------------------
    def diputados_periodo_actual(self) -> bytes:
        return self._get(f"{DIPUTADO}/retornarDiputadosPeriodoActual")

    def diputados_periodo(self, periodo_id: int) -> bytes:
        return self._get(f"{DIPUTADO}/retornarDiputadosXPeriodo", prmPeriodoId=periodo_id)

    # --- Sala: sesiones y asistencia ------------------------------------------
    def sesiones_anno(self, anno: int) -> bytes:
        return self._get(f"{SALA}/retornarSesionesXAnno", prmAnno=anno)

    def sesion_asistencia(self, sesion_id: int) -> bytes:
        return self._get(f"{SALA}/retornarSesionAsistencia", prmSesionId=sesion_id)

    # --- genérico (para scrapers HTML) ----------------------------------------
    def get_url(self, url: str, **params) -> bytes:
        return self._get(url, **params)
