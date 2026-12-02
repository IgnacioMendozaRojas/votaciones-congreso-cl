from pathlib import Path

from congreso import parse

FX = Path(__file__).parent / "fixtures"


def test_votacion_detalle():
    head, votos = parse.votacion_detalle((FX / "votacion_detalle.xml").read_bytes())
    assert head["votacion_id"] == 91794
    assert head["boletin"] == "18189-14"
    assert head["resultado"] == "Aprobado"
    assert [v["opcion"] for v in votos] == ["Si", "No vota", "No"]
    assert votos[0]["diputado_id"] == 803


def test_diputados_y_militancias():
    dips, mils = parse.diputados((FX / "diputados.xml").read_bytes())
    assert dips[0]["nombre"] == "Germán Verdugo Soto"
    assert {m["partido_alias"] for m in mils} == {"RN", "PNL"}


def test_boletin():
    assert parse.boletin_de("Boletín N° 18.189-14") == "18189-14"
    assert parse.boletin_de("P. Resolución N° 30") is None
