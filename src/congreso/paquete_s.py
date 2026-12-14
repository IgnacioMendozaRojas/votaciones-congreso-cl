"""Paquete S · Seguridad comparada.

Uso: PYTHONPATH=src python -m congreso.paquete_s
"""
from pathlib import Path
import pandas as pd
from congreso import externo as X

OUT = Path("archivo/contenido/2026-12-paquetes/S_seguridad")
PAISES = ["CHL", "PER", "COL", "ARG", "URY", "MEX", "BRA"]
NOMBRE = {"CHL": "Chile", "PER": "Perú", "COL": "Colombia", "ARG": "Argentina", "URY": "Uruguay", "MEX": "México", "BRA": "Brasil"}

F_SPD = ("Subsecretaría de Prevención del Delito, Informe Nacional de Víctimas de Homicidios Consumados en Chile 2025, "
         "Tablas 1 y 2 (p. 10), tasas con proyecciones de población INE 2024; transcrita; "
         "https://www.fiscaliadechile.cl/sites/default/files/2026-03/Informe%20de%20vi%CC%81ctimas%20de%20homicidios%20consumados%202025_VF.pdf")
CHL_OFICIAL = [(2018, 845, 4.5), (2019, 924, 4.9), (2020, 1115, 5.8), (2021, 906, 4.7), (2022, 1330, 6.8),
               (2023, 1249, 6.3), (2024, 1209, 6.1), (2025, 1091, 5.4)]
F_ENUSC = ("INE/SPD, Síntesis de resultados ENUSC 2025 (jul-2026), secciones 2 y 4; transcrita de una copia del PDF oficial "
           "(https://adprensa.cl/wp/wp-content/uploads/2026/07/sintesis-nacional-enusc-2025.pdf); verificar en ine.gob.cl")
# 2024 = valor 2025 menos la diferencia publicada (derivado).
ENUSC = [
    ("victimizacion_hogares_delitos_violentos_pct", 8.5, 7.9),
    ("victimizacion_personas_delitos_violentos_pct", 5.8, 5.2),
    ("percepcion_aumento_delincuencia_pais_pct", 87.7, 82.9),
    ("expectativa_ser_victima_pct", 57.0, 52.8),
    ("temor_caminar_solo_de_noche_pct", 67.9, 65.5),
]


def coma(x, d=1):
    return "" if pd.isna(x) else f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    h = X.wb("S", "VC.IHR.PSRC.P5")
    h = h[h.pais.isin(PAISES) & (h.anio >= 2010)]
    t = h.pivot(index="anio", columns="pais", values="valor")[PAISES]
    t.columns = [NOMBRE[c] for c in t.columns]
    t.round(2).to_csv(OUT / "S2_homicidios_comparados_largo.csv")
    t.map(coma).to_csv(OUT / "S1_homicidios_comparados.csv")
    c = pd.DataFrame(CHL_OFICIAL, columns=["anio", "victimas", "tasa_100mil"])
    c["fuente"] = F_SPD
    c.assign(tasa_100mil=c.tasa_100mil.map(coma)).to_csv(OUT / "S3_homicidios_chile_oficial.csv", index=False)
    e = pd.DataFrame(ENUSC, columns=["indicador", "2024", "2025"])
    e["nota_2024"] = "derivado: valor 2025 menos la diferencia publicada"
    e["fuente"] = F_ENUSC
    e.assign(**{k: e[k].map(coma) for k in ["2024", "2025"]}).to_csv(OUT / "S4_enusc_2024_2025.csv", index=False)
    print(t.map(coma).to_string())


if __name__ == "__main__":
    main()
