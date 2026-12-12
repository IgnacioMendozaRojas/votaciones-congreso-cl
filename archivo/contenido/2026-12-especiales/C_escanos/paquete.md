# Paquete C · Distribución de escaños por distrito

Datos de votaciones: última votación registrada el 2 dic 2026 (repo actualizado el 6 dic 2026). Leyes publicadas: ficha del Senado al 5 dic 2026.

## C1 · Escaños por distrito (155) y región
Escaños actuales: fichas de diputados en camara.cl (carga del 3 dic 2026, `data/perfiles.csv`). **Escaños desde la elección de 2029:** Servel, Resolución N° 0129 del 16 abr 2026 (Diario Oficial del 18 abr 2026), que redistribuye los 155 escaños según el Censo 2024, como manda la ley 18.700 cada diez años. 8 distritos suben y 8 bajan; se mueven 10 escaños.

| distrito | region | escanos | escanos_desde_eleccion_2029 | diferencia |
|---|---|---|---|---|
| 1 | Arica y Parinacota | 3 | 3 | 0 |
| 2 | Tarapacá | 3 | 3 | 0 |
| 3 | Antofagasta | 5 | 6 | 1 |
| 4 | Atacama | 5 | 3 | -2 |
| 5 | Coquimbo | 7 | 8 | 1 |
| 6 | Valparaíso | 8 | 8 | 0 |
| 7 | Valparaíso | 8 | 8 | 0 |
| 8 | Metropolitana | 8 | 8 | 0 |
| 9 | Metropolitana | 7 | 8 | 1 |
| 10 | Metropolitana | 8 | 8 | 0 |
| 11 | Metropolitana | 6 | 8 | 2 |
| 12 | Metropolitana | 7 | 8 | 1 |
| 13 | Metropolitana | 5 | 6 | 1 |
| 14 | Metropolitana | 6 | 8 | 2 |
| 15 | O'Higgins | 5 | 5 | 0 |
| 16 | O'Higgins | 4 | 3 | -1 |
| 17 | Maule | 7 | 7 | 0 |
| 18 | Maule | 4 | 3 | -1 |
| 19 | Ñuble | 5 | 4 | -1 |
| 20 | Biobío | 8 | 8 | 0 |
| 21 | Biobío | 5 | 6 | 1 |
| 22 | Araucanía | 4 | 3 | -1 |
| 23 | Araucanía | 7 | 6 | -1 |
| 24 | Los Ríos | 5 | 3 | -2 |
| 25 | Los Lagos | 4 | 3 | -1 |
| 26 | Los Lagos | 5 | 5 | 0 |
| 27 | Aysén | 3 | 3 | 0 |
| 28 | Magallanes | 3 | 3 | 0 |

Por región:

| region | escanos | escanos_desde_eleccion_2029 | diferencia |
|---|---|---|---|
| Metropolitana | 47 | 54 | 7 |
| Valparaíso | 16 | 16 | 0 |
| Biobío | 13 | 14 | 1 |
| Araucanía | 11 | 9 | -2 |
| Maule | 11 | 10 | -1 |
| O'Higgins | 9 | 8 | -1 |
| Los Lagos | 9 | 8 | -1 |
| Coquimbo | 7 | 8 | 1 |
| Ñuble | 5 | 4 | -1 |
| Los Ríos | 5 | 3 | -2 |
| Atacama | 5 | 3 | -2 |
| Antofagasta | 5 | 6 | 1 |
| Aysén | 3 | 3 | 0 |
| Arica y Parinacota | 3 | 3 | 0 |
| Magallanes | 3 | 3 | 0 |
| Tarapacá | 3 | 3 | 0 |

## C2 · Electores por escaño
[FALTA DATO]: el Servel no publica el padrón por distrito en un archivo descargable (solo totales nacionales y algunas comunas en prensa), y la resolución 0129 no informa la población por distrito. Opciones para completarlo: población del Censo 2024 por comuna (INE) agregada a los 28 distritos, o el padrón por comuna del Servel. No se publica hasta tener la fuente por fila.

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
- Contexto de C3: los dos proyectos se presentaron después de la resolución del Servel (abril 2026). El paquete no interpreta su relación; solo informa fechas y nombres oficiales.
- La nueva asignación rige desde la elección parlamentaria de 2029 (según la prensa que cubrió la resolución; la resolución misma no nombra la elección). Hasta entonces, la Cámara sigue con la asignación actual.
- Partido y bloque de los autores = los actuales en los datos del repo.
- Escaños por distrito: los 155 diputados en ejercicio; no reemplaza la tabla legal de la ley 18.700.

## Reglas de uso
- Describir, no evaluar. Ningún partido, bloque ni gobierno destacado; el orden de bancadas y partidos es fijo por bloque (Cambio por Chile → Chile Grande y Unido → Partido de la Gente → Unidad por Chile → Verdes, Regionalistas y Humanistas → otros), no por resultado.
- Colores y estilo según `claude/identidad-de-marca.md` vigente (votos en escala neutra; `foco` solo para un ítem).
- Pie: "Fuente: Cámara de Diputadas y Diputados (datos abiertos) · datos al 2 dic 2026" (+ la fuente indicada en cada cifra que no venga de la Cámara). Sin "link en la bio".
