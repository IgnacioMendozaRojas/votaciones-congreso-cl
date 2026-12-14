"""Paquete N · Inversión.

Uso: PYTHONPATH=src python -m congreso.paquete_n
"""
from pathlib import Path
import pandas as pd
from congreso import externo as X

OUT = Path("archivo/contenido/2026-12-paquetes/N_inversion")
COMP = ["CHL", "PER", "COL", "MEX", "BRA", "ARG", "URY"]
NOMBRE = {"CHL": "Chile", "PER": "Perú", "COL": "Colombia", "MEX": "México", "BRA": "Brasil", "ARG": "Argentina", "URY": "Uruguay"}


def cobre():
    d = pd.read_excel(X.RAW / "N" / "wb_cmo_historical_monthly.xlsx", "Monthly Prices", header=None)
    s = d.iloc[6:, [0, 64]].dropna()
    s.columns = ["mes", "cobre_usd_ton"]
    s["fecha"] = pd.to_datetime(s.mes.str.replace("M", "-") + "-01")
    s["cobre_usd_ton"] = pd.to_numeric(s.cobre_usd_ton, errors="coerce")
    return s.set_index("fecha").cobre_usd_ton


def trimestral():
    f = X.bcch("N", "bcch_ccnn2018_s4_p4_trim.html")
    fb = f[f.serie == "Formación bruta de capital fijo trimestral"].set_index("fecha").valor
    b = X.bcch("N", "bcch_bp_cf_pasivos.html")
    ied = b[b.serie == "Inversión directa pasivos"].set_index("fecha").valor
    tpm = X.bcch("N", "bcch_tpm.html")
    tpm = tpm[tpm.serie == "Tasa de interés de política monetaria"].set_index("fecha").valor
    cu = cobre()
    q = pd.DataFrame({"fbcf_mm_clp_encadenado": fb, "ied_pasivos_musd": ied})
    q["fbcf_var_anual_pct"] = (q.fbcf_mm_clp_encadenado / q.fbcf_mm_clp_encadenado.shift(4) - 1) * 100
    q["tpm_prom_ultimo_mes_trim_pct"] = tpm.resample("QS").last()
    q["cobre_usd_ton_prom"] = cu.resample("QS").mean()
    q = q[q.index >= "2018-01-01"]
    q.index = [f"{d.year}-T{(d.month - 1) // 3 + 1}" for d in q.index]
    return q


def comparado():
    ied = X.wb("N", "BX.KLT.DINV.CD.WD")
    pct = X.wb("N", "BX.KLT.DINV.WD.GD.ZS")
    pop = X.wb("P", "SP.POP.TOTL")
    m = ied.merge(pop, on=["pais", "anio"], suffixes=("_ied", "_pop")).merge(pct.rename(columns={"valor": "pct_pib"}), on=["pais", "anio"], how="left")
    m["ied_per_capita_usd"] = m.valor_ied / m.valor_pop
    m = m[m.pais.isin(COMP) & (m.anio >= 2010)]
    m.rename(columns={"valor_ied": "ied_entrada_neta_usd"})[["pais", "anio", "ied_entrada_neta_usd", "pct_pib", "ied_per_capita_usd"]].to_csv(
        OUT / "N3_ied_comparada_anual.csv", index=False)
    r = []
    for p, g in m.groupby("pais"):
        u = g.anio.max()
        r.append((p, NOMBRE[p], g[g.anio.between(2015, 2019)].pct_pib.mean(), g[g.anio.between(2020, 2024)].pct_pib.mean(),
                  g[g.anio == u].pct_pib.iloc[0], g[g.anio == u].ied_per_capita_usd.iloc[0], u))
    return pd.DataFrame(r, columns=["pais", "nombre", "ied_pct_pib_prom_2015_2019", "ied_pct_pib_prom_2020_2024",
                                    "ied_pct_pib_ultimo", "ied_per_capita_usd_ultimo", "ultimo_anio"]).set_index("pais").loc[COMP].reset_index()


def coma(x, d=1):
    return "" if pd.isna(x) else f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    q = trimestral()
    q.round(3).to_csv(OUT / "N2_trimestral_chile.csv", index_label="trimestre")
    v = q.copy()
    for c, d in [("fbcf_mm_clp_encadenado", 0), ("ied_pasivos_musd", 0), ("fbcf_var_anual_pct", 1), ("tpm_prom_ultimo_mes_trim_pct", 2), ("cobre_usd_ton_prom", 0)]:
        v[c] = q[c].map(lambda x: coma(x, d))
    v.to_csv(OUT / "N1_tabla_principal_chile.csv", index_label="trimestre")
    c = comparado()
    cv = c.copy()
    for k in ["ied_pct_pib_prom_2015_2019", "ied_pct_pib_prom_2020_2024", "ied_pct_pib_ultimo"]:
        cv[k] = c[k].map(coma)
    cv["ied_per_capita_usd_ultimo"] = c.ied_per_capita_usd_ultimo.map(lambda x: coma(x, 0))
    cv.to_csv(OUT / "N1b_ied_comparada.csv", index=False)
    print(v.tail(12).to_string()); print(cv.to_string())


WGI = {"va": "voz_y_rendicion_de_cuentas", "pv": "estabilidad_politica", "ge": "efectividad_del_gobierno",
       "rq": "calidad_regulatoria", "rl": "estado_de_derecho", "cc": "control_de_corrupcion"}


def wgi(anios=(2012, 2022, 2025)):
    """WGI revisión 2025 (Banco Mundial). Percentil calculado: % de economías con estimación menor, por dimensión y año."""
    d = pd.read_csv("data/externo/wgi/wgi_revision2025.csv").dropna(subset=["estimacion"])
    d["percentil"] = d.groupby(["dimension", "anio"]).estimacion.rank(method="min").sub(1).div(
        d.groupby(["dimension", "anio"]).estimacion.transform("count") - 1).mul(100)
    t = d[d.pais.isin(COMP) & d.anio.isin(anios)].copy()
    t["indicador"] = t.dimension.map(WGI)
    t["nombre"] = t.pais.map(NOMBRE)
    t = t[["indicador", "anio", "pais", "nombre", "estimacion", "puntaje_0_100", "percentil"]].sort_values(["indicador", "anio", "pais"])
    t.round(2).to_csv(OUT / "N4_wgi.csv", index=False)
    return t.pivot_table(index=["indicador", "anio"], columns="nombre", values="percentil")


if __name__ == "__main__":
    main()
    print(wgi().round(1).to_string())
