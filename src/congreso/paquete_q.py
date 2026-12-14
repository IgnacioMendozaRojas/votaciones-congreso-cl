"""Paquete Q · Confianza en instituciones (Encuesta CEP).

Lee la base consolidada CEP 1994-2026 por partes (el CSV descomprimido pesa ~470 MB) y calcula,
por encuesta, el % ponderado que responde «mucha» o «bastante» confianza en el Congreso,
los partidos políticos, el Gobierno y los tribunales de justicia (preguntas confianza_6_k/j/i/d).
Uso: PYTHONPATH=src python -m congreso.paquete_q
"""
import zipfile
from pathlib import Path
import pandas as pd

ZIP = Path("data/externo/raw/Q/cep_base_consolidada_1994_2026.csv.zip")
CSV = "base_consolidada_1994_2026_09092026.csv"
OUT = Path("archivo/contenido/2026-12-paquetes/Q_confianza")
V = {"confianza_6_k": "congreso", "confianza_6_j": "partidos", "confianza_6_i": "gobierno", "confianza_6_d": "tribunales"}
# Hitos del régimen de voto (Servel): inscripción voluntaria y voto obligatorio hasta 2009;
# inscripción automática y voto voluntario desde 2012 (Ley 20.568); voto obligatorio desde 2022 (reforma constitucional, Ley 21.524).
HITOS = [("2012-01", "Ley 20.568: inscripción automática y voto voluntario"),
         ("2022-09", "Plebiscito constitucional de salida, con voto obligatorio"),
         ("2023-01", "Reforma constitucional que restablece el voto obligatorio (Ley 21.524; verificar número y fecha)")]


def subconjunto():
    use = ["encuesta", "encuesta_a", "encuesta_m", "pond", *V]
    with zipfile.ZipFile(ZIP) as z:
        partes = [ch for ch in pd.read_csv(z.open(CSV), usecols=use, chunksize=10000, dtype=str)]
    d = pd.concat(partes)
    for c in ["pond", *V]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = subconjunto()
    filas = []
    for (e, a, m), g in d.groupby(["encuesta", "encuesta_a", "encuesta_m"]):
        r = {"encuesta": e, "anio": int(a), "mes": int(m)}
        for v, n in V.items():
            x = g[g[v].notna()]
            if len(x):
                r[f"{n}_mucha_bastante_pct"] = round(100 * x.pond[x[v].isin([1, 2])].sum() / x.pond.sum(), 1)
                r[f"{n}_n"] = len(x)
        filas.append(r)
    t = pd.DataFrame(filas).sort_values(["anio", "mes"])
    t = t.dropna(how="all", subset=[c for c in t.columns if c.endswith("_pct")])
    t.to_csv(OUT / "Q2_cep_confianza_largo.csv", index=False)
    v = t[["anio", "mes"] + [c for c in t.columns if c.endswith("_pct")]].copy()
    for c in v.columns[2:]:
        v[c] = v[c].map(lambda x: "" if pd.isna(x) else f"{x:.1f}".replace(".", ","))
    v.to_csv(OUT / "Q1_tabla_principal.csv", index=False)
    pd.DataFrame(HITOS, columns=["fecha", "hito"]).to_csv(OUT / "Q3_hitos_voto.csv", index=False)
    print(v.to_string())


if __name__ == "__main__":
    main()
