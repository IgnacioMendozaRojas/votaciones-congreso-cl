"""Lectores de archivos de data/externo/raw (Banco Mundial, FMI, Freedom House, V-Dem)."""
import json
import re
from pathlib import Path
import pandas as pd

RAW = Path("data/externo/raw")


def wb(paquete: str, indicador: str) -> pd.DataFrame:
    """Serie del Banco Mundial (API v2 JSON) en formato largo: pais, anio, valor."""
    d = json.loads((RAW / paquete / f"wb_{indicador}.json").read_text())
    filas = [(r["countryiso3code"], int(r["date"]), r["value"]) for r in d[1] if r["value"] is not None]
    return pd.DataFrame(filas, columns=["pais", "anio", "valor"])


def imf(paquete: str, indicador: str, hasta: int = 2025) -> pd.DataFrame:
    """Serie del FMI DataMapper. Se corta en `hasta` para excluir proyecciones."""
    d = json.loads((RAW / paquete / f"imf_{indicador}.json").read_text())["values"][indicador]
    filas = [(p, int(a), v) for p, s in d.items() for a, v in s.items() if v is not None and int(a) <= hasta]
    return pd.DataFrame(filas, columns=["pais", "anio", "valor"])


def freedom_house() -> pd.DataFrame:
    """Freedom House 1973-2024 (edición 2025): pais (nombre), anio revisado, PR, CL, estado."""
    d = pd.read_excel(RAW / "P" / "fh_ratings_1973_2024.xlsx", sheet_name="Country Ratings, Statuses ", header=None)
    anios = d.iloc[1].ffill()
    filas = []
    for i in range(3, len(d)):
        nombre = d.iat[i, 0]
        for j in range(1, d.shape[1], 3):
            a = re.findall(r"\d{4}", str(anios.iat[j]))
            if not a:
                continue
            filas.append((nombre, int(a[-1]), d.iat[i, j], d.iat[i, j + 1], d.iat[i, j + 2]))
    return pd.DataFrame(filas, columns=["nombre", "anio", "pr", "cl", "estado"])


def vdem() -> pd.DataFrame:
    return pd.read_csv("data/externo/vdem/vdem_v16_subset.csv").rename(
        columns={"country_text_id": "pais", "year": "anio"}).astype({"anio": int})
