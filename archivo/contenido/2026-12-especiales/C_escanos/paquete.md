# Paquete C · Distribución de escaños por distrito

Datos de votaciones: última votación registrada el 2 dic 2026 (repo actualizado el 6 dic 2026). Leyes publicadas: ficha del Senado al 5 dic 2026.

## C1 · Escaños por distrito (155) y región
Fuente: fichas de diputados en camara.cl (carga del 3 dic 2026, `data/perfiles.csv`), comunas por distrito de las mismas fichas.

| distrito | region | escanos | electores_habilitados | electores_por_escano |
|---|---|---|---|---|
| 1 | Arica y Parinacota | 3 | [FALTA DATO] | [FALTA DATO] |
| 2 | Tarapacá | 3 | [FALTA DATO] | [FALTA DATO] |
| 3 | Antofagasta | 5 | [FALTA DATO] | [FALTA DATO] |
| 4 | Atacama | 5 | [FALTA DATO] | [FALTA DATO] |
| 5 | Coquimbo | 7 | [FALTA DATO] | [FALTA DATO] |
| 6 | Valparaíso | 8 | [FALTA DATO] | [FALTA DATO] |
| 7 | Valparaíso | 8 | [FALTA DATO] | [FALTA DATO] |
| 8 | Metropolitana | 8 | [FALTA DATO] | [FALTA DATO] |
| 9 | Metropolitana | 7 | [FALTA DATO] | [FALTA DATO] |
| 10 | Metropolitana | 8 | [FALTA DATO] | [FALTA DATO] |
| 11 | Metropolitana | 6 | [FALTA DATO] | [FALTA DATO] |
| 12 | Metropolitana | 7 | [FALTA DATO] | [FALTA DATO] |
| 13 | Metropolitana | 5 | [FALTA DATO] | [FALTA DATO] |
| 14 | Metropolitana | 6 | [FALTA DATO] | [FALTA DATO] |
| 15 | O'Higgins | 5 | [FALTA DATO] | [FALTA DATO] |
| 16 | O'Higgins | 4 | [FALTA DATO] | [FALTA DATO] |
| 17 | Maule | 7 | [FALTA DATO] | [FALTA DATO] |
| 18 | Maule | 4 | [FALTA DATO] | [FALTA DATO] |
| 19 | Ñuble | 5 | [FALTA DATO] | [FALTA DATO] |
| 20 | Biobío | 8 | [FALTA DATO] | [FALTA DATO] |
| 21 | Biobío | 5 | [FALTA DATO] | [FALTA DATO] |
| 22 | Araucanía | 4 | [FALTA DATO] | [FALTA DATO] |
| 23 | Araucanía | 7 | [FALTA DATO] | [FALTA DATO] |
| 24 | Los Ríos | 5 | [FALTA DATO] | [FALTA DATO] |
| 25 | Los Lagos | 4 | [FALTA DATO] | [FALTA DATO] |
| 26 | Los Lagos | 5 | [FALTA DATO] | [FALTA DATO] |
| 27 | Aysén | 3 | [FALTA DATO] | [FALTA DATO] |
| 28 | Magallanes | 3 | [FALTA DATO] | [FALTA DATO] |

Por región:

| region | escanos |
|---|---|
| Metropolitana | 47 |
| Valparaíso | 16 |
| Biobío | 13 |
| Araucanía | 11 |
| Maule | 11 |
| O'Higgins | 9 |
| Los Lagos | 9 |
| Coquimbo | 7 |
| Ñuble | 5 |
| Los Ríos | 5 |
| Atacama | 5 |
| Antofagasta | 5 |
| Aysén | 3 |
| Arica y Parinacota | 3 |
| Magallanes | 3 |
| Tarapacá | 3 |

## C2 · Electores por escaño
[FALTA DATO]: requiere el padrón por distrito del Servel (o población del INE por comuna, agregada a distrito). No se publica hasta tener la fuente por fila.

## C3 · Proyectos sobre la distribución de escaños
| boletín | nombre oficial | iniciativa | ingreso | votación en Sala | fuente |
|---|---|---|---|---|---|
| 18467-06 | Modifica la ley N°18.700, orgánica constitucional sobre Votaciones Populares y Escrutinios, para incorporar el principio de equidad territorial en la distribución de escaños de la Cámara de Diputados | Moción (7 autores) | 11 jun 2026 | No | API Cámara |
| 18388-06 | Modifica la ley N° 18.700, con el objeto de mantener la actual distribución de escaños de diputados y diputadas | Moción (4 autores) | 16 jun 2026 | No | API Cámara |

Qué propone cada uno: solo lo que dice su nombre oficial (no se revisó el texto de las mociones). Estado (tramitacion.senado.cl/wspublico (consulta 7 dic 2026)): ambos en primer trámite, en la Comisión de Gobierno Interior, Nacionalidad, Ciudadanía y Regionalización, sin urgencia y sin votación. 18467-06 se dio en cuenta el 20 jul 2026 y 18388-06 el 23 jun 2026.

Autores por partido y bloque (sin nombres ni ranking):

| boletin | partido | bloque | autores |
|---|---|---|---|
| 18388-06 | FA | Unidad por Chile | 2 |
| 18388-06 | Indep. | Unidad por Chile | 1 |
| 18388-06 | PPD | Unidad por Chile | 1 |
| 18467-06 | DC | Unidad por Chile | 1 |
| 18467-06 | FA | Unidad por Chile | 3 |
| 18467-06 | Indep. | Unidad por Chile | 2 |
| 18467-06 | PPD | Unidad por Chile | 1 |

## Advertencias
- Partido y bloque de los autores = los actuales en los datos del repo.
- Escaños por distrito: los 155 diputados en ejercicio; no reemplaza la tabla legal de la ley 18.700.

## Reglas de uso
- Describir, no evaluar. Ningún partido, bloque ni gobierno destacado; el orden de bancadas y partidos es fijo por bloque (Cambio por Chile → Chile Grande y Unido → Partido de la Gente → Unidad por Chile → Verdes, Regionalistas y Humanistas → otros), no por resultado.
- Colores y estilo según `claude/identidad-de-marca.md` vigente (votos en escala neutra; `foco` solo para un ítem).
- Pie: "Fuente: Cámara de Diputadas y Diputados (datos abiertos) · datos al 2 dic 2026" (+ la fuente indicada en cada cifra que no venga de la Cámara). Sin "link en la bio".
