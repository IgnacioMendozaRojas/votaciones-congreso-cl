# Análisis histórico · Fase 3: diputados, bloques y disciplina

Datos: voto de cada diputado en 25.931 de 25.950 votaciones 2002–2025 (19 sin detalle en la API),
`data/historico/votos/anno=AAAA/votos.parquet` (3,2 MB), más 2026 desde la corrida diaria.
Control: Sí, No y Abstención del detalle cuadran con los totales oficiales en el 100 % de las
votaciones. 575 diputados con militancia fechada (`diputados.csv`, `militancias.csv`).

Salidas:
- `metricas_periodo.csv`: mujeres y edad al inicio, escaños del oficialismo, % de votaciones
  disputadas y disciplina media (ventanas primer año y periodo completo).
- `acuerdo_bloques.csv`: % de votaciones disputadas en que la mayoría de dos bloques votó igual.
- `disciplina_partidos.csv`: % de votos distintos a la mayoría del propio partido (partidos con
  ≥ 3 diputados), solo votaciones disputadas.

## Reglas

- **Bloque** = pacto con que el partido del diputado fue a la elección de ese periodo
  (`config/pactos_por_eleccion.yaml`, con fuente por fila). 2026–2030: pacto de la ficha de cada
  diputado. Los independientes quedan sin bloque en periodos anteriores.
- **Partido** = militancia vigente el día de cada votación.
- **Disputada** = la minoría sacó al menos 10 % de Sí + No. Bloques y disciplina se calculan solo
  sobre disputadas, y eso se dice siempre.
- **Composición al inicio** = diputados que votaron en los primeros 30 días del periodo.
- **Escaños del oficialismo** = diputados militantes de los partidos de gobierno al inicio; no
  incluye independientes elegidos en sus listas, así que es un piso.

## Por verificar antes de publicar

- Partidos de Chile Podemos Más y Apruebo Dignidad (2021) y Juntos Podemos (2009): afectan
  el acuerdo entre bloques y los escaños del oficialismo de 2022–2026. Marcados en la columna
  `por_verificar` y en `nota`.
- 2022–2026 tiene 36 diputados sin pacto asignable (muchos independientes y partidos nuevos).
