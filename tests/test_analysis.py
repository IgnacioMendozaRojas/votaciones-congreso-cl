import pandas as pd

from congreso import analysis as A
from congreso import boletin, stories
from tests.demo_data import generar


def test_pipeline_demo(tmp_path):
    generar(tmp_path, n_vot=150)
    df = A.cargar(tmp_path)
    assert {"partido", "bloque", "rango_edad", "zona", "tema", "opcion"} <= set(df.columns)
    assert df["zona"].notna().mean() > 0.95
    assert A.cohesion(df)["cohesion"].between(0, 1).all()
    assert (A.acuerdo(df, "bloque").values.diagonal() == 1).all()
    pos = A.mapa_ideologico(df, min_votos=10)
    med = pos.groupby("partido")["eje1"].mean()
    assert med["PAZU"] * med["PGRA"] < 0  # extremos sintéticos en lados opuestos
    pv = A.perfil_voto(df, "parlamentario")
    assert pv[["pct_si", "pct_no", "pct_abstencion"]].sum(axis=1).round(6).eq(1).all()
    assert not A.tema_por_grupo(df, "bloque", min_votaciones=3).empty
    assert A.asistencia(tmp_path)["asistencia"].between(0, 1).all()
    p = A.relevancia(A.proyectos_enriquecidos(tmp_path))
    assert p["relevancia"].is_monotonic_decreasing
    prod = A.productividad(tmp_path, df)
    assert {"mociones", "gasto_mensual_prom", "asistencia"} <= set(prod.columns)


def test_clasificacion_real():
    assert A.clasificar_partido("Partido Republicano de Chile")[:2] == ("Republicanos", "Cambio por Chile")
    assert A.clasificar_partido("Unión Demócrata Independiente")[:2] == ("UDI", "Chile Grande y Unido")
    assert A.clasificar_partido("Partido Comunista de Chile")[:2] == ("PC", "Unidad por Chile")
    assert A.clasificar_partido("Partido de la Gente")[1] == "Partido de la Gente"
    assert A.tema_de("18189-14") == "Vivienda" and A.tema_de("1-99").startswith("Otro")
    assert A.normalizar_pacto("Cambio Por Chile") == "Cambio por Chile"


def test_historias_y_boletin(tmp_path):
    generar(tmp_path / "d", n_vot=150)
    imgs = stories.generar(tmp_path / "d", tmp_path / "s", marca="PRUEBA")
    assert len(imgs) >= 10
    pag = boletin.generar(tmp_path / "d", tmp_path / "site", marca="PRUEBA")
    html = pag.read_text(encoding="utf-8")
    assert "El día en la Sala" in html and "Trabajo y costo" in html
    assert (tmp_path / "site" / "index.html").exists()
