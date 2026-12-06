# Paquete B · Reajuste del sector público (boletín 18940-05)

Datos de votaciones: última votación registrada el 2 dic 2026 (repo actualizado el 6 dic 2026). Leyes publicadas: ficha del Senado al 5 dic 2026.

## B1 · Ficha
| dato | valor | fuente |
|---|---|---|
| Nombre | Otorga reajuste general de remuneraciones a los trabajadores del sector público, concede aguinaldos que señala, concede otros beneficios que indica, y modifica diversos cuerpos legales | API Cámara |
| Iniciativa / origen | Mensaje · Cámara de Diputadas y Diputados | API Cámara |
| Ingreso | 1 dic 2026 | API Cámara |
| Urgencia | Discusión inmediata (según prensa; [FALTA DATO] oficial) | Emol, 1 dic 2026 |

## B2 · Contenido según el mensaje
- Reajuste general de 4,6 % en dos etapas: 2,3 % desde el 1 de diciembre de 2026 y 2,3 % desde el 1 de septiembre de 2027 (camara.cl, 1 dic 2026).
- Incluye aguinaldos, bonos y otras normas (camara.cl). Detalle de montos: [FALTA DATO oficial]; la prensa los informa, pero no se publican sin el texto del mensaje.

## B3 · Estado y votaciones
- 3 dic 2026: la Comisión de Hacienda aprobó la idea de legislar por unanimidad; la votación en particular sigue el lunes 14 (camara.cl).
- Sala de la Cámara: **sin votaciones al 2 dic 2026.** Cuando se vote, correr `PYTHONPATH=src python -m congreso.especiales` (o esperar la actualización diaria y correrlo): genera `B3_votaciones_sala.csv` y `B3_P1_votacion_por_partido.csv`, listos para "La votación de la semana".

## B4 · Contexto: reajustes anteriores
| reajuste | boletín | ley | % (etapas) | ingreso | publicación | días | fuente |
|---|---|---|---|---|---|---|---|
| 2025–2026 | 18036-05 | 21.806 | 3,4 % (2,0 % desde dic 2025 + 1,4 % desde jun 2026) | 6 ene 2026 | 5 feb 2026 | 30 | camara.cl (contenido) · ficha Senado (fechas) |
| 2024–2025 | [FALTA DATO] |  |  |  |  |  |  |
| 2023–2024 | [FALTA DATO] |  |  |  |  |  |  |
| 2022–2023 | [FALTA DATO] |  |  |  |  |  |  |
| 2021–2022 | [FALTA DATO] |  |  |  |  |  |  |

## Advertencias
- Reajustes 2021–2024: no se obtuvieron de fuente oficial en esta pasada; no publicar la serie hasta completarla.
- La ficha del Senado del boletín 18036-05 dice "En tramitación / Trámite en Tribunal Constitucional" aunque la Ley 21.806 ya está publicada (5 feb 2026): dato desactualizado en esa fuente; la fecha de publicación sí es consistente.
- El 4,6 % es nominal y por etapas: no sumar ni comparar con años anteriores sin indicar las etapas.

## Reglas de uso
- Describir, no evaluar. Ningún partido, bloque ni gobierno destacado; el orden de bancadas y partidos es fijo por bloque (Cambio por Chile → Chile Grande y Unido → Partido de la Gente → Unidad por Chile → Verdes, Regionalistas y Humanistas → otros), no por resultado.
- Colores y estilo según `claude/identidad-de-marca.md` vigente (votos en escala neutra; `foco` solo para un ítem).
- Pie: "Fuente: Cámara de Diputadas y Diputados (datos abiertos) · datos al 2 dic 2026" (+ la fuente indicada en cada cifra que no venga de la Cámara). Sin "link en la bio".
