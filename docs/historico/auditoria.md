# Auditoría de los datos históricos (2026-12-05)

Objetivo: que toda cifra publicable se pueda reproducir desde el repo y esté contrastada con una
fuente independiente cuando existe. Este documento lista cada control, su resultado y lo que
queda abierto.

## 1. Controles internos (reproducibles con el código del repo)

| Control | Resultado |
|---|---|
| Votaciones 2002–2026 descargadas vs. listado de la API | 27.852 / 27.852 |
| Votaciones con detalle por diputado (2002–2025) | 25.931 / 25.950 (19 sin detalle en la API) |
| Sí, No y Abstención del detalle = totales oficiales de cada votación | 100 % |
| Participación ≤ 100 % de los diputados en ejercicio | 100 % de las votaciones |
| Regla "aprobado si Sí > No + Abst." vs resultado oficial (quórum simple) | 97,5–100 % por año desde 2006 (93,6 % en 2004, 95,4 % en 2005) |
| Rechazadas con más Sí que No sin explicación | 25 de 27.852 (0,1 %), listadas en `casos_revisar.csv` |
| Proyectos con 1.ª votación antes de su ingreso | 4, excluidos de los plazos |
| Números de ley publicados | 2.023 leyes, N.º 19.800 a 21.857, sin duplicados |

## 2. Contraste con fuentes oficiales externas

**Leyes publicadas: Cuenta Pública del Congreso (julio a junio).**

| Periodo | Cifra oficial | Nuestros datos | Diferencia |
|---|---|---|---|
| jul 2020 – jun 2021 | 113 leyes y 7 tratados ([camara.cl](https://www.camara.cl/cms/?p=41488)) | 110 leyes y 13 decretos | −3 leyes (−2,7 %) |
| jul 2022 – jun 2023 | 114 leyes y 17 tratados ([camara.cl](https://www.camara.cl/cms/?p=64874)) | 119 leyes y 17 decretos | +5 leyes (+4,4 %) |
| jul 2025 – jun 2026 | 77 leyes ([camara.cl](https://camara.cl/cms/2026/07/15/cuenta-publica-congreso-despacho-77-leyes-en-un-ano/)) | 78 leyes | +1 ley (+1,3 %) |

Las diferencias (menores a 5 %) se explican por definición: nuestro conteo usa la fecha del
Diario Oficial que informa el Senado y solo incluye leyes con al menos una votación registrada en
la Sala de la Cámara; la Cuenta Pública puede contar por fecha de despacho y clasifica distinto
algunos acuerdos. Al publicar se dice "leyes publicadas con votación en la Cámara", no "todas
las leyes".

**Composición de la Cámara 2022: diputados electos por Chile Podemos Más.** La prensa informa
53 electos: 24 RN, 23 UDI y 4 Evópoli ([Pauta](https://www.pauta.cl/politica/negociaciones-diputados-bancadas-comites-parlamentarios-derecha-chile)).
Nuestros datos, que usan la militancia formal en la API al 11 de marzo de 2022, dan 21 RN,
21 UDI, 2 Evópoli y 1 PRI: la diferencia son independientes electos en cupo de esos partidos.
Por eso los escaños del oficialismo se publican como **piso** ("al menos X diputados militantes").

## 3. Pactos electorales

Todos verificados con fuente por fila en `config/pactos_por_eleccion.yaml`. Correcciones hechas
en esta auditoría:
- **2009:** el PC fue en la misma lista que la Concertación ("Concertación y Juntos Podemos por
  más Democracia"); antes figuraba como pacto aparte.
- **2021:** Chile Podemos Más (UDI, RN, Evópoli, PRI) y Apruebo Dignidad (RD, CS, Comunes, PC,
  FRVS, Acción Humanista) verificados con prensa de la inscripción en el Servel.
- **Oficialismo 2022–2026:** Apruebo Dignidad más Socialismo Democrático (PS, PPD, PR, PL), sin
  la DC. Antes se usaba todo Nuevo Pacto Social, que incluía a la DC: el piso de escaños bajó de
  54 a 47.

## 4. Abierto / cuidados al publicar

- Escaños del oficialismo = piso (no incluye independientes en sus listas). En 2022–2026 hay 36
  diputados sin pacto asignable al inicio, más que en cualquier otro periodo.
- 2002–2004: el resultado de cada votación es recalculado (la API no lo trae); la regla usada
  calza con el 98–100 % de los años donde sí hay resultado oficial.
- "Sin quórum" (votó menos de 1/3) unificado en 138 casos que la API rotulaba "Rechazado".
- Conteos de votaciones: no hay una estadística oficial pública equivalente (la Cuenta Pública
  informa sesiones, no votaciones); la fuente es el mismo registro oficial de la Cámara.
