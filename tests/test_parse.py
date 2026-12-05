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


def test_quorum_comision_investigadora():
    from congreso.parse import quorum_corregido, QUORUM_INVESTIGADORA
    assert quorum_corregido("3-Creacion Comision Investigadora", "Quórum Simple") == QUORUM_INVESTIGADORA
    assert quorum_corregido("4-Informe Comisión Investigadora", "Quórum Simple") == QUORUM_INVESTIGADORA
    assert quorum_corregido("3-Creacion Comision Investigadora", "2/5") == "2/5"
    assert quorum_corregido("Boletín N° 1-07", "Quórum Simple") == "Quórum Simple"
