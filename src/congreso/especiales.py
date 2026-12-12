"""Paquetes especiales de diciembre 2026 (A: Ley 21.850 · B: reajuste · C: escaños · D: 9 meses).

    PYTHONPATH=src python -m congreso.especiales

Todo sale de los datos del repo; los hechos que no están en la API (vigencias, % del reajuste)
van en FUENTES_MANUALES con su enlace oficial o de prensa, y se citan por fila.
"""
from __future__ import annotations

import pandas as pd
import yaml

from . import analysis as A
from . import store

OUT = store.DATA.parent / "archivo" / "contenido" / "2026-12-especiales"
DESDE = pd.Timestamp("2026-03-11")
P1_COLS = ["a_favor", "en_contra", "abstencion", "ausente_o_no_voto", "total", "posicion"]


def _cfg(n):
    return yaml.safe_load(open(store.DATA.parent / "config" / n))


def conteo(df: pd.DataFrame, vid: int, grupo: str) -> pd.DataFrame:
    v = df[df["votacion_id"] == vid]
    t = A.posicion_grupo(v, grupo).rename(columns={"Si": "a_favor", "No": "en_contra", "Abstencion": "abstencion",
                                                   "No vota": "ausente_o_no_voto"})
    t["total"] = t[["a_favor", "en_contra", "abstencion", "ausente_o_no_voto"]].sum(axis=1)
    return t


def orden_bloque(df, col):
    orden = {b: i for i, b in enumerate(A.bloques_orden())}
    return df.assign(_o=df[col].map(orden).fillna(99)).sort_values(["_o", df.columns[0]]).drop(columns="_o")


def base():
    vot = store.read("votaciones"); vot["fecha"] = pd.to_datetime(vot["fecha"])
    vp = store.read("votaciones_proyecto")
    proy = store.read("proyectos")
    leyes = pd.read_csv(store.DATA / "historico" / "leyes.csv")
    return vot, vp, proy, leyes


def paquete_a(df, vot, vp, leyes):
    b = "18216-05"
    v = vot[vot["boletin"] == b].merge(vp[["votacion_id", "articulo", "tipo_votacion_proyecto", "tramite_constitucional"]],
                                       on="votacion_id", how="left")
    v["margen"] = (v["total_si"] - v["total_no"]).abs()
    d = OUT / "A_ley_21850"; d.mkdir(parents=True, exist_ok=True)
    v.sort_values("fecha").to_csv(d / "A2_votaciones_sala.csv", index=False)
    etapas = (v.groupby(["tramite_constitucional", "tipo_votacion_proyecto"])
                .agg(votaciones=("votacion_id", "size"), aprobadas=("resultado", lambda s: (s == "Aprobado").sum()),
                     rechazadas=("resultado", lambda s: (s == "Rechazado").sum()),
                     desde=("fecha", "min"), hasta=("fecha", "max")).reset_index())
    etapas.to_csv(d / "A2_votaciones_por_etapa.csv", index=False)
    aj = v.sort_values(["margen", "fecha"]).head(5)[["votacion_id", "fecha", "tramite_constitucional", "tipo_votacion_proyecto",
                                                      "articulo", "total_si", "total_no", "total_abstencion", "quorum", "resultado", "margen"]]
    aj.to_csv(d / "A2_mas_ajustadas.csv", index=False)
    gen = v[(v["tipo_votacion_proyecto"] == "General") & v["articulo"].isna()].sort_values("fecha")
    vid = int(gen.iloc[0]["votacion_id"])
    pp = conteo(df, vid, "partido")
    pp = pp[pp["partido"] != "Sin dato"]
    pp["bloque"] = pp["partido"].map(df.groupby("partido")["bloque"].agg(lambda x: x.mode().iat[0] if len(x.mode()) else None))
    orden_bloque(pp[["partido", "bloque"] + P1_COLS], "bloque").to_csv(d / "A3_P1_votacion_por_partido.csv", index=False)
    bb = _cfg("partidos.yaml").get("bancada_bloque") or {}
    pb = conteo(df, vid, "bancada")
    pb["bloque_de_la_bancada"] = pb["bancada"].map(bb).fillna("Bancada mixta o por definir")
    orden_bloque(pb[["bancada", "bloque_de_la_bancada"] + P1_COLS], "bloque_de_la_bancada").to_csv(d / "A3_votacion_por_bancada.csv", index=False)
    pk = conteo(df, vid, "bloque")
    orden_bloque(pk[["bloque"] + P1_COLS], "bloque").to_csv(d / "A3_votacion_por_bloque.csv", index=False)
    ley = leyes[leyes["boletin"] == b].iloc[0]
    return {"vid_general": vid, "gen": gen.iloc[0], "v": v, "etapas": etapas, "aj": aj, "ley": ley,
            "pk": pk, "dias": (pd.Timestamp(ley["fecha_publicacion"]) - pd.Timestamp(ley["fecha_ingreso_senado"])).days}


def paquete_c():
    p = A.parlamentarios()
    ter = _cfg("territorio.yaml")
    t = (p.groupby(["distrito", "region"]).size().rename("escanos").reset_index()
           .assign(distrito=lambda x: x["distrito"].astype(int)).sort_values("distrito"))
    t["comunas"] = t["distrito"].map(lambda k: ", ".join(ter["distrito_comunas"][k]))
    t["electores_habilitados"] = "[FALTA DATO]"
    t["electores_por_escano"] = "[FALTA DATO]"
    d = OUT / "C_escanos"; d.mkdir(parents=True, exist_ok=True)
    t.to_csv(d / "C1_escanos_por_distrito.csv", index=False)
    r = t.groupby("region")["escanos"].sum().reset_index().sort_values("escanos", ascending=False)
    r.to_csv(d / "C1_escanos_por_region.csv", index=False)
    autores = {"18467-06": [1061, 1105, 1180, 1153, 1175, 1209, 1206], "18388-06": [1061, 1114, 1209, 1206]}
    filas = []
    for b, ids in autores.items():
        x = p[p["diputado_id"].isin(ids)]
        filas += [{"boletin": b, "partido": pa, "bloque": bl, "autores": n}
                  for (pa, bl), n in x.groupby(["partido", "bloque"], dropna=False).size().items()]
    au = orden_bloque(pd.DataFrame(filas), "bloque")
    au.to_csv(d / "C3_autores_por_partido.csv", index=False)
    return t, r, au


def paquete_d(vot, vp, proy, leyes):
    v = vot[vot["fecha"] >= DESDE].copy()
    v = v.merge(proy[["boletin", "nombre", "tipo_iniciativa"]], on="boletin", how="left")
    d = OUT / "D_9_meses"; d.mkdir(parents=True, exist_ok=True)
    top = (v.dropna(subset=["boletin"]).groupby(["boletin", "nombre", "tipo_iniciativa"])
             .agg(votaciones=("votacion_id", "size"), aprobadas=("resultado", lambda s: (s == "Aprobado").sum()),
                  rechazadas=("resultado", lambda s: (s == "Rechazado").sum()), primera=("fecha", "min"), ultima=("fecha", "max"))
             .reset_index().sort_values(["votaciones", "boletin"], ascending=[False, True]).head(5))
    top.to_csv(d / "D1_top5_proyectos_mas_votados.csv", index=False)
    lp = leyes.copy(); lp["fecha_publicacion"] = pd.to_datetime(lp["fecha_publicacion"])
    lw = lp[(lp["tipo_norma"] == "Ley") & (lp["fecha_publicacion"] >= DESDE) & lp["boletin"].isin(v["boletin"])]
    lw = lw.merge(proy[["boletin", "nombre"]], on="boletin", how="left").sort_values("fecha_publicacion")
    lw[["boletin", "numero_ley", "nombre", "iniciativa", "fecha_ingreso_senado", "fecha_publicacion"]].to_csv(d / "D2_leyes_publicadas.csv", index=False)
    pl = v[(v["tipo"] == "Proyecto de Ley")].copy()
    pl["margen"] = (pl["total_si"] - pl["total_no"]).abs()
    pl = pl[(pl["total_si"] + pl["total_no"]) > 0]
    # Con margen 0 (empate) hay más de 5 votaciones: se listan todas las de margen mínimo, sin elegir
    corte = max(pl.sort_values("margen")["margen"].iloc[min(4, len(pl) - 1)], 0)
    aj = pl[pl["margen"] <= corte].sort_values(["margen", "fecha"])[["votacion_id", "fecha", "boletin", "nombre", "total_si", "total_no",
                                                       "total_abstencion", "quorum", "resultado", "margen"]]
    aj.to_csv(d / "D4_votaciones_mas_ajustadas.csv", index=False)
    mm = lw["iniciativa"].value_counts().rename_axis("iniciativa").reset_index(name="leyes")
    mm["pct"] = (100 * mm["leyes"] / mm["leyes"].sum()).round(1)
    mm.to_csv(d / "D5_mensajes_vs_mociones_leyes.csv", index=False)
    return v, top, lw, aj, mm


def paquete_b(df, vot, vp):
    """Reajuste 2026 (boletín 18940-05). Si ya hay votaciones en Sala, deja listo el P1 de la
    votación en general; si no, deja la ficha y el aviso. Correr de nuevo tras la votación."""
    b = "18940-05"
    d = OUT / "B_reajuste"; d.mkdir(parents=True, exist_ok=True)
    v = vot[vot["boletin"] == b].merge(vp[["votacion_id", "articulo", "tipo_votacion_proyecto", "tramite_constitucional"]],
                                       on="votacion_id", how="left").sort_values("fecha")
    v.to_csv(d / "B3_votaciones_sala.csv", index=False)
    if v.empty:
        (d / "B3_LEEME.txt").write_text("Sin votaciones en Sala al " + str(vot["fecha"].max().date()) +
                                        ". Correr `python -m congreso.especiales` después de la votación.\n")
        return v, None
    gen = v[v["tipo_votacion_proyecto"].eq("General")]
    vid = int((gen if len(gen) else v).iloc[0]["votacion_id"])
    pp = conteo(df, vid, "partido")
    pp = pp[pp["partido"] != "Sin dato"]
    pp["bloque"] = pp["partido"].map(df.groupby("partido")["bloque"].agg(lambda x: x.mode().iat[0] if len(x.mode()) else None))
    out = orden_bloque(pp[["partido", "bloque"] + P1_COLS], "bloque")
    out.to_csv(d / "B3_P1_votacion_por_partido.csv", index=False)
    return v, out


def main():
    vot, vp, proy, leyes = base()
    df = A.cargar()
    a = paquete_a(df, vot, vp, leyes)
    paquete_b(df, vot, vp)
    c = paquete_c()
    dd = paquete_d(vot, vp, proy, leyes)
    return a, c, dd


if __name__ == "__main__":
    main()
