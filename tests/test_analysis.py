from congreso import analysis as A
from tests.demo_data import generar


def test_pipeline_demo(tmp_path):
    generar(tmp_path, n_vot=120)
    df = A.cargar(tmp_path)
    assert {"partido", "opcion", "fecha"} <= set(df.columns)
    c = A.cohesion(df)
    assert c["cohesion"].between(0, 1).all()
    m = A.acuerdo_partidos(df)
    assert (m.values.diagonal() == 1).all()
    pos = A.mapa_ideologico(df, min_votos=10)
    med = pos.groupby("partido")["eje1"].mean()
    # los extremos sintéticos PA y PI quedan en lados opuestos
    assert med["PA"] * med["PI"] < 0
