"""Paquete P · Modelos de desarrollo 1980-2025.

Países: China, Venezuela, Cuba, Vietnam, Corea del Sur, Polonia, Argentina, Chile.
Casos de autoritarismo de derecha dentro de la ventana: Chile 1973-1990 y Corea del Sur 1980-1987.
Uso: PYTHONPATH=src python -m congreso.paquete_p
"""
from pathlib import Path
import pandas as pd
from congreso import externo as X

OUT = Path("archivo/contenido/2026-12-paquetes/P_modelos_desarrollo")
PAISES = ["CHN", "VEN", "CUB", "VNM", "KOR", "POL", "ARG", "CHL"]
NOMBRE = {"CHN": "China", "VEN": "Venezuela", "CUB": "Cuba", "VNM": "Vietnam", "KOR": "Corea del Sur",
          "POL": "Polonia", "ARG": "Argentina", "CHL": "Chile"}
FH_NOMBRE = {"CHN": "China", "VEN": "Venezuela", "CUB": "Cuba", "VNM": "Vietnam", "KOR": "South Korea",
             "POL": "Poland", "ARG": "Argentina", "CHL": "Chile"}
PERIODOS = [(1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025)]
CASOS = [("CHL", "Chile 1973-1990 (régimen militar)", 1973, 1989), ("KOR", "Corea del Sur 1980-1987 (régimen militar)", 1980, 1987)]
# Años con estadísticas nacionales suspendidas o no publicadas: las cifras que existan son estimaciones externas.
ESTIMACION_EXTERNA = {"VEN": 2014}


def series():
    s = {
        "pib_pc_ppa_usd2021": ("Banco Mundial NY.GDP.PCAP.PP.KD", X.wb("P", "NY.GDP.PCAP.PP.KD")),
        "inflacion_pct": ("Banco Mundial FP.CPI.TOTL.ZG", X.wb("P", "FP.CPI.TOTL.ZG")),
        "inflacion_fmi_pct": ("FMI WEO PCPIPCH", X.imf("P", "PCPIPCH")),
        "pobreza_3usd_pct": ("Banco Mundial SI.POV.DDAY", X.wb("P", "SI.POV.DDAY")),
        "deuda_gobierno_pct_pib": ("FMI Global Debt Database GG_DEBT_GDP", X.imf("P", "GG_DEBT_GDP")),
        "deuda_privada_pct_pib": ("FMI Global Debt Database PVD_LS", X.imf("P", "PVD_LS")),
        "migracion_neta": ("Banco Mundial SM.POP.NETM", X.wb("P", "SM.POP.NETM")),
        "poblacion": ("Banco Mundial SP.POP.TOTL", X.wb("P", "SP.POP.TOTL")),
    }
    v = X.vdem()
    s["vdem_libdem"] = ("V-Dem v16 v2x_libdem", v.rename(columns={"v2x_libdem": "valor"})[["pais", "anio", "valor"]])
    return s


def resumen(s, pais, a0, a1):
    def sel(k):
        d = s[k][1]
        return d[(d.pais == pais) & d.anio.between(a0, a1)].sort_values("anio")
    fila = {}
    pib = sel("pib_pc_ppa_usd2021")
    fila["pib_pc_ppa_inicio"] = pib.valor.iloc[0] if len(pib) else None
    fila["pib_pc_ppa_fin"] = pib.valor.iloc[-1] if len(pib) else None
    fila["pib_pc_anios"] = f"{pib.anio.iloc[0]}-{pib.anio.iloc[-1]}" if len(pib) else ""
    if len(pib) > 1:
        n = pib.anio.iloc[-1] - pib.anio.iloc[0]
        fila["pib_pc_crec_anual_pct"] = ((pib.valor.iloc[-1] / pib.valor.iloc[0]) ** (1 / n) - 1) * 100
    inf = sel("inflacion_pct")
    fuente_inf = "Banco Mundial"
    if len(inf) < (a1 - a0 + 1) / 2:
        inf, fuente_inf = sel("inflacion_fmi_pct"), "FMI"
    fila["inflacion_mediana_pct"] = inf.valor.median() if len(inf) else None
    fila["inflacion_max_pct"] = inf.valor.max() if len(inf) else None
    fila["inflacion_fuente"] = fuente_inf if len(inf) else ""
    pob = sel("pobreza_3usd_pct")
    fila["pobreza_ultima_pct"] = pob.valor.iloc[-1] if len(pob) else None
    fila["pobreza_anio"] = pob.anio.iloc[-1] if len(pob) else None
    for k in ["deuda_gobierno_pct_pib", "deuda_privada_pct_pib"]:
        d = sel(k)
        fila[k + "_fin"] = d.valor.iloc[-1] if len(d) else None
    mig, pop = sel("migracion_neta"), sel("poblacion")
    if len(mig) and len(pop):
        m = mig.merge(pop, on=["pais", "anio"], suffixes=("_m", "_p"))
        fila["migracion_neta_x1000_anual"] = (m.valor_m / m.valor_p * 1000).mean()
    vd = sel("vdem_libdem")
    fila["vdem_libdem_media"] = vd.valor.mean() if len(vd) else None
    return fila


def calidad(s, fh):
    """Tabla calidad del dato: país x indicador x periodo -> oficial / estimación externa / sin dato."""
    filas = []
    for p in PAISES:
        for a0, a1 in PERIODOS:
            for k, (fuente, d) in s.items():
                if k in ("poblacion", "inflacion_fmi_pct"):
                    continue
                x = d[(d.pais == p) & d.anio.between(a0, a1)]
                if k == "inflacion_pct" and len(x) < (a1 - a0 + 1) / 2:
                    d2 = s["inflacion_fmi_pct"][1]
                    x2 = d2[(d2.pais == p) & d2.anio.between(a0, a1)]
                    if len(x2):
                        x, fuente = x2, s["inflacion_fmi_pct"][0]
                if not len(x):
                    cal = "sin dato"
                elif k == "vdem_libdem":
                    cal = "estimación externa (índice de expertos)"
                elif p in ESTIMACION_EXTERNA and x.anio.max() >= ESTIMACION_EXTERNA[p]:
                    cal = "estimación externa (estadística nacional suspendida desde " + str(ESTIMACION_EXTERNA[p]) + ")"
                else:
                    cal = "oficial (vía organismo internacional)"
                filas.append((p, NOMBRE[p], f"{a0}-{a1}", k, fuente, len(x), cal))
            f = fh[(fh.nombre == FH_NOMBRE[p]) & fh.anio.between(a0, a1)]
            filas.append((p, NOMBRE[p], f"{a0}-{a1}", "freedom_house_estado", "Freedom House FIW 1973-2024",
                          int(f.estado.notna().sum()), "estimación externa (índice de expertos)" if f.estado.notna().any() else "sin dato"))
    return pd.DataFrame(filas, columns=["pais", "nombre", "periodo", "indicador", "fuente", "n_anios_con_dato", "calidad"])


def coma(x, d=1):
    if x is None or pd.isna(x):
        return ""
    t = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return t


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = series()
    fh = X.freedom_house()
    filas = []
    for p in PAISES:
        for a0, a1 in PERIODOS:
            r = resumen(s, p, a0, a1)
            f = fh[(fh.nombre == FH_NOMBRE[p]) & (fh.anio <= a1)].sort_values("anio")
            r["freedom_house_estado_fin"] = f.estado.iloc[-1] if len(f) else None
            filas.append({"pais": p, "nombre": NOMBRE[p], "periodo": f"{a0}-{a1}", **r})
    for p, nom, a0, a1 in CASOS:
        r = resumen(s, p, a0, a1)
        f = fh[(fh.nombre == FH_NOMBRE[p]) & (fh.anio <= a1)].sort_values("anio")
        r["freedom_house_estado_fin"] = f.estado.iloc[-1] if len(f) else None
        filas.append({"pais": p, "nombre": nom, "periodo": f"{a0}-{a1}", **r})
    t = pd.DataFrame(filas)
    t.to_csv(OUT / "P2_periodos_largo.csv", index=False)
    v = t.copy()
    for c in v.columns:
        if v[c].dtype.kind == "f" and c != "pobreza_anio":
            v[c] = v[c].map(lambda x: coma(x, 0 if "pib" in c and "crec" not in c else (2 if "vdem" in c else 1)))
    v["pobreza_anio"] = t.pobreza_anio.map(lambda x: "" if pd.isna(x) else int(x))
    v.to_csv(OUT / "P1_tabla_principal.csv", index=False)
    calidad(s, fh).to_csv(OUT / "P3_calidad_dato.csv", index=False)
    print(v[["nombre", "periodo", "pib_pc_ppa_fin", "pib_pc_crec_anual_pct", "inflacion_mediana_pct",
             "pobreza_ultima_pct", "vdem_libdem_media", "freedom_house_estado_fin", "migracion_neta_x1000_anual"]].to_string())


if __name__ == "__main__":
    main()
