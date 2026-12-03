"""Cliente HTTP para los servicios de Datos Abiertos de la Cámara de Diputadas y Diputados.

Documentación oficial: https://www.camara.cl/transparencia/datosAbiertos.aspx
Todos los métodos devuelven XML (namespace http://opendata.camara.cl/camaradiputados/v1).
"""
from __future__ import annotations

import logging
import time
from urllib.parse import urlparse

import requests

BASE = "https://opendata.camara.cl/camaradiputados/WServices"
LEGISLATIVO = f"{BASE}/WSLegislativo.asmx"
DIPUTADO = f"{BASE}/WSDiputado.asmx"
SALA = f"{BASE}/WSSala.asmx"

log = logging.getLogger(__name__)

# Cabeceras estándar de navegador (algunos sitios rechazan clientes sin Accept/Accept-Language).
# El User-Agent se identifica con el proyecto y su repositorio público.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; civico-datos/1.0; +https://github.com/IgnacioMendozaRojas/votaciones-congreso-cl)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-CL,es;q=0.9",
}
BLOQUEO_TRAS = 5  # rechazos 401/403 seguidos de un mismo sitio antes de dejar de intentarlo en esta corrida


class SitioBloqueado(RuntimeError):
    """El sitio rechazó varias solicitudes seguidas: no tiene sentido seguir intentando hoy."""


class CamaraAPI:
    def __init__(self, pause: float = 0.4, retries: int = 4, timeout: int = 60):
        self.s = requests.Session()
        self.s.headers.update(HEADERS)
        self.pause = pause
        self.retries = retries
        self.timeout = timeout
        self.rechazos: dict[str, int] = {}

    def _get(self, url: str, **params) -> bytes:
        host = urlparse(url).netloc
        if self.rechazos.get(host, 0) >= BLOQUEO_TRAS:
            raise SitioBloqueado(f"{host} rechazó {BLOQUEO_TRAS} solicitudes seguidas; se omite en esta corrida")
        last = None
        for i in range(self.retries):
            try:
                r = self.s.get(url, params=params, timeout=self.timeout)
                if r.status_code in (401, 403, 404, 410):
                    # Error definitivo: reintentar no sirve (antes esto costaba horas de espera)
                    self.rechazos[host] = self.rechazos.get(host, 0) + (r.status_code in (401, 403))
                    r.raise_for_status()
                r.raise_for_status()
                self.rechazos[host] = 0
                time.sleep(self.pause)  # ser amables con el servidor
                return r.content
            except requests.HTTPError as e:
                last = e
                if e.response is not None and e.response.status_code in (401, 403, 404, 410):
                    break
                wait = 2 ** i
                log.warning("Fallo %s (%s). Reintento en %ss", url, e, wait)
                time.sleep(wait)
            except requests.RequestException as e:  # red, timeout: sí vale reintentar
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
