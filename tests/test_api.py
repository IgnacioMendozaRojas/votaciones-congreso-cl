import requests

from congreso import api as A


class Resp:
    def __init__(self, code):
        self.status_code, self.content = code, b"ok"

    def raise_for_status(self):
        if self.status_code >= 400:
            e = requests.HTTPError(f"{self.status_code}")
            e.response = self
            raise e


def test_403_no_reintenta_y_corta_el_sitio(monkeypatch):
    llamadas = []
    c = A.CamaraAPI(pause=0)
    monkeypatch.setattr(c.s, "get", lambda url, params=None, timeout=None: llamadas.append(url) or Resp(403))
    monkeypatch.setattr(A.time, "sleep", lambda s: None)
    for _ in range(A.BLOQUEO_TRAS):
        try:
            c._get("https://www.camara.cl/x")
        except RuntimeError:
            pass
    assert len(llamadas) == A.BLOQUEO_TRAS  # un intento por solicitud, sin reintentos
    try:
        c._get("https://www.camara.cl/y")
        raise AssertionError("debió cortar")
    except A.SitioBloqueado:
        pass
    assert len(llamadas) == A.BLOQUEO_TRAS  # ya ni siquiera intenta


def test_error_de_red_si_reintenta(monkeypatch):
    n = []

    def get(url, params=None, timeout=None):
        n.append(1)
        if len(n) < 3:
            raise requests.ConnectionError("caída")
        return Resp(200)

    c = A.CamaraAPI(pause=0)
    monkeypatch.setattr(c.s, "get", get)
    monkeypatch.setattr(A.time, "sleep", lambda s: None)
    assert c._get("https://opendata.camara.cl/x") == b"ok" and len(n) == 3
