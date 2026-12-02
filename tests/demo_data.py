"""Genera un dataset SINTÉTICO (partidos ficticios) con la misma forma que data/.

Sirve para probar análisis e historias sin conexión. No representa a ningún partido real.
    python tests/demo_data.py /tmp/demo_data
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

PARTIDOS = {"PA": -1.6, "PB": -1.1, "PC": -0.7, "PD": -0.2, "PE": 0.1,
            "PF": 0.5, "PG": 0.9, "PH": 1.3, "PI": 1.7}
TAM = {"PA": 12, "PB": 20, "PC": 18, "PD": 10, "PE": 8, "PF": 22, "PG": 25, "PH": 28, "PI": 12}


def generar(out: Path, n_vot: int = 400, seed: int = 7) -> None:
    rng = np.random.default_rng(seed)
    out.mkdir(parents=True, exist_ok=True)
    (out / "votos").mkdir(exist_ok=True)
    dips, mils, ideal = [], [], {}
    did = 1000
    for p, mu in PARTIDOS.items():
        for _ in range(TAM[p]):
            did += 1
            ideal[did] = rng.normal(mu, 0.25)
            dips.append({"diputado_id": did, "nombre": f"Diputado {did}", "nombre_corto": f"Dip. {did}"})
            mils.append({"diputado_id": did, "partido_id": p, "partido": f"Partido {p}",
                         "partido_alias": p, "desde": "2026-03-11", "hasta": "2030-03-10"})
    pd.DataFrame(dips).to_csv(out / "diputados.csv", index=False)
    pd.DataFrame(mils).to_csv(out / "militancias.csv", index=False)

    dias = pd.bdate_range("2026-03-17", "2026-12-01")
    dias = dias[dias.dayofweek <= 2]  # la Sala suele votar lun-mié
    vot_rows, voto_rows, proy = [], [], {}
    for i in range(n_vot):
        vid = 90000 + i
        fecha = pd.Timestamp(rng.choice(dias)) + pd.Timedelta(hours=int(rng.integers(11, 21)),
                                                               minutes=int(rng.integers(0, 60)))
        bol = f"{17000 + int(rng.integers(0, 120))}-{int(rng.integers(1, 30)):02d}"
        proy.setdefault(bol, fecha - pd.Timedelta(days=int(rng.gamma(2, 180))))
        consenso = rng.random() < 0.45  # muchas votaciones son casi unánimes
        corte = rng.normal(0, 0.8)
        lado = rng.choice([-1, 1])
        conteo = {"Si": 0, "No": 0, "Abstencion": 0}
        for d, x in ideal.items():
            if rng.random() < 0.08:
                op, val = "No vota", 4
            elif consenso:
                op = "Si" if rng.random() < 0.97 else rng.choice(["No", "Abstencion"])
                val = {"Si": 1, "No": 0, "Abstencion": 2}[op]
            else:
                pr = 1 / (1 + np.exp(-3 * lado * (x - corte)))
                r = rng.random()
                op = "Abstencion" if r < 0.04 else ("Si" if rng.random() < pr else "No")
                val = {"Si": 1, "No": 0, "Abstencion": 2}[op]
            if op in conteo:
                conteo[op] += 1
            voto_rows.append({"votacion_id": vid, "diputado_id": d, "opcion_valor": val, "opcion": op})
        vot_rows.append({"votacion_id": vid, "fecha": fecha.isoformat(), "descripcion": f"Boletín N° {bol}",
                         "boletin": bol, "total_si": conteo["Si"], "total_no": conteo["No"],
                         "total_abstencion": conteo["Abstencion"], "total_dispensado": 0,
                         "quorum": "Quórum Simple",
                         "resultado": "Aprobado" if conteo["Si"] > conteo["No"] else "Rechazado",
                         "tipo": "Proyecto de Ley"})
    pd.DataFrame(vot_rows).to_csv(out / "votaciones.csv", index=False)
    pd.DataFrame(voto_rows).to_csv(out / "votos" / "2026.csv", index=False)
    pd.DataFrame([{"boletin": b, "nombre": f"Proyecto ficticio {b}", "fecha_ingreso": f.date().isoformat(),
                   "tipo_iniciativa": "Moción" if k % 3 else "Mensaje", "fecha_publicacion": None}
                  for k, (b, f) in enumerate(proy.items())]).to_csv(out / "proyectos.csv", index=False)


if __name__ == "__main__":
    generar(Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/demo_data"))
