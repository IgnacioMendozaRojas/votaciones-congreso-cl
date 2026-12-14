"""Paquete K · Caja fiscal en los cambios de mando (2010, 2014, 2018, 2022, 2026).

Las cifras vienen de informes PDF de DIPRES y Hacienda leídos por la web: van marcadas
como "transcrita" y deben verificarse contra el original antes de publicar.
Corte: 31 de diciembre del año anterior a cada cambio de mando (último cierre anual
oficial disponible al asumir). Para 2026 se agrega el último dato antes del 11-mar-2026.
Uso: PYTHONPATH=src python -m congreso.paquete_k
"""
from pathlib import Path
import pandas as pd

OUT = Path("archivo/contenido/2026-12-paquetes/K_caja_fiscal")

DEUDA_STATS = ("DIPRES, Informe de Estadísticas de la Deuda Pública (dic-2025, publ. mar-2026), "
               "tabla 'Pasivos y Activos del Gobierno Central' pp. 7-8; "
               "https://www.dipres.gob.cl/598/articles-413339_doc_pdf.pdf")
DEUDA_TRIM = ("DIPRES, Reporte Trimestral Deuda del Gobierno Central a marzo 2026, Cuadro 1; "
              "https://www.dipres.gob.cl/598/articles-416588_doc_pdf.pdf")
REGLA = ("DIPRES, Estudios de Finanzas Públicas 2022/32 'Cumplimiento de las metas de regla fiscal "
         "en Chile: revisión histórica' (dic-2022), Cuadros 5.2-5.5 pp. 27-29; "
         "https://www.dipres.gob.cl/598/articles-299473_doc_pdf.pdf")
BCA25 = ("DIPRES, Indicador del Balance Cíclicamente Ajustado 2025 (mayo 2026), Cuadro II.14 p. 23; "
         "https://www.dipres.gob.cl/598/articles-413370_doc_pdf.pdf")
FS_IA21 = ("Hacienda, Informe Anual Fondos Soberanos 2021, cuadro C4 (FEES) p. 36; "
           "https://cms.hacienda.cl/hacienda/assets/documento/descargar/2f43a40b46136/1662405417")
FS_IA13 = ("Hacienda, Informe Anual Fondos Soberanos 2013, resumen p. 8; "
           "https://cms.hacienda.cl/hacienda/assets/documento/descargar/5b8a536092ae5/1587712099")
ATP_4T25 = ("DIPRES, Reporte Activos Consolidados del Tesoro Público 4T-2025 (publ. 30-ene-2026), "
            "tabla de datos anual; https://www.dipres.gob.cl/598/articles-404415_doc_pdf.pdf")
ATP_FEB26 = ("DIPRES, Reporte mensual Activos Consolidados del Tesoro Público feb-2026, sección II; "
             "https://www.dipres.gob.cl/598/articles-406848_doc_pdf.pdf")

FS_IA09 = ("Hacienda, Informe Anual Fondos Soberanos 2009 (mar-2010), Resumen; "
           "https://cms.hacienda.cl/hacienda/assets/documento/descargar/468fae1192ae5/1587712286")
EFP09 = ("DIPRES, Estadísticas de las Finanzas Públicas 2000-2009, cap. Deuda, sección 'Deuda Neta del Gobierno Central': "
         "posición acreedora neta del Gobierno Central de 11,1% del PIB a dic-2009 (deuda bruta 5,1% del PIB con el PIB de la época); "
         "https://www.dipres.gob.cl/598/articles-63318_doc_pdf.pdf; transcrita")
PFN09 = ("DIPRES, comunicado 'Ejecución Presupuestaria 2009 y estado de Activos y Fondos Financieros' "
         "(29-ene-2010): posición financiera neta del Gobierno Central Consolidado +3% del PIB 2009 "
         "(deuda neta = -PFN); https://www.dipres.gob.cl/598/articles-59567_doc_pdf.pdf")

# (transicion, fecha_corte, indicador, valor, unidad, fuente)
D = [
    # Deuda bruta y neta del Gobierno Central, % PIB
    (2010, "2009-12-31", "deuda_bruta_pct_pib", 5.8, "% PIB", DEUDA_TRIM),
    (2014, "2013-12-31", "deuda_bruta_pct_pib", 12.7, "% PIB", DEUDA_STATS),
    (2018, "2017-12-31", "deuda_bruta_pct_pib", 23.7, "% PIB", DEUDA_STATS),
    (2022, "2021-12-31", "deuda_bruta_pct_pib", 36.4, "% PIB", DEUDA_STATS),
    (2026, "2025-12-31", "deuda_bruta_pct_pib", 41.5, "% PIB", DEUDA_STATS),
    (2026, "2026-03-31", "deuda_bruta_pct_pib", 42.5, "% PIB", DEUDA_TRIM),
    (2014, "2013-12-31", "deuda_neta_pct_pib", -5.6, "% PIB", DEUDA_STATS),
    (2018, "2017-12-31", "deuda_neta_pct_pib", 4.4, "% PIB", DEUDA_STATS),
    (2022, "2021-12-31", "deuda_neta_pct_pib", 20.2, "% PIB", DEUDA_STATS),
    (2026, "2025-12-31", "deuda_neta_pct_pib", 26.6, "% PIB", DEUDA_STATS),
    (2014, "2013-12-31", "activos_financieros_gc_pct_pib", 18.4, "% PIB", DEUDA_STATS),
    (2018, "2017-12-31", "activos_financieros_gc_pct_pib", 19.2, "% PIB", DEUDA_STATS),
    (2022, "2021-12-31", "activos_financieros_gc_pct_pib", 16.2, "% PIB", DEUDA_STATS),
    (2026, "2025-12-31", "activos_financieros_gc_pct_pib", 14.9, "% PIB", DEUDA_STATS),
    # Deuda bruta en millones de pesos
    (2014, "2013-12-31", "deuda_bruta_mm_clp", 17553695, "MM$", DEUDA_STATS),
    (2018, "2017-12-31", "deuda_bruta_mm_clp", 42410915, "MM$", DEUDA_STATS),
    (2022, "2021-12-31", "deuda_bruta_mm_clp", 87262776, "MM$", DEUDA_STATS),
    (2026, "2025-12-31", "deuda_bruta_mm_clp", 141214222, "MM$", DEUDA_STATS),
    # Balance del año anterior, % PIB
    (2010, "2009", "balance_efectivo_pct_pib", -4.7, "% PIB", REGLA),
    (2014, "2013", "balance_efectivo_pct_pib", -0.6, "% PIB", REGLA),
    (2018, "2017", "balance_efectivo_pct_pib", -2.8, "% PIB", REGLA),
    (2022, "2021", "balance_efectivo_pct_pib", -7.7, "% PIB", REGLA),
    (2026, "2025", "balance_efectivo_pct_pib", -2.8, "% PIB", BCA25),
    (2010, "2009", "balance_estructural_pct_pib", -3.4, "% PIB", REGLA),
    (2014, "2013", "balance_estructural_pct_pib", -0.5, "% PIB", REGLA),
    (2018, "2017", "balance_estructural_pct_pib", -2.0, "% PIB", REGLA),
    (2022, "2021", "balance_estructural_pct_pib", -10.7, "% PIB", REGLA),
    (2026, "2025", "balance_estructural_pct_pib", -3.7, "% PIB", BCA25),
    (2010, "2009", "meta_estructural_pct_pib", 0.5, "% PIB", REGLA),
    (2014, "2013", "meta_estructural_pct_pib", -1.0, "% PIB", REGLA),
    (2018, "2017", "meta_estructural_pct_pib", -1.7, "% PIB", REGLA),
    # 2009 (cambio de mando 2010)
    (2010, "2009-12-31", "deuda_neta_pct_pib", -11.1, "% PIB", EFP09),
    (2010, "2009-12-31", "fees_musd", 11285, "MUS$", FS_IA09),
    (2010, "2009-12-31", "frp_musd", 3421, "MUS$", FS_IA09),
    (2010, "2009-12-31", "fees_mas_frp_musd", 14706, "MUS$", FS_IA09),
    # Otros activos del Tesoro Público (la "caja"), millones de US$
    (2018, "2017-12-31", "otros_activos_tesoro_musd", 3233.68, "MUS$", ATP_4T25),
    (2022, "2021-12-31", "otros_activos_tesoro_musd", 4097.58, "MUS$", ATP_4T25),
    (2026, "2025-12-31", "otros_activos_tesoro_musd", 46.28, "MUS$", ATP_4T25),
    # Fondos soberanos, millones de US$
    (2014, "2013-12-31", "fees_musd", 15419, "MUS$", FS_IA21),
    (2018, "2017-12-31", "fees_musd", 14739, "MUS$", FS_IA21),
    (2022, "2021-12-31", "fees_musd", 2457, "MUS$", FS_IA21),
    (2026, "2025-12-31", "fees_musd", 3889.06, "MUS$", ATP_4T25),
    (2026, "2026-02-28", "fees_musd", 3944.20, "MUS$", ATP_FEB26),
    (2026, "2025-12-31", "frp_musd", 10313.19, "MUS$", ATP_4T25),
    (2026, "2026-02-28", "frp_musd", 10327.67, "MUS$", ATP_FEB26),
    (2014, "2013-12-31", "fees_mas_frp_musd", 22754, "MUS$", FS_IA13),
    (2018, "2017-12-31", "fees_mas_frp_musd", 24749.78, "MUS$", ATP_4T25),
    (2022, "2021-12-31", "fees_mas_frp_musd", 9930.12, "MUS$", ATP_4T25),
    (2026, "2025-12-31", "fees_mas_frp_musd", 14202.24, "MUS$", ATP_4T25),
    (2018, "2017-12-31", "activos_tesoro_total_musd", 30165.17, "MUS$", ATP_4T25),
    (2022, "2021-12-31", "activos_tesoro_total_musd", 14899.87, "MUS$", ATP_4T25),
    (2026, "2025-12-31", "activos_tesoro_total_musd", 15195.91, "MUS$", ATP_4T25),
]

FALTA = [
    (2010, "deuda_neta_pct_pib", "Cifra de 2009 calculada con el PIB de la época (la serie 2013-2025 usa PIB revisado); comparar con cautela"),
    (2014, "activos_tesoro_total_musd", "La serie del reporte de activos del Tesoro parte en 2014"),
    (2022, "meta_estructural_pct_pib", "No visible en el extracto del estudio 2022/32"),
    (2026, "meta_estructural_pct_pib", "Decreto de política fiscal vigente para 2025 (por leer)"),
    (None, "emisiones_deuda_anio", "Autorización de endeudamiento de cada Ley de Presupuestos y emisiones efectivas (Oficina de la Deuda Pública)"),
    (None, "prueba_de_estres_tasas", "Sin sensibilidad oficial a alza de tasas; informe CFA no descargado (HTTP 429)"),
    (None, "afirmaciones_caja_2026", "2-3 afirmaciones de cada lado con fuente primaria (Cuenta Pública, Hacienda, actas de comisión): por reunir"),
]


def coma(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".").rstrip("0").rstrip(",")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(D, columns=["transicion", "fecha_corte", "indicador", "valor", "unidad", "fuente"])
    df["tipo_fuente"] = "transcrita"
    df.to_csv(OUT / "K2_largo.csv", index=False)
    main_ind = ["deuda_bruta_pct_pib", "deuda_neta_pct_pib", "balance_efectivo_pct_pib",
                "balance_estructural_pct_pib", "fees_musd", "fees_mas_frp_musd", "otros_activos_tesoro_musd"]
    anual = df[~df.fecha_corte.isin(["2026-03-31", "2026-02-28"])]
    t = anual[anual.indicador.isin(main_ind)].pivot_table(index="transicion", columns="indicador",
                                                          values="valor", aggfunc="first")
    t = t.reindex(columns=main_ind).reindex([2010, 2014, 2018, 2022, 2026])
    t.map(lambda v: "" if pd.isna(v) else coma(v)).to_csv(OUT / "K1_transiciones.csv")
    pd.DataFrame(FALTA, columns=["transicion", "indicador", "que_falta"]).to_csv(OUT / "K3_huecos.csv", index=False)
    print(t)


if __name__ == "__main__":
    main()
