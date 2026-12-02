import pandas as pd

from congreso import analysis as A
from congreso import hallazgos as H
from congreso import contenido, sitio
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
    assert A.clasificar_partido("Partido Republicano de Chile")[:2] == ("Republicano", "Cambio por Chile")
    assert A.clasificar_partido("Unión Demócrata Independiente")[:2] == ("UDI", "Chile Grande y Unido")
    assert A.clasificar_partido("Partido Comunista de Chile")[:2] == ("PC", "Unidad por Chile")
    assert A.clasificar_partido("Partido de la Gente")[1] == "Partido de la Gente"
    assert A.tema_de("18189-14") == "Vivienda" and A.tema_de("1-99").startswith("Otro")
    assert A.normalizar_pacto("Cambio Por Chile") == "Cambio por Chile"


def test_hallazgos(tmp_path):
    generar(tmp_path, n_vot=200)
    df = A.cargar(tmp_path)
    f = A.ultimo_dia_con_votaciones(df)
    hs = H.detectar(H.contexto(tmp_path, df, f - pd.Timedelta(days=29), f, "mes"))
    assert 1 <= len(hs) <= 5 and all(h.titulo for h in hs)
    assert hs == sorted(hs, key=lambda h: h.puntaje, reverse=True)
    H.guardar(hs, tmp_path)
    assert len(H.historial(tmp_path)) == len(hs)


def test_sitio(tmp_path):
    generar(tmp_path / "d", n_vot=150)
    sitio.Sitio(tmp_path / "d", tmp_path / "site", marca="PRUEBA").generar()
    s = tmp_path / "site"
    idx = (s / "index.html").read_text(encoding="utf-8")
    assert "Claves del día" in idx and "Lo destacado de la semana" in idx
    assert len(list((s / "diputado").glob("*.html"))) == 155
    assert list((s / "proyecto").glob("*.html")) and list((s / "partido").glob("*.html"))
    dia = next((s / "dia").glob("*.html")).read_text(encoding="utf-8")
    assert "Trabajo y costo" in dia and "Votaciones en Sala" in dia


def test_paquete_contenido(tmp_path):
    generar(tmp_path / "d", n_vot=200)
    st = sitio.Sitio(tmp_path / "d", tmp_path / "site", marca="PRUEBA")
    st.generar(semanal=True)
    d = next((tmp_path / "site" / "contenido").iterdir())
    import json
    paq = json.loads((d / "paquete.json").read_text(encoding="utf-8"))
    pilares = {p["pilar"] for p in paq["piezas"]}
    assert {"La votación de la semana", "Ojo al dato"} <= pilares
    p1 = next(p for p in paq["piezas"] if p["id"] == "P1")
    assert {"a_favor", "en_contra", "abstencion", "ausente_o_no_voto"} <= set(p1["cifras"])
    assert (d / "P1_votacion_por_partido.csv").exists() and (d / "paquete.md").exists()
    assert all(p.get("advertencias") for p in paq["piezas"])
