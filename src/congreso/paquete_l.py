"""Paquete L · Umbral electoral (simulación con resultados oficiales TRICEL de diputados 2021 y 2025).

Uso: PYTHONPATH=src python -m congreso.paquete_l
"""
import re
from pathlib import Path
import pandas as pd

RAW = Path("data/externo/raw/L")
OUT = Path("archivo/contenido/2026-12-paquetes/L_umbral")
ARCH = {2021: "tricel_diputados_2021_distrito_{:02d}.xlsx", 2025: "Distrito-{:02d}.xlsx"}
UMBRALES = [0.0, -1.0, 3.0, 4.0, 5.0]  # 0 = resultado real; -1 = algoritmo sin umbral (base de comparación)
N_EXCEPCION = 4  # supuesto: el partido conserva sus escaños si eligió al menos 4 diputados en el resultado real
# Bloques 2025 (orden fijo de Cívico) según la lista con la que se presentó cada partido.
BLOQUE_2025 = [("CAMBIO POR CHILE", "Cambio por Chile"), ("CHILE GRANDE Y UNIDO", "Chile Grande y Unido"),
               ("PARTIDO DE LA GENTE", "Partido de la Gente"), ("UNIDAD POR CHILE", "Unidad por Chile"),
               ("VERDES, REGIONALISTAS Y HUMANISTAS", "Verdes, Regionalistas y Humanistas")]
ORDEN_BLOQUES = [b for _, b in BLOQUE_2025] + ["Otros/Sin bloque"]


def leer(anio, d):
    x = pd.read_excel(RAW / ARCH[anio].format(d), "CANDIDATOS", header=None)
    filas, lista = [], None
    for _, r in x.iloc[6:].iterrows():
        nombre, partido, votos = r.get(2), r.get(3), r.get(4)
        if isinstance(nombre, str) and nombre.strip().upper().startswith("TOTAL"):
            continue
        if isinstance(nombre, str) and pd.isna(partido) and (pd.isna(votos) or votos == 0):
            lista = re.sub(r"^[A-Z]{1,2}\.\s*", "", nombre.strip())
            continue
        if isinstance(nombre, str) and isinstance(partido, str) and pd.notna(votos):
            filas.append((anio, d, lista, nombre.strip(), partido.strip(), int(votos)))
    e = pd.read_excel(RAW / ARCH[anio].format(d), "ELECTOS", header=None)
    electos = {str(v).strip() for v in e.iloc[7:, 2].dropna()}
    t = pd.DataFrame(filas, columns=["anio", "distrito", "lista", "candidato", "partido_raw", "votos"])
    t["electo_real"] = t.candidato.isin(electos)
    t["escanos_distrito"] = len(electos)
    return t


def partido(p):
    """«INDEPENDIENTE X» cuenta para el partido X (cupo del partido); «INDEPENDIENTE» solo queda como independiente de la lista."""
    p = re.sub(r"\s+", " ", p.upper())
    p = re.sub(r"^INDEPENDIENTE(S)?\s+(?=\S)", "", p) if p not in ("INDEPENDIENTE", "INDEPENDIENTES") else p
    return p


def dhondt(votos: dict, n: int) -> dict:
    cocientes = sorted(((v / k, nombre) for nombre, v in votos.items() for k in range(1, n + 1) if v > 0), reverse=True)[:n]
    out = {k: 0 for k in votos}
    for _, nombre in cocientes:
        out[nombre] += 1
    return out


def asignar(df, excluidos):
    """Escaños por partido: D'Hondt entre listas por distrito y luego entre partidos dentro de la lista.
    Los votos de partidos excluidos se descartan (no se transfieren)."""
    res = []
    for (a, d), g in df.groupby(["anio", "distrito"]):
        g = g[~g.partido.isin(excluidos)]
        n = int(g.escanos_distrito.iloc[0])
        por_lista = dhondt(g.groupby("lista").votos.sum().to_dict(), n)
        for lista, s in por_lista.items():
            if s:
                gp = g[g.lista == lista]
                for p, sp in dhondt(gp.groupby("partido").votos.sum().to_dict(), s).items():
                    if sp:
                        res.append((a, d, lista, p, sp))
    return pd.DataFrame(res, columns=["anio", "distrito", "lista", "partido", "escanos"])


def nep(s):
    s = s[s > 0] / s[s > 0].sum()
    return 1 / (s ** 2).sum()


def bloque(lista):
    for k, b in BLOQUE_2025:
        if k in str(lista).upper():
            return b
    return "Otros/Sin bloque"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.concat([leer(a, d) for a in ARCH for d in range(1, 29)])
    df["partido"] = df.partido_raw.map(partido)
    df.to_csv(OUT / "L5_candidatos.csv", index=False)
    escenarios, validacion, resumen = [], [], []
    for a, g in df.groupby("anio"):
        nac = g.groupby("partido").votos.sum()
        pct = nac / nac.sum() * 100
        real = g[g.electo_real].groupby("partido").size().reindex(nac.index, fill_value=0)
        base = asignar(g, set()).groupby("partido").escanos.sum().reindex(nac.index, fill_value=0)
        lista_pct = g.groupby("lista").votos.sum() / nac.sum() * 100
        validacion.append((a, int(real.sum()), int(base.sum()), int((real - base).abs().sum())))
        lista_de = g.groupby("partido").lista.agg(lambda s: s.value_counts().index[0])
        for u in UMBRALES:
            for exc in (False, True):
                if u == 0 and exc:
                    continue
                if u == -1 and exc:
                    continue
                excl = {p for p in nac.index if pct[p] < u and not p.startswith("INDEPENDIENTE")
                        and not (exc and real[p] >= N_EXCEPCION)}
                sim = (real if u == 0 else asignar(g, excl).groupby("partido").escanos.sum().reindex(nac.index, fill_value=0))
                nombre = ("real" if u == 0 else "sin umbral (algoritmo)" if u == -1
                          else f"{u:g}%" + (f" (excepción ≥{N_EXCEPCION} electos)" if exc else ""))
                for p in nac.index:
                    escenarios.append((a, nombre, p, lista_de[p], bloque(lista_de[p]) if a == 2025 else "",
                                       int(nac[p]), round(pct[p], 2), int(real[p]), int(sim[p]), p in excl))
                resumen.append((a, nombre, len(excl), int((sim > 0).sum()), round(nep(nac.drop(list(excl))), 2), round(nep(sim), 2)))
        for u in UMBRALES[2:]:  # variante: el umbral se aplica a la lista (pacto), no al partido
            excl = {p for p in nac.index if lista_pct[lista_de[p]] < u}
            sim = asignar(g, excl).groupby("partido").escanos.sum().reindex(nac.index, fill_value=0)
            nombre = f"{u:g}% por lista"
            for p in nac.index:
                escenarios.append((a, nombre, p, lista_de[p], bloque(lista_de[p]) if a == 2025 else "",
                                   int(nac[p]), round(pct[p], 2), int(real[p]), int(sim[p]), p in excl))
            resumen.append((a, nombre, len(excl), int((sim > 0).sum()), round(nep(nac.drop(list(excl))), 2), round(nep(sim), 2)))
    e = pd.DataFrame(escenarios, columns=["anio", "escenario", "partido", "lista", "bloque_2025", "votos", "pct_votos",
                                          "escanos_reales", "escanos_simulados", "excluido"])
    e.to_csv(OUT / "L2_escenarios_por_partido.csv", index=False)
    r = pd.DataFrame(resumen, columns=["anio", "escenario", "partidos_excluidos", "partidos_con_escanos", "nep_votos", "nep_escanos"])
    # NEP en escaños reales (no simulados) para la fila base
    for a, g in df.groupby("anio"):
        r.loc[(r.anio == a) & (r.escenario == "real"), "nep_escanos"] = round(nep(g[g.electo_real].groupby("partido").size()), 2)
    pd.DataFrame(validacion, columns=["anio", "escanos_reales", "escanos_algoritmo_sin_umbral", "diferencias_partido"]).to_csv(
        OUT / "L4_validacion.csv", index=False)
    b = e[e.anio == 2025].groupby(["escenario", "bloque_2025"]).agg(escanos=("escanos_simulados", "sum")).reset_index()
    b = b.pivot(index="bloque_2025", columns="escenario", values="escanos").reindex(ORDEN_BLOQUES).fillna(0).astype(int)
    b.to_csv(OUT / "L3_bloques_2025.csv")
    v = r.copy()
    for c in ["nep_votos", "nep_escanos"]:
        v[c] = v[c].map(lambda x: f"{x:.2f}".replace(".", ","))
    v.to_csv(OUT / "L1_tabla_principal.csv", index=False)
    print(v.to_string()); print(b.to_string())
    print(pd.read_csv(OUT / "L4_validacion.csv").to_string())


if __name__ == "__main__":
    main()
