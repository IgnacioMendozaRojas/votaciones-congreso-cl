"""Almacenamiento en CSV dentro del repo (versionado por git = historial gratis).

data/
  votaciones.csv              cabecera de cada votación de Sala
  votos/<año>.csv             un registro por diputado por votación
  votaciones_proyecto.csv     artículo y trámite de cada votación de proyecto de ley
  proyectos.csv               ficha de cada boletín votado
  diputados.csv, militancias.csv
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"

KEYS = {
    "votaciones": ["votacion_id"],
    "votaciones_proyecto": ["votacion_id"],
    "proyectos": ["boletin"],
    "diputados": ["diputado_id"],
    "militancias": ["diputado_id", "partido_id", "desde"],
    "autores": ["boletin", "diputado_id"],
    "sesiones": ["sesion_id"],
    "perfiles": ["diputado_id"],
    "senadores": ["clave"],
    "senado_votaciones": ["sen_votacion_id"],
    "senado_votos": ["sen_votacion_id", "clave"],
    "senado_tramitacion": ["boletin"],
    "gastos": ["diputado_id", "anno", "mes", "concepto"],
    "hallazgos": ["clave"],
}


def path(name: str, data: Path = DATA) -> Path:
    return data / f"{name}.csv"


def read(name: str, data: Path = DATA) -> pd.DataFrame:
    p = path(name, data)
    df = pd.read_csv(p) if p.exists() else pd.DataFrame()
    if name in ("votaciones", "votaciones_proyecto") and {"descripcion", "quorum"} <= set(df.columns):
        # Quórum efectivo (la API rotula mal algunas votaciones; ver parse.quorum_corregido).
        from .parse import quorum_corregido
        if "quorum_api" not in df.columns:
            df.insert(df.columns.get_loc("quorum") + 1, "quorum_api", df["quorum"])
        df["quorum"] = [quorum_corregido(d, q) for d, q in zip(df["descripcion"], df["quorum_api"])]
    return df


def upsert(name: str, rows: list[dict] | pd.DataFrame, data: Path = DATA) -> pd.DataFrame:
    new = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    if new.empty:
        return read(name, data)
    old = read(name, data)
    df = pd.concat([old, new], ignore_index=True) if not old.empty else new
    df = df.drop_duplicates(subset=KEYS[name], keep="last")
    if "votacion_id" in df.columns:
        df = df.sort_values("votacion_id")
    data.mkdir(parents=True, exist_ok=True)
    df.to_csv(path(name, data), index=False)
    return df


def votos_ids(data: Path = DATA) -> set[int]:
    ids: set[int] = set()
    for f in (data / "votos").glob("*.csv"):
        ids |= set(pd.read_csv(f, usecols=["votacion_id"])["votacion_id"].unique())
    return ids


def append_votos(rows: list[dict], anno: int, data: Path = DATA) -> None:
    if not rows:
        return
    d = data / "votos"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{anno}.csv"
    new = pd.DataFrame(rows)
    if f.exists():
        new = pd.concat([pd.read_csv(f), new]).drop_duplicates(["votacion_id", "diputado_id"], keep="last")
    new.sort_values(["votacion_id", "diputado_id"]).to_csv(f, index=False)


def read_votos(data: Path = DATA, annos: list[int] | None = None) -> pd.DataFrame:
    files = sorted((data / "votos").glob("*.csv"))
    if annos:
        files = [f for f in files if int(f.stem) in annos]
    if not files:
        return pd.DataFrame(columns=["votacion_id", "diputado_id", "opcion_valor", "opcion"])
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


# --- tablas grandes particionadas por año (asistencia/<año>.csv, etc.) ------------
def append_anual(carpeta: str, rows: list[dict], anno: int, claves: list[str], data: Path = DATA) -> None:
    if not rows:
        return
    d = data / carpeta
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{anno}.csv"
    new = pd.DataFrame(rows)
    if f.exists():
        new = pd.concat([pd.read_csv(f), new]).drop_duplicates(claves, keep="last")
    new.sort_values(claves).to_csv(f, index=False)


def read_anual(carpeta: str, data: Path = DATA) -> pd.DataFrame:
    files = sorted((data / carpeta).glob("*.csv"))
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True) if files else pd.DataFrame()
