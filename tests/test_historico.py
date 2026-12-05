import pandas as pd

from congreso import historico as h


def _v(**kw):
    base = dict(votacion_id=1, fecha="2003-05-10T12:00:00", descripcion="Boletín N° 1-05", boletin="1-05",
                total_si=60, total_no=50, total_abstencion=0, total_dispensado=0,
                quorum="Quórum Simple", resultado="Aprobado", tipo="Proyecto de Ley")
    base.update(kw)
    return base


def test_periodos_y_ventanas():
    f = pd.Series(pd.to_datetime(["2002-03-10 00:00:00", "2002-03-11 00:00:00", "2002-12-02 18:00:00", "2002-12-03 00:00:00",
                                  "2006-03-10 00:00:00", "2018-04-01 00:00:00", "2026-03-11 00:00:00"]))
    p = h.asignar_periodo(f)
    assert p["periodo_legislativo"].tolist() == [None, "2002–2006", "2002–2006", "2002–2006",
                                                 "2002–2006", "2018–2022", "2026–2030"]
    assert p["ventana_primer_anno"].tolist() == [False, True, True, False, False, True, True]
    assert p.loc[4, "anno_legislativo"] == 4
    assert p.loc[5, "diputados_en_ejercicio"] == 155 and p.loc[1, "diputados_en_ejercicio"] == 120


def test_resultado_recalculado_y_causas():
    v = pd.DataFrame([
        _v(votacion_id=1, resultado="Unánime", total_si=53, total_no=44, total_abstencion=3),   # 2003: API mala
        _v(votacion_id=2, resultado="Sin Resultado", total_si=40, total_no=38, total_abstencion=5),
        _v(votacion_id=3, fecha="2019-05-01T03:00:00", total_si=70, total_no=60, total_abstencion=15, resultado="Rechazado"),
        _v(votacion_id=4, fecha="2019-05-01T12:00:00", total_si=70, total_no=10, quorum="Quórum Calificado",
           resultado="Rechazado"),
        _v(votacion_id=5, fecha="2019-05-02T12:00:00", tipo="Proyecto de Acuerdo", total_si=50, total_no=50),
    ])
    t = h.tratar(v).set_index("votacion_id")
    assert t.loc[1, "resultado"] == "Aprobado" and t.loc[1, "resultado_fuente"] == "recalculado"
    assert t.loc[2, "resultado"] == "Rechazado"
    assert t.loc[3, "causa_rechazo_mas_si"] == "Abstención" and bool(t.loc[3, "madrugada"])
    assert t.loc[4, "causa_rechazo_mas_si"] == "Quórum especial"
    assert t.loc[5, "tipo_norm"] == "Resolución o acuerdo" and bool(t.loc[5, "empate"])
    m = h.metricas_ventana(t.reset_index().assign(fecha=pd.to_datetime(t["fecha"].values)), set())
    assert m["votaciones"] == 5 and m["empates"] == 1 and m["votaciones_madrugada"] == 1


def test_sin_quorum_reetiquetado():
    v = pd.DataFrame([_v(votacion_id=9, fecha="2008-05-01T12:00:00", total_si=31, total_no=0, resultado="Rechazado")])
    t = h.tratar(v).iloc[0]
    assert t["resultado"] == "Sin Quórum" and t["causa_rechazo_mas_si"] is None


def test_calcular_proyectos(tmp_path):
    v = pd.DataFrame([_v(votacion_id=1, fecha="2018-04-02T12:00:00", boletin="10-07"),
                      _v(votacion_id=2, fecha="2018-05-02T12:00:00", boletin="11-05"),
                      _v(votacion_id=3, fecha="2018-06-02T12:00:00", boletin=None, descripcion="1-Otros")])
    h.tratar(v).to_csv(tmp_path / "votaciones_tratadas.csv", index=False)
    pd.DataFrame([{"boletin": "10-07", "nombre": "a", "fecha_ingreso": "2018-01-01", "tipo_iniciativa": "Moción", "camara_origen": "C"},
                  {"boletin": "11-05", "nombre": "b", "fecha_ingreso": "2018-03-01", "tipo_iniciativa": "Mensaje", "camara_origen": "C"}]
                 ).to_csv(tmp_path / "proyectos.csv", index=False)
    pd.DataFrame([{"boletin": "11-05", "numero_ley": 21000, "tipo_norma": "Ley", "fecha_publicacion": "2018-06-01"}]).to_csv(tmp_path / "leyes.csv", index=False)
    m = h.calcular_proyectos(tmp_path)
    x = m[(m.ventana == "primer_anno")].set_index("metrica")["valor"]
    assert x["proyectos_votados"] == 2 and x["pct_proyectos_mensaje"] == 50.0
    assert x["leyes_publicadas"] == 1 and x["dias_ingreso_a_ley_mediana"] == 92
    assert x["dias_ingreso_1a_votacion_mediana"] == 76.5


def test_descargar_votos_y_diputados(tmp_path):
    xml_det = b'''<?xml version="1.0"?><Votacion xmlns="http://opendata.camara.cl/camaradiputados/v1"><Id>5</Id>
<Descripcion>x</Descripcion><Fecha>2003-05-01T12:00:00</Fecha><TotalSi>1</TotalSi><TotalNo>1</TotalNo>
<Votos><Voto><Diputado><Id>10</Id></Diputado><OpcionVoto Valor="1">Afirmativo</OpcionVoto></Voto>
<Voto><Diputado><Id>11</Id></Diputado><OpcionVoto Valor="0">En Contra</OpcionVoto></Voto></Votos></Votacion>'''
    xml_dip = b'''<?xml version="1.0"?><DiputadosColeccion xmlns="http://opendata.camara.cl/camaradiputados/v1">
<Diputado><Id>10</Id><Nombre>ANA</Nombre><ApellidoPaterno>PEREZ</ApellidoPaterno><FechaNacimiento>1970-01-01T00:00:00</FechaNacimiento>
<Sexo Valor="0">Femenino</Sexo><Militancias><Militancia><FechaInicio>2002-03-11T00:00:00</FechaInicio>
<FechaTermino>2006-03-10T00:00:00</FechaTermino><Partido><Id>X</Id><Nombre>Partido X</Nombre><Alias>PX</Alias></Partido>
</Militancia></Militancias></Diputado></DiputadosColeccion>'''

    class Fake:
        def votacion_detalle(self, vid): return xml_det
        def get_url(self, url, **kw): return xml_dip

    pd.DataFrame([{"votacion_id": 5, "fecha": "2003-05-01T12:00:00"}]).to_csv(tmp_path / "votaciones.csv", index=False)
    out = h.descargar_votos(2003, api=Fake(), dest=tmp_path)
    assert len(out) == 2 and set(out["opcion_valor"]) == {0, 1}
    assert len(h.descargar_votos(2003, api=Fake(), dest=tmp_path)) == 2  # reanudable, sin duplicar
    D, M = h.descargar_diputados(api=Fake(), dest=tmp_path)
    assert D.loc[0, "sexo"] == "Femenino" and M.loc[0, "partido_alias"] == "PX"
