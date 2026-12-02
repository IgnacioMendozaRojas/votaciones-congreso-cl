"""Genera un dataset SINTÉTICO (partidos y bloques ficticios) con la misma forma que data/.

Sirve para probar análisis, historias y boletín sin conexión. NO representa a ningún
partido ni persona real; las imágenes generadas con él llevan marca "DATOS DE PRUEBA".
    python tests/demo_data.py /tmp/demo_data
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# partido: (posición latente, tamaño, bloque ficticio)
PARTIDOS = {
    "Partido Azul": (-1.6, 12, "Bloque Uno"), "Partido Celeste": (-1.1, 20, "Bloque Uno"),
    "Partido Cian": (-0.7, 18, "Bloque Uno"), "Partido Verde": (-0.2, 10, "Bloque Dos"),
    "Partido Lima": (0.1, 8, "Bloque Tres"), "Partido Ámbar": (0.5, 22, "Bloque Cuatro"),
    "Partido Naranja": (0.9, 25, "Bloque Cuatro"), "Partido Rojo": (1.3, 28, "Bloque Cinco"),
    "Partido Granate": (1.7, 12, "Bloque Cinco"),
}
TEMAS = ["01", "04", "05", "07", "11", "12", "13", "14", "15", "18"]
SESGO_TEMA = {"05": 0.6, "07": 0.4, "12": -0.5, "13": -0.4, "11": -0.2}  # desplaza el corte por tema


def generar(out: Path, n_vot: int = 400, seed: int = 7) -> None:
    rng = np.random.default_rng(seed)
    out.mkdir(parents=True, exist_ok=True)
    dips, mils, perf, ideal = [], [], [], {}
    did = 1000
    for p, (mu, n, bloque) in PARTIDOS.items():
        alias = "P" + p.split()[-1][:3].upper()
        for _ in range(n):
            did += 1
            ideal[did] = rng.normal(mu, 0.25)
            nac = pd.Timestamp("1960-01-01") + pd.Timedelta(days=int(rng.integers(0, 365 * 38)))
            dips.append({"diputado_id": did, "nombre": f"Diputado Ficticio {did}", "nombre_corto": f"Dip. {did}",
                         "sexo": rng.choice(["Masculino", "Femenino"]), "fecha_nacimiento": nac.date().isoformat()})
            mils.append({"diputado_id": did, "partido_id": alias, "partido": p, "partido_alias": alias,
                         "desde": "2026-03-11", "hasta": "2030-03-10"})
            perf.append({"diputado_id": did, "distrito": int(rng.integers(1, 29)), "region": None,
                         "bancada": f"Bancada {p}", "pacto": bloque, "comunas": None, "partido_web": p})
    pd.DataFrame(dips).to_csv(out / "diputados.csv", index=False)
    pd.DataFrame(mils).to_csv(out / "militancias.csv", index=False)
    pd.DataFrame(perf).to_csv(out / "perfiles.csv", index=False)

    dias = pd.bdate_range("2026-03-17", "2026-12-01")
    dias = dias[dias.dayofweek <= 2]
    # proyectos
    proy, autores = {}, []
    for k in range(140):
        bol = f"{17000 + k}-{rng.choice(TEMAS)}"
        ing = pd.Timestamp("2026-03-15") - pd.Timedelta(days=int(rng.gamma(2, 150)))
        mensaje = rng.random() < 0.3
        proy[bol] = {"boletin": bol, "nombre": f"Proyecto ficticio {bol}", "fecha_ingreso": ing.date().isoformat(),
                     "tipo_iniciativa": "Mensaje" if mensaje else "Moción",
                     "fecha_publicacion": None, "n_autores": 0}
        if not mensaje:
            firmantes = rng.choice(list(ideal), size=int(rng.integers(1, 10)), replace=False)
            autores += [{"boletin": bol, "diputado_id": int(f), "orden": i} for i, f in enumerate(firmantes)]
    bols = list(proy)
    vot_rows, voto_rows = [], []
    for i in range(n_vot):
        vid = 90000 + i
        fecha = pd.Timestamp(rng.choice(dias)) + pd.Timedelta(hours=int(rng.integers(11, 21)), minutes=int(rng.integers(0, 60)))
        bol = bols[int(rng.integers(0, len(bols)))]
        tema = bol.split("-")[1]
        consenso = rng.random() < 0.45
        corte = rng.normal(SESGO_TEMA.get(tema, 0), 0.7)
        lado = rng.choice([-1, 1])
        conteo = {"Si": 0, "No": 0, "Abstencion": 0}
        for d, x in ideal.items():
            if rng.random() < 0.07 + 0.08 * (d % 7 == 0):
                op, val = "No vota", 4
            elif consenso:
                op = "Si" if rng.random() < 0.97 else str(rng.choice(["No", "Abstencion"]))
                val = {"Si": 1, "No": 0, "Abstencion": 2}[op]
            else:
                pr = 1 / (1 + np.exp(-3 * lado * (x - corte)))
                op = "Abstencion" if rng.random() < 0.04 else ("Si" if rng.random() < pr else "No")
                val = {"Si": 1, "No": 0, "Abstencion": 2}[op]
            if op in conteo:
                conteo[op] += 1
            voto_rows.append({"votacion_id": vid, "diputado_id": d, "opcion_valor": val, "opcion": op})
        quorum = "Quórum Simple" if rng.random() < 0.85 else "Ley Orgánica Constitucional"
        vot_rows.append({"votacion_id": vid, "fecha": fecha.isoformat(), "descripcion": f"Boletín N° {bol}",
                         "boletin": bol, "total_si": conteo["Si"], "total_no": conteo["No"],
                         "total_abstencion": conteo["Abstencion"], "total_dispensado": 0, "quorum": quorum,
                         "resultado": "Aprobado" if conteo["Si"] > conteo["No"] else "Rechazado",
                         "tipo": "Proyecto de Ley"})
    votos_df = pd.DataFrame(voto_rows)
    vot_df = pd.DataFrame(vot_rows)
    (out / "votos").mkdir(exist_ok=True)
    vot_df.to_csv(out / "votaciones.csv", index=False)
    votos_df.to_csv(out / "votos" / "2026.csv", index=False)
    # algunos proyectos se publican
    ult = vot_df.groupby("boletin")["fecha"].max()
    for b, f in ult.items():
        if rng.random() < 0.3:
            proy[b]["fecha_publicacion"] = (pd.Timestamp(f) + pd.Timedelta(days=int(rng.integers(20, 120)))).date().isoformat()
    pd.DataFrame(proy.values()).to_csv(out / "proyectos.csv", index=False)
    pd.DataFrame(autores).to_csv(out / "autores.csv", index=False)

    # sesiones y asistencia
    ses, asis = [], []
    for k, dia in enumerate(dias):
        sid = 4700 + k
        ses.append({"sesion_id": sid, "numero": k + 1, "inicio": (dia + pd.Timedelta(hours=10)).isoformat(),
                    "termino": (dia + pd.Timedelta(hours=14)).isoformat(), "tipo": "Ordinaria", "estado": "Celebrada"})
        for d in ideal:
            falta = rng.random() < (0.05 + 0.1 * (d % 11 == 0))
            just = (rng.choice(["Licencia médica (Art. 42)", "Gestión encomendada por la Corporación (Art. 42)"])
                    if falta and rng.random() < 0.6 else None)
            asis.append({"sesion_id": sid, "diputado_id": d, "asiste": not falta, "justificacion": just,
                         "rebaja_asistencia": None if just is None else True})
    pd.DataFrame(ses).to_csv(out / "sesiones.csv", index=False)
    (out / "asistencia").mkdir(exist_ok=True)
    pd.DataFrame(asis).to_csv(out / "asistencia" / "2026.csv", index=False)

    # gastos operacionales
    conceptos = ["Traslación", "Arriendo oficina", "Difusión", "Telefonía", "Alojamiento y alimentación"]
    gastos = [{"diputado_id": d, "anno": 2026, "mes": m, "concepto": c,
               "monto": float(max(0, rng.normal(1_200_000 if c != "Arriendo oficina" else 900_000, 400_000)))}
              for d in ideal for m in range(3, 10) for c in conceptos]
    pd.DataFrame(gastos).to_csv(out / "gastos.csv", index=False)


if __name__ == "__main__":
    generar(Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/demo_data"))
