# Paquete B · Reajuste del sector público (boletín 18940-05)

Datos de votaciones: última votación registrada el 2 dic 2026 (repo actualizado el 6 dic 2026). Leyes publicadas: ficha del Senado al 5 dic 2026.

## B1 · Ficha
| dato | valor | fuente |
|---|---|---|
| Nombre | Otorga reajuste general de remuneraciones a los trabajadores del sector público, concede aguinaldos que señala, concede otros beneficios que indica, y modifica diversos cuerpos legales | API Cámara |
| Iniciativa / origen | Mensaje · Cámara de Diputadas y Diputados | API Cámara |
| Ingreso | 1 dic 2026 | API Cámara |
| Urgencia | Discusión inmediata, presentada el 1 dic 2026 (mensaje 506-374) | tramitacion.senado.cl/wspublico (consulta 7 dic 2026) |

## B2 · Contenido según el mensaje
- Reajuste general de 4,6 % en dos etapas: 2,3 % desde el 1 de diciembre de 2026 y 2,3 % desde el 1 de septiembre de 2027 (camara.cl, 1 dic 2026).
- Si la inflación acumulada a noviembre supera el 4,6 %, la diferencia se suma al tramo del 1 de septiembre de 2027 (camara.cl, 1 dic 2026).
- Aguinaldos, bonos de escolaridad y de vacaciones, y aporte a bienestar: se reajustan en 4,6 % (camara.cl).
- Bono especial por término de negociación: $180.000 o $90.000, según tramo (camara.cl).
- Montos que se derivan del reajuste: monto de la Ley 21.806 × 1,046, redondeado al peso. El resultado coincide con lo que publica la prensa (CNN Chile, 1 dic).

| beneficio | tramo | Ley 21.806 | × 1,046 = proyecto 18940 |
|---|---|---|---|
| Aguinaldo de Navidad 2026 | renta menor | $71.206 | $74.481 |
| Aguinaldo de Navidad 2026 | renta mayor | $37.666 | $39.399 |
| Bono de vacaciones (ene 2027) | renta menor | $112.915 | $118.109 |
| Bono de vacaciones (ene 2027) | renta mayor | $56.457 | $59.054 |
| Aguinaldo de Fiestas Patrias 2027 | renta menor | $91.682 | $95.899 |
| Aguinaldo de Fiestas Patrias 2027 | renta mayor | $63.645 | $66.573 |

Fuentes de la base: hacienda.cl (Navidad) y prensa (vacaciones y Fiestas Patrias), para la Ley 21.806. Antes de publicar la tabla, contrastar la base con el texto de la Ley 21.806 en BCN. Los tramos de renta del proyecto nuevo no se informan en la fuente oficial: **[FALTA DATO]** umbrales de tramo 2026–27.

## B3 · Estado y votaciones
- 3 dic 2026: la Comisión de Hacienda aprobó la idea de legislar por unanimidad; la votación en particular sigue el lunes 14 (camara.cl).
- Sala de la Cámara: **sin votaciones al 2 dic 2026.** Cuando se vote, correr `PYTHONPATH=src python -m congreso.especiales` (o esperar la actualización diaria y correrlo): genera `B3_votaciones_sala.csv` y `B3_P1_votacion_por_partido.csv`, listos para "La votación de la semana".

## B4 · Contexto: reajustes de los últimos 5 años
| reajuste | boletin | ley | pct_etapas | ingreso | publicacion | dias | fuente |
|---|---|---|---|---|---|---|---|
| 2025–2026 | 18036-05 | 21.806 | 3,4 % (2,0 % desde el 1 dic 2025 + 1,4 % desde el 1 jun 2026) | 2026-01-06 | 2026-02-05 | 30 | % : texto de la ley en BCN LeyChile (art. 1); fechas: ficha del Senado · % 2025–26: camara.cl |
| 2024–2025 | 17286-05 | 21.724 | 3,0 % desde el 1 dic 2024 + 1,2 % desde el 1 ene 2025 + 0,64 % desde el 1 jun 2025 | 2024-12-09 | 2025-01-03 | 25 | % : texto de la ley en BCN LeyChile (art. 1); fechas: ficha del Senado |
| 2023–2024 | 16463-05 | 21.647 | 4,3 % desde el 1 dic 2023 | 2023-12-11 | 2023-12-23 | 12 | % : texto de la ley en BCN LeyChile (art. 1); fechas: ficha del Senado |
| 2022–2023 | 15557-05 | 21.526 | 12 % desde el 1 dic 2022 para los grados y tramos que indica el art. 1 (entre ellos, remuneraciones brutas de hasta $2.200.000); el art. 1 excluye los grados A, B, C y 1A de la Escala Única | 2022-12-12 | 2022-12-28 | 16 | % : texto de la ley en BCN LeyChile (art. 1); fechas: ficha del Senado |
| 2021–2022 | 14733-05 | 21.405 | 6,1 % desde el 1 dic 2021 | 2021-12-06 | 2021-12-22 | 16 | % : texto de la ley en BCN LeyChile (art. 1); fechas: ficha del Senado |

## Advertencias
- Reajustes anteriores: % del artículo 1 de cada ley (BCN LeyChile). 2022–2023 fue un 12 % para los grados y tramos que indica el art. 1 (no para todos): publicarlo con esa precisión, no como "12 % general". En 2023–2024 solo se revisó el artículo 1 (4,3 %).
- La ficha del Senado del boletín 18036-05 dice "En tramitación / Trámite en Tribunal Constitucional" aunque la Ley 21.806 ya está publicada (5 feb 2026): dato desactualizado en esa fuente; la fecha de publicación sí es consistente.
- El 4,6 % es nominal y por etapas: no sumar ni comparar con años anteriores sin indicar las etapas.

## Reglas de uso
- Describir, no evaluar. Ningún partido, bloque ni gobierno destacado; el orden de bancadas y partidos es fijo por bloque (Cambio por Chile → Chile Grande y Unido → Partido de la Gente → Unidad por Chile → Verdes, Regionalistas y Humanistas → otros), no por resultado.
- Colores y estilo según `claude/identidad-de-marca.md` vigente (votos en escala neutra; `foco` solo para un ítem).
- Pie: "Fuente: Cámara de Diputadas y Diputados (datos abiertos) · datos al 2 dic 2026" (+ la fuente indicada en cada cifra que no venga de la Cámara). Sin "link en la bio".
