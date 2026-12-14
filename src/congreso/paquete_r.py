"""Paquete R · ¿Alcanza el sueldo? (mensual desde 2018).

Uso: PYTHONPATH=src python -m congreso.paquete_r
"""
import re
import subprocess
from pathlib import Path
import pandas as pd
from congreso import externo as X

OUT = Path("archivo/contenido/2026-12-paquetes/R_alcanza_el_sueldo")
SI = "https://si3.bcentral.cl/Siete/ES/Siete/Cuadro/"
F_IR = SI + "CAP_EMP_REM_DEM/MN_EMP_REM_DEM13/ED_IND_REM_M_EMP_2023 (INE vía BCCh, empalmada base 2023)"
F_IR12 = SI + "CAP_EMP_REM_DEM/MN_EMP_REM_DEM13/ED_V12_REM_M_2023_EMP (INE vía BCCh)"
F_IPC = SI + "CAP_PRECIOS/MN_CAP_PRECIOS/IPC_EMP_2023 (INE vía BCCh, empalmada base 2023)"
F_DIV18 = SI + "CAP_PRECIOS/MN_CAP_PRECIOS/IPC_DIV_2018 (INE vía BCCh, base 2018)"
F_DIV23 = SI + "CAP_PRECIOS/MN_CAP_PRECIOS/IPC_DIV_2023 (INE vía BCCh, base 2023)"
DIVS = {"alimentos": ("ALIMENTOS Y BEBIDAS NO ALCOHÓLICAS", "División - Alimentos y bebidas no alcohólicas"),
        "vivienda_servicios_basicos": ("VIVIENDA Y SERVICIOS BÁSICOS", "División - Vivienda y servicios básicos"),
        "transporte": ("TRANSPORTE", "División - Transporte")}
CBA_URL = "https://observatorio.ministeriodesarrollosocial.gob.cl/storage/docs/cba/nueva_serie/"


# Transcritas de boletines INE (PDF). Verificar antes de publicar.
SEXO = [
    ("tasa_desocupacion", "nov-2025 a ene-2026", 8.7, 8.0, 8.3,
     "INE, Boletín ENE N° 328, transcrita; https://www.ine.gob.cl/docs/default-source/ocupacion-y-desocupacion/boletines/2025/nacional/ene-nacional-328.pdf"),
    ("tasa_ocupacion_informal", "oct-dic 2025", 28.7, 25.4, None,
     "INE, Boletín Informalidad N° 33, transcrita; https://www.ine.gob.cl/docs/default-source/informalidad-y-condiciones-laborales/boletines/2025/ene-informalidad-33.pdf"),
]


def var12(s):
    s = s.sort_index()
    return (s / s.shift(12) - 1) * 100


def mensual():
    ir = X.bcch("R", "bcch_ir_emp_2023.html")
    ir12 = X.bcch("R", "bcch_ir_v12_2023_emp.html")
    ipc = X.bcch("R", "bcch_ipc_emp_2023.html")
    d18, d23 = X.bcch("R", "bcch_ipc_div_2018.html"), X.bcch("R", "bcch_ipc_div_2023.html")
    t = pd.DataFrame({
        "ir_nominal_var12": ir12[ir12.serie == "Índice de remuneraciones"].set_index("fecha").valor,
        "ir_real_var12": ir12[ir12.serie == "Índice real de remuneraciones"].set_index("fecha").valor,
        "ir_real_indice": ir[ir.serie == "Índice real de remuneraciones"].set_index("fecha").valor,
        "ipc_var12": var12(ipc.set_index("fecha").valor),
    })
    for k, (n18, n23) in DIVS.items():
        a = var12(d18[d18.serie == n18].set_index("fecha").valor)
        b = var12(d23[d23.serie == n23].set_index("fecha").valor)
        t[f"ipc_{k}_var12"] = b.combine_first(a)  # base 2023 desde ene-2024; base 2018 hasta dic-2023
    return t[t.index >= "2018-01-01"]


def cba():
    filas = []
    for f in sorted((X.RAW / "R").glob("mds_cba_*.pdf")):
        txt = subprocess.run(["pdftotext", str(f), "-"], capture_output=True, text=True).stdout.replace("\n", " ")
        a, m = re.findall(r"mds_cba_(\d{4})_(\d{2})", f.name)[0]
        m1 = re.search(r"canasta básica de alimentos alcanzó un valor mensual de \$([\d.]+)", txt, re.I)
        m2 = re.search(r"Canasta Básica de Alimentos registró un valor de \$([\d.]+)", txt)
        v = m1 or m2
        serie = "metodología 2012 (EPF 2011-2012)" if m1 else "metodología 2024 (canasta saludable, EPF 2021-2022)"
        url = CBA_URL + (f"{a}/Valor_CBA_y_LPs_{a[2:]}.{m}.pdf" if m1 else f"{a}/Informe_CBA_{a}_{m}.pdf")
        filas.append((f"{a}-{m}", int(v.group(1).replace(".", "")) if v else None, serie, url))
    return pd.DataFrame(filas, columns=["mes", "cba_pesos_por_persona", "metodologia", "fuente"])


def coma(x, d=1):
    return "" if pd.isna(x) else f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = mensual()
    m.index = m.index.strftime("%Y-%m")
    m.round(3).to_csv(OUT / "R2_mensual.csv", index_label="mes")
    # Tabla principal: diciembre de cada año + último mes disponible
    meses = [f"{a}-12" for a in range(2018, 2026)] + [m.dropna(subset=["ir_real_var12"]).index.max()]
    p = m.loc[[x for x in meses if x in m.index]]
    c = cba().set_index("mes")
    p = p.join(c[["cba_pesos_por_persona", "metodologia"]], how="left")
    c.to_csv(OUT / "R3_canasta_basica.csv")
    lur = X.imf("P", "LUR")
    lur = lur[lur.pais == "CHL"].set_index("anio").valor
    p["desocupacion_anual_pct_fmi"] = [lur.get(int(i[:4])) if i.endswith("-12") else None for i in p.index]
    pd.DataFrame(SEXO, columns=["indicador", "periodo", "mujeres_pct", "hombres_pct", "total_pct", "fuente"]).to_csv(
        OUT / "R4_brechas_sexo.csv", index=False)
    v = p.copy()
    for col in v.columns:
        if col.endswith("var12"):
            v[col] = v[col].map(coma)
    v["desocupacion_anual_pct_fmi"] = p.desocupacion_anual_pct_fmi.map(coma)
    v["ir_real_indice"] = p.ir_real_indice.map(coma)
    v["cba_pesos_por_persona"] = p.cba_pesos_por_persona.map(lambda x: coma(x, 0))
    v.to_csv(OUT / "R1_tabla_principal.csv", index_label="mes")
    print(v.drop(columns=["metodologia"]).to_string())
    # Acumulados 2018-último mes
    ult = m.dropna(subset=["ir_real_indice"]).index.max()
    print("IR real acumulado dic-2017 -> ", ult)


if __name__ == "__main__":
    main()
