# Análisis histórico · Fase 1: resultados

Ejecución: workflow "Histórico (descarga manual)" del 2026-12-05 (3 min 42 s), 2002–2026, más el
recálculo de la fase 1b. Datos en `data/historico/`; XML originales en el Release `crudos-historico`.

## Ventana principal: primer año de cada periodo (11 de marzo al 2 de diciembre)

| Métrica | 2002–2006 | 2006–2010 | 2010–2014 | 2014–2018 | 2018–2022 | 2022–2026 | 2026–2030 |
|---|---|---|---|---|---|---|---|
| votaciones | 397 | 575 | 768 | 719 | 918 | 1.032 | 1.590 |
| dias_con_votacion | 70 | 72 | 86 | 81 | 89 | 86 | 89 |
| votaciones_por_dia | 5,7 | 8 | 8,9 | 8,9 | 10,3 | 12 | 17,9 |
| pct_aprobadas | 77,8 | 80,2 | 79 | 90 | 85,2 | 82,4 | 69,1 |
| pct_aprobadas_proyecto_de_ley | 78,1 | 73,7 | 83,9 | 91,5 | 81 | 75,7 | 65 |
| pct_renidas_1 | 1,3 | 1 | 5,7 | 0,1 | 1,5 | 1,5 | 4,7 |
| pct_renidas_5 | 5 | 3,8 | 11,7 | 1 | 5,6 | 7,6 | 16,2 |
| empates | 0 | 3 | 11 | 1 | 5 | 3 | 22 |
| pct_sin_quorum | 0 | 1,2 | 7,2 | 1,3 | 0 | 0,1 | 0 |
| pct_rechazadas_mas_si | 5,5 | 3,5 | 4,6 | 1,5 | 4,4 | 6,5 | 4,5 |
| rechazadas_mas_si_abstencion | 0 | 6 | 11 | 4 | 15 | 55 | 55 |
| rechazadas_mas_si_quorum_especial | 22 | 14 | 23 | 7 | 25 | 11 | 17 |
| pct_quorum_especial | 20,9 | 18,1 | 15,2 | 21,4 | 8,4 | 6,8 | 7 |
| votaciones_madrugada | 0 | 7 | 96 | 10 | 38 | 76 | 134 |
| votaciones_madrugada_presupuesto | 0 | 7 | 95 | 9 | 38 | 76 | 134 |
| participacion_media | 65,3 | 68,6 | 67,5 | 76,4 | 82,2 | 83,2 | 83,6 |
| pct_en_top5_proyectos | 30,7 | 31 | 32,7 | 43 | 35,1 | 32,8 | 52,2 |
| pct_resultado_recalculado | 100 | 1,2 | 1 | 1,3 | 0 | 0,1 | 0 |

Definiciones en la columna `definicion` de `metricas_periodo.csv`. También hay ventanas por año
legislativo (`anno_1`…`anno_4`) y por periodo completo (solo periodos cerrados).

## Controles de calidad

- **Regla de quórum simple** (aprobado si Sí > No + abstenciones): calza con el resultado oficial
  entre 97.5 % y 100 % cada año desde 2006
  (93,6 % en 2004 y 95,4 % en 2005), siempre mejor que la alternativa "Sí > No". Se usa para
  recalcular 2002–2004, donde la API no trae el resultado. Detalle en `control_resultado.csv`.
- **Sin quórum unificado:** cuando votó menos de 1/3 de los diputados, la API a veces dice
  "Rechazado" (138 casos 2004–2025) y a veces "Sin quórum". Ahora siempre es "Sin quórum".
- **Participación:** ninguna votación supera el 100 % de los diputados en ejercicio.
- **Casos raros para revisar a mano** en `casos_revisar.csv`: 25 rechazadas con más Sí sin
  explicación en los datos (0,1 %; casi todas "Otros" o acusaciones constitucionales, con quórum
  mal rotulado), empates y resultados recalculados.
- **Pendiente:** contrastar los conteos de 2–3 años con las estadísticas oficiales de la Cámara
  (camara.cl bloquea a GitHub; se hace desde el navegador).

## Cuidado al leer

- **2002–2006:** el resultado es 100 % recalculado (la API no lo trae), y el gobierno empezó en 2000.
- **Participación de la era binominal más baja:** en parte porque se votaban muchos proyectos de
  acuerdo con poca asistencia. No compararla sin ese contexto.
- **Madrugada = Presupuesto:** casi todas las votaciones entre 00:00 y 06:00 son de la Ley de
  Presupuestos (el primer año de cada periodo incluye su discusión en noviembre).
