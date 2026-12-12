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
[FALTA DATO]: el Servel no publica el padrón electoral por distrito en un archivo oficial descargable (solo totales nacionales). No se publica hasta tener una fuente por fila. Como sustituto oficial, ver C4 (habitantes por escaño).

## C4 · Habitantes por escaño (Censo 2024)
Archivos:
- `C4_habitantes_por_escano_distrito.csv` (28 filas)
- `C4_habitantes_por_escano_region.csv` (16 filas)
- Base por comuna: `data/externo/censo2024_poblacion_comuna.csv` (346 comunas, con fuente por fila)

**Método.**
- Población censada 2024 por comuna, según el INE (tabulado D1, hoja 2, publicado el 27 de marzo de 2025).
- Cada comuna se suma a su distrito según el art. 188 de la Ley 18.700, y cada distrito a su región. El total es 18.480.432, igual al total nacional del INE.
- Habitantes por escaño = población del distrito o la región ÷ escaños. Redondeado al entero.
- La columna «actual» usa los escaños vigentes (elecciones 2017–2025) con la población de 2024. La columna «2029» usa los escaños de la Res. Servel 0129.

**Por distrito**

| Distrito | Región | Población 2024 | Escaños actuales | Hab./escaño actual | Escaños 2029 | Hab./escaño 2029 |
|---|---|---|---|---|---|---|
| 1 | Arica y Parinacota | 244.569 | 3 | 81.523 | 3 | 81.523 |
| 2 | Tarapacá | 369.806 | 3 | 123.269 | 3 | 123.269 |
| 3 | Antofagasta | 635.416 | 5 | 127.083 | 6 | 105.903 |
| 4 | Atacama | 299.180 | 5 | 59.836 | 3 | 99.727 |
| 5 | Coquimbo | 832.864 | 7 | 118.981 | 8 | 104.108 |
| 6 | Valparaíso | 1.006.523 | 8 | 125.815 | 8 | 125.815 |
| 7 | Valparaíso | 889.530 | 8 | 111.191 | 8 | 111.191 |
| 8 | Metropolitana | 1.541.364 | 8 | 192.670 | 8 | 192.670 |
| 9 | Metropolitana | 986.466 | 7 | 140.924 | 8 | 123.308 |
| 10 | Metropolitana | 1.155.721 | 8 | 144.465 | 8 | 144.465 |
| 11 | Metropolitana | 821.522 | 6 | 136.920 | 8 | 102.690 |
| 12 | Metropolitana | 1.164.844 | 7 | 166.406 | 8 | 145.606 |
| 13 | Metropolitana | 668.602 | 5 | 133.720 | 6 | 111.434 |
| 14 | Metropolitana | 1.062.222 | 6 | 177.037 | 8 | 132.778 |
| 15 | O'Higgins | 581.589 | 5 | 116.318 | 5 | 116.318 |
| 16 | O'Higgins | 405.639 | 4 | 101.410 | 3 | 135.213 |
| 17 | Maule | 754.360 | 7 | 107.766 | 7 | 107.766 |
| 18 | Maule | 368.648 | 4 | 92.162 | 3 | 122.883 |
| 19 | Ñuble | 512.289 | 5 | 102.458 | 4 | 128.072 |
| 20 | Biobío | 985.468 | 8 | 123.184 | 8 | 123.184 |
| 21 | Biobío | 627.591 | 5 | 125.518 | 6 | 104.598 |
| 22 | Araucanía | 307.101 | 4 | 76.775 | 3 | 102.367 |
| 23 | Araucanía | 703.322 | 7 | 100.475 | 6 | 117.220 |
| 24 | Los Ríos | 398.230 | 5 | 79.646 | 3 | 132.743 |
| 25 | Los Lagos | 362.173 | 4 | 90.543 | 3 | 120.724 |
| 26 | Los Lagos | 528.111 | 5 | 105.622 | 5 | 105.622 |
| 27 | Aysén | 100.745 | 3 | 33.582 | 3 | 33.582 |
| 28 | Magallanes | 166.537 | 3 | 55.512 | 3 | 55.512 |

**Por distrito: máximo, mínimo y mediana**

| | Actual | 2029 |
|---|---|---|
| Máximo | 192.670 (D8) | 192.670 (D8) |
| Mínimo | 33.582 (D27) | 33.582 (D27) |
| Mediana | 113.754,5 | 116.769 |
| Promedio nacional (18.480.432 ÷ 155) | 119.228,6 | 119.228,6 |

**Por región** (orden geográfico de norte a sur)

| Región | Población 2024 | Escaños actuales | Hab./escaño actual | Escaños 2029 | Hab./escaño 2029 |
|---|---|---|---|---|---|
| Arica y Parinacota | 244.569 | 3 | 81.523 | 3 | 81.523 |
| Tarapacá | 369.806 | 3 | 123.269 | 3 | 123.269 |
| Antofagasta | 635.416 | 5 | 127.083 | 6 | 105.903 |
| Atacama | 299.180 | 5 | 59.836 | 3 | 99.727 |
| Coquimbo | 832.864 | 7 | 118.981 | 8 | 104.108 |
| Valparaíso | 1.896.053 | 16 | 118.503 | 16 | 118.503 |
| Metropolitana | 7.400.741 | 47 | 157.463 | 54 | 137.051 |
| O'Higgins | 987.228 | 9 | 109.692 | 8 | 123.404 |
| Maule | 1.123.008 | 11 | 102.092 | 10 | 112.301 |
| Ñuble | 512.289 | 5 | 102.458 | 4 | 128.072 |
| Biobío | 1.613.059 | 13 | 124.081 | 14 | 115.218 |
| Araucanía | 1.010.423 | 11 | 91.857 | 9 | 112.269 |
| Los Ríos | 398.230 | 5 | 79.646 | 3 | 132.743 |
| Los Lagos | 890.284 | 9 | 98.920 | 8 | 111.286 |
| Aysén | 100.745 | 3 | 33.582 | 3 | 33.582 |
| Magallanes | 166.537 | 3 | 55.512 | 3 | 55.512 |

**Por región: máximo, mínimo y mediana**

| | Actual | 2029 |
|---|---|---|
| Máximo | 157.463 (Metropolitana) | 137.051 (Metropolitana) |
| Mínimo | 33.582 (Aysén) | 33.582 (Aysén) |
| Mediana | 102.275 | 112.285 |

**Verificación de la Res. 0129.**
- **Criterio.** La resolución declara que usa la población del Censo 2024. El INE la envió al Servel con el Ord. N° 141 del 3 de febrero de 2026, a nivel nacional, regional y comunal. Es el mismo criterio de C4.
- **Método según la resolución.** Distribución proporcional a la población de cada distrito, «conforme a la fórmula del artículo 121» (cifra repartidora de la Ley 18.700). Ningún distrito puede elegir menos de 3 ni más de 8 diputados. Los escaños sobrantes por el tope se redistribuyen entre los distritos que no lo alcanzan. La resolución no nombra «D'Hondt».
- **Reproducción.** Asignamos 3 escaños base a cada distrito y repartimos los 71 restantes por cifra repartidora (población ÷ 1, 2, 3…), con tope de 8. **El resultado coincide en los 28 distritos con la Res. 0129.**
- **Variantes que no coinciden.** Cifra repartidora sin base de 3: difiere en 8 distritos. Resto mayor (Hamilton): difiere en 4.
- El orden exacto de los pasos es nuestra reconstrucción. La resolución no los detalla.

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
- C4: «habitantes» = población censada 2024, que incluye a menores de edad y a personas extranjeras. No equivale a electores. La columna «actual» mezcla la asignación de 2017 con la población de 2024; es una comparación, no la base con la que se asignó.
- Comunas con grafía distinta entre la Ley 18.700 y el INE: Paiguano/Paihuano, Llayllay/Llaillay y Treguaco/Trehuaco. Se asignaron manualmente a sus distritos (5, 6 y 19).
- Contexto de C3: los dos proyectos se presentaron después de la resolución del Servel (abril 2026). El paquete no interpreta su relación; solo informa fechas y nombres oficiales.
- La nueva asignación rige desde la elección parlamentaria de 2029 (según la prensa que cubrió la resolución; la resolución misma no nombra la elección). Hasta entonces, la Cámara sigue con la asignación actual.
- Partido y bloque de los autores = los actuales en los datos del repo.
- Escaños por distrito: los 155 diputados en ejercicio; no reemplaza la tabla legal de la ley 18.700.

## Reglas de uso
- Describir, no evaluar. Ningún partido, bloque ni gobierno destacado; el orden de bancadas y partidos es fijo por bloque (Cambio por Chile → Chile Grande y Unido → Partido de la Gente → Unidad por Chile → Verdes, Regionalistas y Humanistas → otros), no por resultado.
- Colores y estilo según `claude/identidad-de-marca.md` vigente (votos en escala neutra; `foco` solo para un ítem).
- Pie: "Fuente: Cámara de Diputadas y Diputados (datos abiertos) · datos al 2 dic 2026" (+ la fuente indicada en cada cifra que no venga de la Cámara). Sin "link en la bio".
