"""Paquete O · Chile comparado (CHL, DEU, ESP, GBR, USA, URY, PER, COL).

Uso: PYTHONPATH=src python -m congreso.paquete_o
"""
from pathlib import Path
import pandas as pd

OUT = Path("archivo/contenido/2026-12-paquetes/O_chile_comparado")
PAISES = ["CHL", "DEU", "ESP", "GBR", "USA", "URY", "PER", "COL"]
NOMBRE = {"CHL": "Chile", "DEU": "Alemania", "ESP": "España", "GBR": "Reino Unido", "USA": "Estados Unidos",
          "URY": "Uruguay", "PER": "Perú", "COL": "Colombia"}
PG = Path("data/externo/raw/O")

# Reglas institucionales de la cámara baja. Fuente: texto constitucional/legal citado (curado; verificar antes de publicar).
INST = [
    # pais, sistema_gobierno, sistema_electoral, umbral_legal, censura_constructiva, disolucion_parlamento, fuente
    ("CHL", "Presidencial", "Proporcional D'Hondt en 28 distritos (3 a 8 escaños)", "No", "No (solo acusación constitucional)", "No",
     "Constitución arts. 47, 52; Ley 18.700 art. 121 (D'Hondt); Ley 20.840"),
    ("DEU", "Parlamentario", "Proporcional personalizado (mixto)", "5 % nacional o 3 mandatos directos", "Sí (art. 67 GG)", "Limitada (arts. 63 y 68 GG)",
     "Grundgesetz arts. 63, 67, 68; Bundeswahlgesetz § 4 y § 6; BVerfG 2 BvF 1/23 (30-jul-2024)"),
    ("ESP", "Parlamentario", "Proporcional D'Hondt en 52 circunscripciones", "3 % por circunscripción", "Sí (art. 113 CE)", "Sí (art. 115 CE)",
     "Constitución arts. 113, 115; LOREG art. 163"),
    ("GBR", "Parlamentario", "Mayoría relativa en distritos uninominales", "No", "No (moción de no confianza simple)", "Sí (a petición del Primer Ministro)",
     "Dissolution and Calling of Parliament Act 2022; Parliamentary Constituencies Act 1986"),
    ("USA", "Presidencial", "Mayoría relativa en distritos uninominales", "No", "No", "No",
     "Constitución art. I; 2 U.S.C. § 2c"),
    ("URY", "Presidencial", "Proporcional (D'Hondt nacional por lemas)", "No", "No (censura a ministros, art. 147)", "Sí, condicionada (art. 148)",
     "Constitución arts. 88, 147, 148"),
    ("PER", "Presidencial", "Proporcional D'Hondt; bicameral desde 2026", "5 % de votos válidos y mínimo de escaños", "No (censura a ministros, art. 132)", "Sí, si se censura o niega confianza a dos gabinetes (art. 134)",
     "Constitución arts. 132, 134; Ley 28094 art. 13 (valla)"),
    ("COL", "Presidencial", "Proporcional (cifra repartidora) por departamento", "Cámara: 50 % del cuociente; Senado: 3 %", "No (moción de censura a ministros, art. 135)", "No",
     "Constitución arts. 135, 263"),
]


def duracion_gabinetes(desde="1990-01-01"):
    c = pd.read_csv(PG / "parlgov_view_cabinet.csv", parse_dates=["start_date"])
    u = c.drop_duplicates("cabinet_id").sort_values(["country_name_short", "start_date"])
    u["fin"] = u.groupby("country_name_short")["start_date"].shift(-1)
    u = u[(u.start_date >= desde) & u.fin.notna()]
    u["dias"] = (u.fin - u.start_date).dt.days
    g = u.groupby("country_name_short").agg(gabinetes=("cabinet_id", "size"), duracion_media_dias=("dias", "mean"),
                                            gabinetes_interinos=("caretaker", "sum")).reset_index()
    return g.rename(columns={"country_name_short": "pais"})


def nep_parlgov():
    e = pd.read_csv(PG / "parlgov_view_election.csv", parse_dates=["election_date"])
    e = e[e.election_type == "parliament"]
    out = []
    for (p, f), d in e.groupby(["country_name_short", "election_date"]):
        v = d.vote_share.dropna() / 100
        s = d.seats.dropna() / d.seats_total.iloc[0]
        out.append((p, f.date(), round(1 / (v ** 2).sum(), 2) if len(v) else None, round(1 / (s ** 2).sum(), 2)))
    return pd.DataFrame(out, columns=["pais", "eleccion", "nep_votos", "nep_escanos"])


def coma(x, d=2):
    return "" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inst = pd.DataFrame(INST, columns=["pais", "sistema_gobierno", "sistema_electoral", "umbral_legal",
                                       "censura_constructiva", "disolucion_parlamento", "fuente_legal"])
    v = pd.read_csv("data/externo/vdem/vdem_v16_subset.csv")
    v = v[v.country_text_id.isin(PAISES)]
    piv = v.pivot_table(index="country_text_id", columns="year", values="v2x_libdem")
    vd = pd.DataFrame({"pais": piv.index, "vdem_libdem_2005": piv[2005.0].values,
                       "vdem_libdem_2015": piv[2015.0].values, "vdem_libdem_2025": piv[2025.0].values})
    gab = duracion_gabinetes()
    nep = nep_parlgov()
    nep = nep[nep.pais.isin(PAISES)]
    nep.to_csv(OUT / "O3_nep_parlgov.csv", index=False)
    ult = nep.sort_values("eleccion").groupby("pais").tail(1)
    t = inst.merge(vd, on="pais").merge(gab, on="pais", how="left").merge(
        ult.rename(columns={"eleccion": "ultima_eleccion_parlgov"}), on="pais", how="left")
    t["duracion_media_gabinete_anios"] = t.duracion_media_dias / 365.25
    t.insert(1, "nombre", t.pais.map(NOMBRE))
    t.set_index("pais").loc[PAISES].reset_index().to_csv(OUT / "O2_largo.csv", index=False)
    vista = t.set_index("pais").loc[PAISES].reset_index()
    for c in ["vdem_libdem_2005", "vdem_libdem_2015", "vdem_libdem_2025", "nep_votos", "nep_escanos", "duracion_media_gabinete_anios"]:
        vista[c] = vista[c].map(coma)
    vista[["pais", "nombre", "sistema_gobierno", "sistema_electoral", "umbral_legal", "censura_constructiva",
           "disolucion_parlamento", "vdem_libdem_2015", "vdem_libdem_2025",
           "duracion_media_gabinete_anios"]].assign(nep_escanos="pendiente (Gallagher, ronda 2)",
                                                     confianza_parlamento="pendiente (WVS 7)").to_csv(OUT / "O1_tabla_principal.csv", index=False)
    v.to_csv(OUT / "O4_vdem_serie.csv", index=False)
    print(vista[["pais", "vdem_libdem_2015", "vdem_libdem_2025", "nep_escanos", "duracion_media_gabinete_anios", "gabinetes"]])


if __name__ == "__main__":
    main()
