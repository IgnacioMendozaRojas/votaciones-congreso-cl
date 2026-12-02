from congreso import camara_web, senado

HTML = """<html><body><h1>Diputado José Ejemplo</h1>
<p>Comunas: Santiago, Ñuñoa Distrito: Nº 10 Región: Región Metropolitana de Santiago Período: 2026-2030</p>
<p>Partido: Partido Ejemplo Bancada: Comité Partido Ejemplo</p><p>Periodos parlamentarios 2026-2030</p>
<p>Reseña: El 16 de noviembre de 2025 resultó electo diputado por el distrito N° 10, en representación
del Partido Ejemplo y en el pacto Cambio por Chile.</p></body></html>"""

GASTOS = """<table><tr><th>Concepto</th><th>Monto</th></tr>
<tr><td>Traslación</td><td>$ 1.234.567</td></tr><tr><td>Difusión</td><td>$ 300.000</td></tr>
<tr><td>Total</td><td>$ 1.534.567</td></tr></table>"""

SEN = """<?xml version="1.0" encoding="ISO-8859-1"?><votaciones><votacion><SESION>45/374</SESION>
<FECHA>01/12/2026</FECHA><TEMA>Proyecto de ley ejemplo</TEMA><SI>30</SI><NO>10</NO><ABSTENCION>1</ABSTENCION>
<PAREO>0</PAREO><QUORUM>Qu&#243;rum Simple</QUORUM><TIPOVOTACION>En general</TIPOVOTACION><ETAPA>Primer tr&#225;mite</ETAPA>
<DETALLE_VOTACION><VOTO><PARLAMENTARIO>N&#250;&#241;ez Arancibia, Paulina</PARLAMENTARIO><SELECCION>Si</SELECCION></VOTO>
<VOTO><PARLAMENTARIO>Ejemplo Soto, Juan</PARLAMENTARIO><SELECCION>No</SELECCION></VOTO></DETALLE_VOTACION></votacion></votaciones>"""


def test_perfil():
    r = camara_web.parse_perfil(HTML, 1)
    assert r["distrito"] == 10 and r["region"] == "Metropolitana"
    assert r["bancada"].startswith("Comité") and r["pacto"] == "Cambio por Chile"


def test_gastos():
    g = camara_web.parse_gastos(GASTOS, 1, 2026, 9)
    assert [x["monto"] for x in g] == [1234567.0, 300000.0]


def test_senado():
    cab, votos = senado.votaciones(SEN.encode("latin-1"), "17000-05")
    assert cab[0]["total_si"] == 30 and cab[0]["fecha"].day == 1
    assert [v["opcion"] for v in votos] == ["Si", "No"]
    assert senado.clave_nombre("Núñez Arancibia, Paulina") == senado.clave_nombre("Paulina Núñez Arancibia")
