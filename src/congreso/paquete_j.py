"""Paquete J · Lo que te dan y lo que cuesta. Extiende el paquete G (leyes publicadas desde el 11-mar-2026)
con el costo fiscal y el financiamiento según el informe financiero (IF) de DIPRES.

Las cifras de costo están transcritas de los PDF de DIPRES (descargados en data/externo/raw/J).
Uso: PYTHONPATH=src python -m congreso.paquete_j
"""
from pathlib import Path
import pandas as pd

G = Path("archivo/contenido/2026-12-especiales/G_bolsillo")
OUT = Path("archivo/contenido/2026-12-paquetes/J_cuanto_cuesta")
U = "https://www.dipres.gob.cl/604/articles-{}_doc_pdf.pdf"
# clave G, IF, fecha IF, costo fiscal (texto con unidades y años), financiamiento, archivo, nota
IF = [
    ("G1", "IF N°74", "2026-03-23",
     "Mayor gasto de hasta US$60 millones ($53.760 millones) por el aporte al FEPP; bono a taxis colectivos $57.770 millones durante su vigencia (96.283 beneficiarios); "
     "mayores ingresos por $124.463 millones por la rebaja del crédito del impuesto específico al diésel para no transportistas",
     "Tesoro Público (FEPP); bono con cargo al art. 3° transitorio de la Ley 20.378", "406785",
     "IF del mensaje; verificar si hubo IF complementarios en la tramitación"),
    ("G2", "IF N°087", "2026-04-30",
     "Mayor gasto $12.411 millones en 2026 y $29.273 millones en régimen (2027), en $ de 2026",
     "Partida Tesoro Público (2026)", "413344",
     "El IF corresponde al mensaje (IMM $546.546); la ley fijó $553.553: falta el IF de la indicación que subió el monto"),
    ("G3", "IF N°135 y complementario N°160", "2026-06-22 / 2026-07-07",
     "Según DIPRES, no irroga mayor gasto fiscal: el subsidio y las reliquidaciones se financian con el Fondo de Estabilización de Tarifas y cargos en la tarifa",
     "Fondo de Estabilización de Tarifas (cargos a clientes regulados)", "416571", ""),
    ("G4", "IF N°185", "2026-08-04",
     "Mayor gasto de $842 millones en 2027, máximo de $19.596 millones en 2029, decreciente hasta 2055 ($ de 2026); aportes de capital al FOGAES por hasta US$175 millones",
     "Primer año: Tesoro Público; años siguientes: leyes de presupuestos", "422445", ""),
    ("G5", "", "", "[FALTA DATO] IF del bono niñez (boletín 18401-31) no ubicado", "", "", "Por subir: IF del boletín 18401-31"),
    ("G6", "", "", "[FALTA DATO] IF de la extensión de bonos y bono a pescadores (boletín 18684-05) no ubicado", "", "", "Por subir: IF del boletín 18684-05"),
    ("G7", "IF sustitutivo N°120", "2026-06-04",
     "Exención transitoria de IVA a viviendas nuevas: −0,12 % del PIB el año 1 y −0,17 % el año 2 en ingresos (Tabla 10). El efecto consolidado del proyecto está en las Tablas 13 y 14, que son imágenes y no se transcribieron",
     "Ver IF (medidas de gasto e ingreso; incluye efecto por mayor crecimiento)", "416537",
     "IF de junio; la ley se publicó después: verificar IF posteriores"),
    ("G8", "IF sustitutivo N°273", "2026-11-16",
     "Efecto fiscal total −$278.827 millones (año 1, 2026), −$523.411 millones (año 2) y −$18.349 millones (año 3), en $ de 2026; incluye MEPCO, reintegros de IEC y peajes y crédito IEC a buses",
     "Primer año: Tesoro Público; flujos financiados con venta de activos del Tesoro (partida 50)", "437459", ""),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    g1 = pd.read_csv(G / "G1_leyes_bolsillo.csv").rename(columns={"id": "clave"})
    f = pd.DataFrame(IF, columns=["clave", "informe_financiero", "fecha_if", "costo_fiscal", "financiamiento", "articulo", "nota"])
    f["fuente_if"] = f.articulo.map(lambda a: U.format(a) + " (transcrita)" if a else "")
    t = g1[["clave", "ley", "boletin", "tema", "que_cambia", "monto_o_porcentaje", "vigencia", "votacion_principal",
            "si_no_abst", "bloques_si_no_abst"]].merge(f.drop(columns="articulo"), on="clave", how="left")
    t.to_csv(OUT / "J1_tabla_principal.csv", index=False)
    (G / "G2_votacion_general_por_bloque.csv").exists() and pd.read_csv(G / "G2_votacion_general_por_bloque.csv").to_csv(
        OUT / "J2_votacion_general_por_bloque.csv", index=False)
    print(t[["clave", "ley", "tema", "informe_financiero", "costo_fiscal"]].to_string(max_colwidth=80))


if __name__ == "__main__":
    main()
