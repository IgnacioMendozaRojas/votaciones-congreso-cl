from pathlib import Path

from congreso import store, update

FX = Path(__file__).parent / "fixtures"
LISTA = b"""<?xml version="1.0"?><VotacionesColeccion xmlns="http://opendata.camara.cl/camaradiputados/v1">
<Votacion><Id>91794</Id><Descripcion>Bolet\xc3\xadn N\xc2\xb0 18189-14</Descripcion><Fecha>2026-12-01T13:12:21</Fecha>
<TotalSi>2</TotalSi><TotalNo>1</TotalNo><TotalAbstencion>0</TotalAbstencion><TotalDispensado>0</TotalDispensado>
<Quorum Valor="1">Qu\xc3\xb3rum Simple</Quorum><Resultado Valor="1">Aprobado</Resultado><Tipo Valor="1">Proyecto de Ley</Tipo></Votacion>
</VotacionesColeccion>"""
PROY = b"""<ProyectoLey xmlns="http://opendata.camara.cl/camaradiputados/v1"><Id>18859</Id><NumeroBoletin>18189-14</NumeroBoletin>
<Nombre>Modifica la ley 20.898</Nombre><FechaIngreso>2026-04-15T00:00:00</FechaIngreso><TipoIniciativa Valor="2">Moci\xc3\xb3n</TipoIniciativa></ProyectoLey>"""


class FakeAPI:
    calls = 0
    def diputados_periodo_actual(self): return (FX / "diputados.xml").read_bytes()
    def votaciones_anno(self, a): return LISTA
    def votacion_detalle(self, i):
        FakeAPI.calls += 1
        return (FX / "votacion_detalle.xml").read_bytes()
    def proyecto(self, b): return PROY
    def votaciones_proyecto(self, b): return b"<VotacionesProyectoLeyCollecion/>"


def test_update_incremental(tmp_path):
    r = update.run([2026], data=tmp_path, api=FakeAPI())
    assert r["detalles"] == 1 and r["proyectos"] == 1
    assert len(store.read_votos(tmp_path)) == 3
    update.run([2026], data=tmp_path, api=FakeAPI())  # segunda corrida: nada nuevo que bajar
    assert FakeAPI.calls == 1
    assert store.read("proyectos", tmp_path)["nombre"].iloc[0].startswith("Modifica")
