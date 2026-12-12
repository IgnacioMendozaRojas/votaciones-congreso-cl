"""Paquetes especiales F (promesas en el Congreso), G (tu bolsillo 2026) y H (casa propia, 18643-05).

Las votaciones salen del repo (data/votaciones.csv, data/votaciones_proyecto.csv, votos).
Los textos de leyes, fichas del Senado y citas del programa se curaron a mano desde fuentes
oficiales (columna `fuente` en cada fila). Ejecutar: PYTHONPATH=src python -m congreso.especiales_fgh
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from congreso import analysis as A
from congreso.especiales import P1_COLS, conteo

RAIZ = Path(__file__).resolve().parents[2]
OUT = RAIZ / "archivo" / "contenido" / "2026-12-especiales"
CORTE = pd.Timestamp("2026-12-12")
SEN = "https://tramitacion.senado.cl/wspublico/tramitacion.php?boletin="
BCN = "https://www.bcn.cl/leychile/navegar?idLey="
PROG = "Programa J. A. Kast inscrito en Servel: https://www.servel.cl/wp-content/uploads/2025/09/JOSE-ANTONIO-KAST-RIST.pdf"


def _votaciones() -> pd.DataFrame:
    v = pd.read_csv(RAIZ / "data" / "votaciones.csv", dtype=str)
    vp = pd.read_csv(RAIZ / "data" / "votaciones_proyecto.csv", dtype=str)
    v = v.merge(vp[["votacion_id", "articulo", "tipo_votacion_proyecto", "tramite_constitucional"]], on="votacion_id", how="left")
    for c in ["total_si", "total_no", "total_abstencion"]:
        v[c] = v[c].astype(int)
    return v


def votacion_principal(v: pd.DataFrame, boletin: str) -> pd.Series | None:
    """Primera votación 'General' (sin artículo) en la Sala; si no hay, la primera General; si no, la primera."""
    s = v[v["boletin"] == boletin].sort_values("fecha")
    if s.empty:
        return None
    g = s[(s["tipo_votacion_proyecto"] == "General") & s["articulo"].isna()]
    g = g if len(g) else s[s["tipo_votacion_proyecto"] == "General"]
    return (g if len(g) else s).iloc[0]


def por_bloque(df: pd.DataFrame, vid) -> pd.DataFrame:
    t = conteo(df, int(vid), "bloque").reset_index()
    orden = {b: i for i, b in enumerate(A.bloques_orden())}
    t["_o"] = t["bloque"].map(orden).fillna(99)
    return t.sort_values("_o")[["bloque"] + P1_COLS]


def fila_bloques(df, vid) -> str:
    t = por_bloque(df, vid)
    return " · ".join(f"{A.bloque_corto(r.bloque)} {r.a_favor}-{r.en_contra}-{r.abstencion} ({r.posicion})" for r in t.itertuples())


def _bloques_largo(df, v, items: list[tuple[str, str]]) -> pd.DataFrame:
    filas = []
    for clave, b in items:
        vp = votacion_principal(v, b)
        if vp is None:
            continue
        t = por_bloque(df, vp["votacion_id"]).drop(columns=["votacion_id"], errors="ignore")
        t.insert(0, "votacion_id", vp["votacion_id"])
        t.insert(0, "boletin", b)
        t.insert(0, "clave", clave)
        filas.append(t[["clave", "boletin", "votacion_id", "bloque"] + P1_COLS])
    return pd.concat(filas, ignore_index=True) if filas else pd.DataFrame()


def _resumen_voto(v, b):
    vp = votacion_principal(v, b)
    if vp is None:
        return pd.Series({"votacion_principal": "", "fecha_votacion": "", "si_no_abst": "", "resultado": ""})
    tipo = f"{vp['tramite_constitucional'] or ''} · {vp['tipo_votacion_proyecto'] or ''}".strip(" ·")
    return pd.Series({"votacion_principal": f"{vp['votacion_id']} ({tipo})", "fecha_votacion": vp["fecha"][:10],
                      "si_no_abst": f"{vp['total_si']}-{vp['total_no']}-{vp['total_abstencion']}", "resultado": vp["resultado"]})


# ----------------------------------------------------------------------------- F
# (id, eje, cita textual breve (OCR del PDF), página del PDF, boletín(es), correspondencia, estado, dónde,
#  fecha ingreso, fecha ley/corte, urgencias (total), nota)
F_ITEMS = [
    ("F01", "Seguridad", "impulsaremos la tipificación del delito de migración irregular", 21, "15855-25; 15832-25", "probable",
     "En trámite (1.er trámite), sin urgencia", "Senado · Com. Seguridad Pública / Cámara · Com. Seguridad Ciudadana", "2023-04-12", None, 0,
     "Mociones de 2023 sobre ingreso clandestino. La ACOT incluye «Tipifica el delito de ingreso clandestino» sin boletín confirmado."),
    ("F02", "Seguridad", "limitaremos el envío de remesas de dinero al exterior", 21, "", "sin proyecto identificado",
     "Sin proyecto identificado", "—", None, None, None, "No aparece en mensajes 2026 de la API de la Cámara."),
    ("F03", "Seguridad", "todo el respaldo político y jurídico del Gobierno de Chile para el uso legítimo de la fuerza del Estado", 21,
     "15805-07", "probable", "Ley N° 21.849 (D.O. 16-oct-2026)", "Publicada", "2023-04-10", "2026-10-16", 56,
     "Proyecto ingresado por el gobierno anterior (2023). TC declaró inadmisible requerimiento (22-oct)."),
    ("F04", "Seguridad", "respaldo jurídico y político para las fuerzas [...] durante estados de excepción constitucional", 21,
     "18258-07", "probable", "En trámite (2.º trámite)", "Senado · Com. Constitución", "2026-05-18", None, 16, "Ley orgánica constitucional."),
    ("F05", "Seguridad", "protección de infraestructura crítica", 21, "16143-02", "probable",
     "En trámite (1.er trámite)", "Senado · Com. Defensa (2.º informe)", "2023-08-02", None, 83, "Mensaje de 2023; 54 urgencias renovadas."),
    ("F06", "Seguridad", "Reforzaremos la tipificación y los alcances del delito de pertenencia a una organización criminal", 22,
     "18488-07", "probable", "En trámite (1.er trámite), sin urgencia", "Senado · Com. Constitución", "2026-07-21", None, 0,
     "Moción de senadores (persecución penal y patrimonial; tipifica nuevos delitos)."),
    ("F07", "Seguridad", "congelaremos sus recursos, decomisaremos sus bienes", 22, "18488-07", "probable",
     "En trámite (1.er trámite), sin urgencia", "Senado · Com. Constitución", "2026-07-21", None, 0,
     "La ACOT anuncia una agencia de decomiso sin boletín confirmado."),
    ("F08", "Seguridad", "un marco legal que garantice el control y la regulación de la actividad de inteligencia", 22, "",
     "sin proyecto identificado", "Sin proyecto identificado", "—", None, None, None, ""),
    ("F09", "Seguridad", "régimen especial de aislamiento y control para líderes criminales", 22, "18732-07 (18597-07 retirado)",
     "probable", "En trámite (1.er trámite), sin urgencia", "Senado · Com. Constitución", "2026-10-07", None, 0,
     "Reforma constitucional del Gobierno (18597-07) retirada el 20-oct; la reemplazó una moción de senadores."),
    ("F10", "Seguridad", "haciendo las reformas necesarias para proteger a la comunidad escolar", 22, "18156-04", "exacta",
     "Ley N° 21.827 (D.O. 12-ago-2026)", "Publicada", "2026-04-07", "2026-08-12", 8, ""),
    ("F11", "Seguridad", "fortaleceremos la persecución penal de quienes involucran a niños en delitos", 22, "17637-07", "probable",
     "En trámite (2.º trámite)", "Senado · Com. Constitución", "2025-06-17", None, 26, "Moción (2025). Hay otras mociones similares sin urgencia."),
    ("F12", "Seguridad", "un “Estatuto de víctimas”", 23, "18709-07", "probable", "Ley N° 21.854 (D.O. 13-nov-2026)", "Publicada",
     "2026-10-05", "2026-11-13", 5, "Modifica la ley de la Defensoría de Víctimas (Ley 21.780); no se titula «estatuto»."),
    ("F13", "Economía", "rebaja de la tasa de impuesto corporativo efectiva del actual 27% al 23%", 27, "18216-05", "exacta",
     "Ley N° 21.850 (D.O. 17-oct-2026)", "Publicada", "2026-04-22", "2026-10-17", 10, "Art. 6° transitorio: 27 % (2026) → 23 % (2029)."),
    ("F14", "Economía", "Eliminaremos el impuesto a las ganancias de capital en la venta de acciones de baja presencia bursátil", 27,
     "18216-05", "probable", "Ley N° 21.850 (D.O. 17-oct-2026)", "Publicada", "2026-04-22", "2026-10-17", 10,
     "La ley modifica el art. 107 de la LIR (materia BCN: impuesto único a ganancias de capital). Alcance exacto no verificado."),
    ("F15", "Economía", "un nuevo estatuto de inversión", 27, "18216-05", "probable", "Ley N° 21.850 (D.O. 17-oct-2026)", "Publicada",
     "2026-04-22", "2026-10-17", 10, "Materia BCN: «Estatuto de Invariabilidad Tributaria para Inversionistas». Artículo no verificado."),
    ("F16", "Economía", "Disminuiremos, asimismo, esa tasa de 23% hasta 20% en promedio, para las empresas que contraten trabajadores", 27,
     "", "sin proyecto identificado", "Sin proyecto identificado", "—", None, None, None,
     "La Ley 21.850 crea un crédito de 15 % por remuneraciones en servicios de la economía del conocimiento (medida distinta)."),
    ("F17", "Economía", "impuesto negativo al ingreso", 28, "", "sin proyecto identificado", "Sin proyecto identificado", "—", None, None, None, ""),
    ("F18", "Economía", "Impulsaremos la mantención del impuesto de 12,5%", 28, "", "sin proyecto identificado",
     "Sin proyecto identificado", "—", None, None, None, "[FALTA DATO]: no se verificó si la Ley 21.850 toca la tasa Pro Pyme transitoria."),
    ("F19", "Economía", "Impulsaremos una legislación laboral moderna, promoviendo la adaptabilidad laboral", 28, "18478-13", "exacta",
     "En trámite (1.er trámite)", "Cámara · Com. Trabajo", "2026-07-21", None, 11, ""),
    ("F20", "Economía", "Terminaremos con el préstamo de las personas al Estado contenido en la reforma previsional", 29, "",
     "sin proyecto identificado", "Sin proyecto identificado", "—", None, None, None,
     "Contexto atribuido: la subsecretaria de Previsión Social dijo que «no es prioridad en este momento» (Emol, 5-jul-2026)."),
    ("F21", "Social", "No más tómbola", 35, "18389-04", "probable", "En trámite (2.º trámite), sin urgencia desde el 2-dic",
     "Senado · Com. Educación (discusión general)", "2026-06-23", None, 14, "Elección mutua en la admisión escolar."),
    ("F22", "Social", "Implementaremos una política de Sala Cuna Universal con cargo al Estado", 36, "14782-13", "probable",
     "Despachado por el Congreso (30-nov); trámite de aprobación presidencial", "Ejecutivo", "2022-01-04", None, 39,
     "Mensaje del gobierno anterior (2022)."),
    ("F23", "Social", "Crearemos una subvención escolar para jardines infantiles", 36, "", "sin proyecto identificado",
     "Sin proyecto identificado", "—", None, None, None, ""),
    ("F24", "Social", "Eliminaremos progresivamente las contribuciones a la primera vivienda", 37, "18216-05", "probable (parcial)",
     "Ley N° 21.850 (D.O. 17-oct-2026)", "Publicada", "2026-04-22", "2026-10-17", 10,
     "Materia BCN: «Impuesto Territorial para Adultos Mayores». Alcance (primera vivienda, mayores de 65) no verificado en el artículo."),
    ("F25", "Social", "cambios normativos para habilitar viviendas de clase media en zonas cercanas a corredores de Metro", 37, "",
     "sin proyecto identificado", "Sin proyecto identificado", "—", None, None, None, ""),
]


def paquete_f(df, v):
    cols = ["id", "eje", "cita_textual", "pagina_pdf", "boletines", "correspondencia", "estado", "donde", "ingreso", "ley_o_corte",
            "urgencias", "nota"]
    f = pd.DataFrame(F_ITEMS, columns=cols)
    fin = pd.to_datetime(f["ley_o_corte"]).fillna(CORTE)
    f["dias_en_tramite"] = (fin - pd.to_datetime(f["ingreso"])).dt.days.astype("Int64")
    principal = f["boletines"].str.split(";").str[0].str.strip().str.split(" ").str[0]
    f = pd.concat([f, principal.apply(lambda b: _resumen_voto(v, b) if b else _resumen_voto(v, "-"))], axis=1)
    f["fuente_cita"] = PROG + " (p. del PDF; texto por OCR)"
    f["fuente_estado"] = principal.map(lambda b: SEN + b.split("-")[0] if b else "")
    d = OUT / "F_promesas"
    d.mkdir(parents=True, exist_ok=True)
    f.to_csv(d / "F1_promesas_legislativas.csv", index=False)
    items = [(r.id, b) for r, b in zip(f.itertuples(), principal) if b]
    _bloques_largo(df, v, items).to_csv(d / "F2_votacion_principal_por_bloque.csv", index=False)
    return f


# ----------------------------------------------------------------------------- G
G_ITEMS = [
    ("G1", 21811, "18137-05", "Kerosene y bono taxis",
     "Suspende el art. 6 de la Ley 19.030 (fondo de precios del petróleo) y fija un mecanismo de impuesto o crédito por m³ "
     "con precio de referencia de US$924,36/m³; faculta aportar hasta US$60 millones al Fondo. Bono mensual de $100.000 "
     "para propietarios de taxis y colectivos inscritos al 24-mar-2026, solo para combustible.",
     "$100.000 al mes (taxis y colectivos); hasta US$60 millones al Fondo", "Publicación (26-mar-2026) → 30-sep-2026 (kerosene); bono desde 1-abr-2026 por 6 meses"),
    ("G2", 21830, "18230-13", "Salario mínimo",
     "Eleva el ingreso mínimo mensual y reajusta la asignación familiar y maternal y el subsidio familiar.",
     "$553.553 (18 a 65 años); $412.938 (menores de 18 y mayores de 65); $356.815 (no remuneracional); subsidio familiar $22.601",
     "Desde 1-may-2026; desde 1-ene-2027 se reajusta por IPC (may–dic 2026)"),
    ("G3", 21833, "18384-08", "Tarifas eléctricas",
     "Crea el Fondo de Estabilización de Tarifas (FET) para estabilizar tarifas de clientes regulados y financiar el subsidio "
     "eléctrico residencial transitorio (art. 6° transitorio de la Ley 21.667), entre otras normas del sector.",
     "La ley no fija un monto por hogar", "Desde la publicación (31-jul-2026)"),
    ("G4", 21836, "18524-05", "Subsidio a la tasa hipotecaria",
     "Extiende y amplía el subsidio de hasta 60 puntos base a la tasa de créditos hipotecarios de viviendas nuevas (Ley 21.748): "
     "de 50.000 a 80.000 subsidios y valor máximo de la vivienda de 4.000 a 6.000 UF.",
     "Hasta 60 pb (Ley 21.748); 80.000 cupos; viviendas de hasta 6.000 UF", "Hasta el 31-may-2028"),
    ("G5", 21840, "18401-31", "Bono niñez",
     "Bono por una sola vez por cada niño o niña de hasta 13 años al 1-jun-2026 del 80 % más vulnerable (RSH); también nacidos "
     "entre el 2-jun-2026 y el 15-mar-2027. No es imponible ni tributable.",
     "$30.000 por causante", "Pago tras la publicación (4-sep-2026); se cobra dentro de 9 meses desde la emisión"),
    ("G6", 21848, "18684-05", "Bonos taxis y pescadores",
     "Extiende de 6 a 9 meses el bono de taxis y colectivos (Ley 21.811). Bono mensual para propietarios de embarcaciones de "
     "pesca artesanal de hasta 12 m de eslora, solo para combustible.",
     "$100.000 al mes (pescadores artesanales)", "Taxis: 9 meses desde abr-2026; pescadores: oct–dic 2026"),
    ("G7", 21850, "18216-05", "Reconstrucción (medidas a personas)",
     "Exención de IVA en la venta de viviendas; rebaja de 50 % del impuesto a herencias y donaciones (donaciones que indica); "
     "opción de tributación de arriendos de vivienda económica; facilidades de pago y condonación de intereses y multas (Tesorería).",
     "IVA: exención; herencias/donaciones: −50 %", "IVA: dic-2026 → dic-2027; herencias: 1-dic-2026 → 30-nov-2027; arriendos: desde 1-ene-2027; Tesorería: 180 días desde 17-oct-2026"),
    ("G8", 21857, "18885-05", "Gasolina y diésel",
     "Hasta el 7-abr-2027, el precio de referencia de cada gasolina no puede superar el vigente al 5-nov-2026, y el del diésel "
     "debe quedar al menos $100 por litro bajo ese valor. Reintegro de peajes a transporte de carga en 2027 (90 %, 65 % o 50 % según ingresos).",
     "Diésel: −$100/litro respecto del 5-nov-2026; gasolinas: tope en el valor del 5-nov-2026", "Primer decreto tras la publicación (17-nov-2026) → 7-abr-2027"),
]


def paquete_g(df, v):
    g = pd.DataFrame(G_ITEMS, columns=["id", "ley", "boletin", "tema", "que_cambia", "monto_o_porcentaje", "vigencia"])
    g = pd.concat([g, g["boletin"].apply(lambda b: _resumen_voto(v, b))], axis=1)
    g["bloques_si_no_abst"] = g["boletin"].apply(lambda b: fila_bloques(df, votacion_principal(v, b)["votacion_id"]))
    g["fuente_texto"] = BCN + g["ley"].astype(str)
    d = OUT / "G_bolsillo"
    d.mkdir(parents=True, exist_ok=True)
    g.to_csv(d / "G1_leyes_bolsillo.csv", index=False)
    _bloques_largo(df, v, list(zip(g["id"], g["boletin"]))).to_csv(d / "G2_votacion_general_por_bloque.csv", index=False)
    return g


# ----------------------------------------------------------------------------- H
def paquete_h(df, v):
    b = "18643-05"
    s = v[v["boletin"] == b].sort_values("fecha").copy()
    s["margen"] = (s["total_si"] - s["total_no"]).abs()
    s["empate"] = s["total_si"] == s["total_no"]
    d = OUT / "H_casa_propia"
    d.mkdir(parents=True, exist_ok=True)
    s[["votacion_id", "fecha", "articulo", "tipo_votacion_proyecto", "tramite_constitucional", "total_si", "total_no",
       "total_abstencion", "quorum", "resultado", "margen", "empate"]].to_csv(d / "H2_votaciones_sala.csv", index=False)
    res = (s.groupby(["quorum", "resultado"]).size().rename("votaciones").reset_index())
    res.to_csv(d / "H3_resumen_votaciones.csv", index=False)
    vp = votacion_principal(v, b)
    por_bloque(df, vp["votacion_id"]).to_csv(d / "H4_votacion_general_por_bloque.csv", index=False)
    return s, res, vp


def main():
    df = A.cargar(annos=[2026])
    v = _votaciones()
    f = paquete_f(df, v)
    g = paquete_g(df, v)
    s, res, vp = paquete_h(df, v)
    print(f[["id", "boletines", "correspondencia", "estado", "dias_en_tramite", "si_no_abst"]].to_string(index=False))
    print(g[["id", "ley", "si_no_abst", "bloques_si_no_abst"]].to_string(index=False))
    print(len(s), int(s["empate"].sum()), res.to_string(index=False), vp["votacion_id"])


if __name__ == "__main__":
    main()
