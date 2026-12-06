# Paquete de contenido · 3 posts fijados (versión 1, 2026-12-05)

Datos auditados del análisis histórico de la Cámara (repo `votaciones-congreso-cl`, carpeta
`archivo/contenido/fijados/`, un CSV por gráfico). Auditoría completa: `docs/historico/auditoria.md`.
**Todas las cifras son solo de la Cámara de Diputadas y Diputados.** Fuente general: API de datos
abiertos de la Cámara (votaciones y votos por diputado 2002–2026) + ficha de tramitación del Senado
(leyes publicadas) + pactos electorales con fuente por fila.

## Reglas para diseñar estos posts (no negociables)

1. **La unidad es el periodo legislativo** (11 de marzo → 10 de marzo, 4 años). El gobierno va
   como contexto (etiqueta pequeña), nunca como protagonista ni en un ranking.
2. **Misma escala y mismo formato para todos los periodos.** Nada de "el más productivo": más
   votaciones no es mejor ni peor.
3. **Siempre mostrar la composición:** % de escaños del oficialismo al inicio de cada periodo
   (columna `oficialismo_pct_escanos_piso`), escrito como "al menos X %" porque cuenta solo
   militantes.
4. **Ventana:** salvo que se diga otra cosa, "primer año" = 11 de marzo al 2 de diciembre del primer
   año de cada periodo. Así 2026 se compara con lo mismo de cada periodo anterior.
5. **Colores y estilo:** los define la identidad de marca vigente (`claude/identidad-de-marca.md`,
   en revisión). Regla de neutralidad que se mantiene con cualquier identidad: ningún periodo,
   gobierno, pacto ni partido con color propio; un solo color de foco para destacar (por ejemplo, 2026).
6. Cada lámina con cifras lleva el pie de la identidad: "Fuente: Cámara de Diputadas y Diputados
   (datos abiertos) · datos al 2 dic 2026". Si usa leyes, agregar "y Senado". Las piezas y los
   captions no remiten al link de la bio ni mencionan el repositorio o el sitio (decisión de marca
   del 4 dic 2026): la fuente oficial va en la pieza y en el caption.
7. Usar porcentajes y tasas, no conteos de personas (la Cámara pasó de 120 a 155 diputados).

---

## Post 1 · Historia general: "¿Cómo funciona la Cámara?"

Objetivo: que alguien que nunca siguió el Congreso entienda qué es la Cámara, cómo se vota y cómo
ha cambiado. Casi sin cifras.

Contenido sugerido (6–8 láminas):
1. Portada: "La Cámara, explicada" / "¿Quién decide las leyes que te afectan?"
2. Qué es: 155 diputadas y diputados, elegidos por 4 años en 28 distritos. Junto al Senado forman
   el Congreso: un proyecto pasa por las dos cámaras antes de ser ley.
3. De dónde salen los proyectos: **mensaje** (lo presenta el Presidente) o **moción** (lo presentan
   parlamentarios).
4. Cómo se vota en la Sala: Sí, No, Abstención. Dato clave: **en la mayoría de las votaciones,
   abstenerse cuenta como votar No** (se aprueba si hay más Sí que No + abstenciones; verificado en
   el 97,5–100 % de las votaciones de cada año desde 2006). Algunas leyes exigen un quórum especial.
5. Línea de tiempo de periodos: 1990–1994, 1994–1998, 1998–2002, 2002–2006 (Lagos, desde 2000),
   2006–2010 (Bachelet I), 2010–2014 (Piñera I), 2014–2018 (Bachelet II), 2018–2022 (Piñera II),
   2022–2026 (Boric), 2026–2030 (Kast).
6. El gran cambio: la reforma de 2015 reemplazó el sistema binominal; **desde el 11 de marzo de
   2018 la Cámara tiene 155 diputados** (antes 120) y más mujeres: de 12,7 % al inicio de 2002 a
   33,5 % al inicio de 2026 (ver G2).
7. Cierre: "En Cívico seguimos cada votación: lo que se vota, cómo vota tu diputado y qué cambia."

Datos de esta pieza: G2 (mujeres). El resto es institucional.
*Nota: los periodos 1990–2002 son solo línea de tiempo (no tenemos votaciones de esos años).*

---

## Post 2 · Contexto: "25 años de la Cámara, en 6 gráficos"

Objetivo: comparar la Cámara binominal (2002–2018) con la proporcional (2018 en adelante) con las
mismas métricas. Cada gráfico con los 7 periodos en el eje, marca visual del cambio en 2018 y la
fila de escaños del oficialismo.

**G1 · Votaciones por día de sesión (primer año de cada periodo)**
| periodo | gobierno | sistema | valor | oficialismo_pct_escanos_piso |
|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | 5,7 | 49,2 |
| 2006–2010 | Bachelet I | binominal (120) | 8 | 46,7 |
| 2010–2014 | Piñera I | binominal (120) | 8,9 | 46,7 |
| 2014–2018 | Bachelet II | binominal (120) | 8,9 | 53,3 |
| 2018–2022 | Piñera II | proporcional (155) | 10,3 | 45,2 |
| 2022–2026 | Boric | proporcional (155) | 12 | 30,5 |
| 2026–2030 | Kast | proporcional (155) | 17,9 | 34,8 |

Lectura: la Cámara vota cada vez más por sesión: de 5,7 votaciones por día (2002) a 17,9 (2026).

**G2 · % de mujeres al inicio del periodo**
| periodo | gobierno | sistema | valor | oficialismo_pct_escanos_piso |
|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | 12,7 | 49,2 |
| 2006–2010 | Bachelet I | binominal (120) | 15 | 46,7 |
| 2010–2014 | Piñera I | binominal (120) | 14,2 | 46,7 |
| 2014–2018 | Bachelet II | binominal (120) | 15,8 | 53,3 |
| 2018–2022 | Piñera II | proporcional (155) | 22,6 | 45,2 |
| 2022–2026 | Boric | proporcional (155) | 35,1 | 30,5 |
| 2026–2030 | Kast | proporcional (155) | 33,5 | 34,8 |

Lectura: de ~15 % en la Cámara binominal a ~34 % desde 2022.

**G3 · % de votaciones disputadas (primer año)** · *disputada = la minoría sacó al menos 10 % de los Sí + No*
| periodo | gobierno | sistema | valor | oficialismo_pct_escanos_piso |
|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | 37,8 | 49,2 |
| 2006–2010 | Bachelet I | binominal (120) | 34,3 | 46,7 |
| 2010–2014 | Piñera I | binominal (120) | 37,9 | 46,7 |
| 2014–2018 | Bachelet II | binominal (120) | 36,9 | 53,3 |
| 2018–2022 | Piñera II | proporcional (155) | 41,3 | 45,2 |
| 2022–2026 | Boric | proporcional (155) | 51,1 | 30,5 |
| 2026–2030 | Kast | proporcional (155) | 79,6 | 34,8 |

Lectura: entre 34 % y 51 % hasta 2022; 80 % en 2026.

**G4 · % de las leyes publicadas que nacieron del Ejecutivo (mensaje) · periodo completo**
*Solo periodos cerrados; leyes con al menos una votación en la Cámara.*
| periodo | gobierno | sistema | valor | oficialismo_pct_escanos_piso |
|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | 70,5 | 49,2 |
| 2006–2010 | Bachelet I | binominal (120) | 63,4 | 46,7 |
| 2010–2014 | Piñera I | binominal (120) | 66,6 | 46,7 |
| 2014–2018 | Bachelet II | binominal (120) | 55 | 53,3 |
| 2018–2022 | Piñera II | proporcional (155) | 44,8 | 45,2 |
| 2022–2026 | Boric | proporcional (155) | 44 | 30,5 |

Lectura: de 7 de cada 10 leyes (2002–2006) a 4–5 de cada 10 desde 2018.

**G5 · Días desde que entra un proyecto hasta que es ley · periodo completo**
*Leyes publicadas en el periodo con al menos una votación en la Sala de la Cámara (sin tratados ni
decretos). Días = desde que el proyecto ingresó al Congreso hasta su publicación en el Diario Oficial.
Archivos: G5_dias_hasta_ley_periodo_completo.csv (mediana) y G5b_distribucion_dias_hasta_ley.csv (distribución).*

| periodo | gobierno | sistema | leyes | mediana (días) | mitad central (días) | % en menos de 6 meses | % en más de 2 años | escaños oficialismo (piso, %) |
|---|---|---|---|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | 281 | 314 | 84 a 796 | 38,8 | 27,8 | 49,2 |
| 2006–2010 | Bachelet I | binominal (120) | 322 | 274,5 | 93,25 a 777 | 38,2 | 27,6 | 46,7 |
| 2010–2014 | Piñera I | binominal (120) | 305 | 315 | 100 a 651 | 35,4 | 22,3 | 46,7 |
| 2014–2018 | Bachelet II | binominal (120) | 340 | 372 | 140 a 803,25 | 31,5 | 29,1 | 53,3 |
| 2018–2022 | Piñera II | proporcional (155) | 346 | 354,5 | 83 a 930,25 | 38,7 | 29,8 | 45,2 |
| 2022–2026 | Boric | proporcional (155) | 373 | 438 | 141 a 995 | 30,8 | 34,6 | 30,5 |

- **Mediana:** la mitad de las leyes tardó menos que eso y la otra mitad, más.
- **Mitad central:** el 50 % de las leyes que queda al medio, sin el cuarto más rápido ni el cuarto
  más lento (técnicamente, percentiles 25 y 75).
- No publicar el promedio: la distribución es muy asimétrica (en cada periodo, la ley más lenta
  tardó entre 9 y 19 años y unas pocas así lo inflan; queda entre 1,6 y 2,1 veces la mediana). Va solo en el CSV, como referencia interna.

Lectura: la mediana pasó de ~10 meses (314 días, 2002–2006) a ~14 meses (438 días, 2022–2026). Pero
"la ley típica" esconde dos grupos: en todos los periodos, cerca de un tercio de las leyes sale en
menos de 6 meses (31–39 %) y entre un cuarto y un tercio tarda más de 2 años (22–35 %). En 2022–2026
la mitad central fue de 141 a 995 días.

Para una posible pieza aparte, la ley más lenta de cada periodo (de la misma base):

| periodo | ley más lenta | boletín | ley N.º | días | ingreso → publicación |
|---|---|---|---|---|---|
| 2002–2006 | Modificaciones en materia de tránsito terrestre | 999-15 | 20068 | 4586 | 1993-05-21 → 2005-12-10 |
| 2006–2010 | Certificado de seguridad para permisos de edificación en altura (nombre resumido) | 1007-14 | 20389 | 5988 | 1993-06-02 → 2009-10-24 |
| 2010–2014 | Sanciona el acoso laboral (Código del Trabajo) | 3198-13 | 20607 | 3445 | 2003-03-04 → 2012-08-08 |
| 2014–2018 | Construcciones costeras resistentes a maremotos | 3880-14 | 20884 | 3867 | 2005-05-18 → 2015-12-19 |
| 2018–2022 | Expendio, comercialización y producción de bebidas alcohólicas | 2973-11 | 21363 | 6994 | 2002-06-13 → 2021-08-06 |
| 2022–2026 | Sobre seguridad privada | 6639-25 | 21659 | 5342 | 2009-08-05 → 2024-03-21 |

**G6 · % de votaciones disputadas en que los dos pactos más grandes votaron igual (primer año)**
*Pactos = los dos con más diputados al inicio del periodo.*
| periodo | gobierno | sistema | pacto_1 | pacto_2 | votaciones_disputadas | pct_votaron_igual |
|---|---|---|---|---|---|---|
| 2002–2006 | Lagos | binominal (120) | Alianza por Chile | Concertación | 150 | 18,7 |
| 2006–2010 | Bachelet I | binominal (120) | Alianza | Concertación | 197 | 15,7 |
| 2010–2014 | Piñera I | binominal (120) | Coalición por el Cambio | Concertación y Juntos Podemos | 291 | 19,6 |
| 2014–2018 | Bachelet II | binominal (120) | Alianza | Nueva Mayoría | 265 | 12,8 |
| 2018–2022 | Piñera II | proporcional (155) | Chile Vamos | La Fuerza de la Mayoría | 379 | 17,4 |
| 2022–2026 | Boric | proporcional (155) | Chile Podemos Más | Nuevo Pacto Social | 527 | 27,7 |
| 2026–2030 | Kast | proporcional (155) | Cambio por Chile | Unidad por Chile | 1264 | 7,3 |

Lectura: entre 13 % y 28 % hasta 2022; 7 % en 2026.

---

## Post 3 · Último tiempo: "2026 frente a 24 años de Cámara"

Objetivo: mostrar el primer año del periodo actual (11-mar al 2-dic de 2026) frente al rango de los
primeros años de los 6 periodos anteriores. Formato sugerido: una lámina por métrica con una barra
de rango neutra (mínimo–máximo histórico) y un punto en el color de foco para 2026. Republicar cada trimestre.

| etiqueta | min_2002_2022 | max_2002_2022 | valor_2026 |
|---|---|---|---|
| Votaciones por día de sesión | 5,7 | 12 | 17,9 |
| % aprobadas | 77,8 | 90 | 69,1 |
| % definidas por 5 votos o menos | 1 | 11,7 | 16,2 |
| Empates | 0 | 11 | 22 |
| % disputadas | 34,3 | 51,1 | 79,6 |
| % de votos distintos a su partido | 4,8 | 8,4 | 4 |
| % en los 5 proyectos más votados | 30,7 | 43 | 52,2 |
| Votaciones entre 00:00 y 06:00 | 0 | 96 | 134 |
| % mujeres | 12,7 | 35,1 | 33,5 |
| Edad promedio | 47,6 | 50,3 | 47,7 |
| Participación media % | 65,3 | 83,2 | 83,6 |
| % en que los 2 pactos más grandes votaron igual | 12,8 | 27,7 | 7,3 |

Mensajes (todos verificados):
- Se vota más por sesión que nunca: 17,9 votaciones por día (antes 5,7–12,0).
- Se aprueba menos: 69,1 % (antes 77,8–90,0 %).
- Más votaciones reñidas: 16,2 % se definió por 5 votos o menos (antes 1,0–11,7 %) y 22 empates,
  todos terminaron rechazados (antes 0–11).
- 8 de cada 10 votaciones fueron disputadas (antes 34–51 %).
- Los dos pactos más grandes (Unidad por Chile y Cambio por Chile) votaron igual en el 7 % de las
  disputadas (antes 13–28 % entre los dos más grandes de cada periodo).
- Más disciplina: en promedio se vota distinto al propio partido el 4,0 % de las veces (antes 4,8–8,4 %).
- La mitad de las votaciones (52 %) se concentró en 5 proyectos, sobre todo el Presupuesto 2027.
- 134 votaciones entre medianoche y las 6 AM, todas de la Ley de Presupuestos.
- Composición: el oficialismo tiene al menos el 35 % de los escaños (militantes de Republicanos,
  UDI, RN y Evópoli; Kast gobierna sin coalición formal y Nacional Libertarios colabora caso a caso).

---

## Cuidados de lectura (van en el caption o en una lámina "cómo leer")

- Solo Cámara (el Senado no está en estas cifras, salvo las fechas de publicación de las leyes).
- Escaños del oficialismo = **piso**: cuenta militantes; los independientes electos en sus listas no
  suman. En 2022–2026 hubo 36 diputados sin pacto asignable.
- 2002–2006: el periodo cruza dos gobiernos (Lagos empezó en 2000) y el resultado de las
  votaciones de 2002 es recalculado (la API no lo trae); la regla usada calza con el 98–100 % de los
  años con resultado oficial.
- Leyes: contrastadas con la Cuenta Pública del Congreso (diferencias menores a 5 %, por definición).
- Nada de esto mide si un periodo fue "mejor": describe cómo votó la Cámara.

## Archivos (CSV, uno por gráfico)

`archivo/contenido/fijados/`: G1_votaciones_por_dia.csv · G2_pct_mujeres.csv · G3_pct_disputadas.csv ·
G4_pct_leyes_del_ejecutivo_periodo_completo.csv · G5_dias_hasta_ley_periodo_completo.csv ·
G6_acuerdo_dos_pactos_mas_grandes.csv · P3_2026_vs_rango_historico.csv
