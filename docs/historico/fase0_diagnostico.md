# Análisis histórico · Fase 0: diagnóstico

Fecha: 2026-12-04. Fuente: API de datos abiertos de la Cámara
(`opendata.camara.cl`, `WSLegislativo.asmx`). Consultas hechas año por año, del 2002 al 2026.

## 1. ¿Hasta dónde llega la API?

**Cubre todos los años desde 2002**, tanto el listado anual (`retornarVotacionesXAnno`) como el
detalle de cómo votó cada diputado (`retornarVotacionDetalle`). No hace falta el dataset de
Fábrega (2025) como fuente principal; queda como contraste para validar conteos.

| Año | Votaciones | Con boletín | `Resultado` de la API usable | Diputados en el detalle (muestra) |
|---|---|---|---|---|
| 2002 | 454 | 329 | **No** (solo "Unánime"/"Sin resultado") | 116 |
| 2003 | 706 | 567 | **No** (ídem) | 112 |
| 2004 | 719 | 581 | Parcial (261 "Unánime", 52 "Sin resultado") | 110 |
| 2005 | 569 | 462 | Sí | 108 |
| 2006 | 731 | 495 | Sí | 117 |
| 2007 | 803 | 486 | Sí | 117 |
| 2008 | 830 | 615 | Sí | 116 |
| 2009 | 638 | 442 | Sí | 110 |
| 2010 | 963 | 667 | Sí (49 "Sin quórum") | 118 |
| 2011 | 1.109 | 663 | Sí (105 "Sin quórum") | 116 |
| 2012 | 1.170 | 801 | Sí (111 "Sin quórum") | 117 |
| 2013 | 1.198 | 939 | Sí (89 "Sin quórum") | 114 |
| 2014 | 858 | 613 | Sí | 120 |
| 2015 | 1.158 | 872 | Sí | 118 |
| 2016 | 1.294 | 943 | Sí | 115 |
| 2017 | 1.051 | 756 | Sí | 116 |
| 2018 | 1.178 | 765 | Sí | 155 |
| 2019 | 1.358 | 868 | Sí | 152 |
| 2020 | 1.543 | 1.073 | Sí | 155 |
| 2021 | 1.268 | 846 | Sí | 148 |
| 2022 | 1.315 | 791 | Sí | 152 |
| 2023 | 1.853 | 1.138 | Sí | 148 |
| 2024 | 1.844 | 1.284 | Sí | 151 |
| 2025 | 1.340 | 819 | Sí | 148 |
| 2026 | 1.902 | 1.373 | Sí | 155 |

Total 2002–2025: **25.950 votaciones** (más las 1.902 de 2026).

## 2. Lo que hay que tratar antes de comparar

1. **`Resultado` no sirve en 2002–2004.** Marca "Unánime" votaciones como 53–44. Para todos los
   años, el resultado se **recalcula** desde los totales y el quórum, y el de la API queda solo
   como columna de control. La regla de 2026 (quórum simple: aprobado si Sí > No + Abst., 99,8 %)
   se verifica año por año en la fase 1.
2. **"Sin quórum" (2010–2013).** Es un resultado propio (no hubo asistencia suficiente), no un
   rechazo. Se cuenta aparte.
3. **Tipos que cambian de nombre.** "Proyecto de Acuerdo" pasa a ser "Proyecto de Resolución"
   desde 2014. Se agrupan en una sola categoría ("Resolución/acuerdo").
4. **Quórums con distintos rótulos.** "2/3" y "Reforma Constitucional 2/3", "3/5" y "Reforma
   Constitucional 3/5", "4/7" desde 2023. Se normalizan a: simple, calificado, orgánico
   constitucional, reforma constitucional y otro especial.
5. **El detalle de los primeros años trae solo a quienes votaron** (en la muestra de 2002, 116
   registros = Sí + No). Por eso la participación se calcula contra los **diputados en ejercicio**
   y no contra las filas del detalle, como ya dice el brief.
6. **Enero a marzo de cada año de cambio de periodo** pertenece al periodo anterior. Se asigna
   el periodo por fecha (corte el 11 de marzo), no por año.

## 3. Arreglos de la auditoría

**(a) `fecha_publicacion` y `numero_ley` vacíos.** No es un error del código: **la API de la
Cámara no entrega esos campos**, ni siquiera para leyes ya publicadas (probado con el boletín
11077-07, ley publicada en 2024). Se dejó documentado en `parse.py`. Para la fase 2 hay que sumar
otra fuente: la BCN (LeyChile) o el Senado. Ambas bloquean a GitHub, así que se cargarían desde
el navegador, como se hizo con los perfiles.

**(b) Quórum de las comisiones investigadoras.** Corregido. La creación y el informe de una
comisión investigadora requieren 2/5 de los diputados en ejercicio (art. 52 de la Constitución),
pero la API los rotula "Quórum Simple". Los datos de 2026 lo confirman: con 61 Sí y 40 No se
aprueba; con 60 Sí y 41 No se rechaza. Ahora `quorum` trae el quórum efectivo
("2/5 de los en ejercicio") y `quorum_api` conserva el rótulo original. Las 3 votaciones de 2026
con más Sí que No que antes se atribuían a la abstención (89400, 89909, 89920) ahora se explican
por el quórum. Con esto, de las 63 rechazadas con más Sí que No y quórum simple, el 100 % cumple
Sí ≤ No + Abst.

## 4. Costo estimado de las fases siguientes

- **Fase 1 (listado anual):** 24 llamadas, una por año. Minutos.
- **Fase 3 (detalle por diputado):** ~26.000 llamadas, una por votación. A la pausa actual
  (0,4 s más ~1 s de respuesta) son **~10–12 horas de GitHub Actions**, repartidas en una
  ejecución por año (ninguna pasa de 1 hora). Gratis en repo público.
- **Almacenamiento:** ~3,5 millones de votos individuales → ~2–4 MB en parquet.
