# Análisis histórico · Fase 2: proyectos

Fuentes: votaciones de la API de la Cámara (fase 1) y ficha de tramitación del Senado
(`tramitacion.senado.cl/wspublico`) para los 3.460 boletines con votación en Sala entre 2002 y
2026: ingreso, mensaje o moción, estado y, si es ley, su número y fecha en el Diario Oficial. El
Senado bloquea a GitHub, así que la ficha se descargó una vez desde el navegador y quedó fija en
`data/historico/leyes.csv` (con su fuente y fecha por fila).

Resultados en `data/historico/metricas_periodo.csv` (mismas ventanas que la fase 1),
`proyectos_tratados.csv` (un boletín por fila) y `temas_periodo.csv`.

## Definiciones y cuidados

- **Leyes publicadas** = leyes con al menos una votación registrada en la Sala de la Cámara,
  publicadas dentro de la ventana. 2.023 leyes (N.º 19.800 a 21.857). Los 399 decretos
  (tratados internacionales y otros) se cuentan aparte y no entran como "ley".
- **Días hasta la 1.ª votación**: desde el ingreso del proyecto hasta su primera votación en la
  Sala de la Cámara. Se excluyen 4 boletines con fechas inconsistentes (votación antes del ingreso).
- **Mensaje** = proyecto presentado por el Ejecutivo; **moción** = presentado por parlamentarios.
- **Tema** = sufijo del boletín (la comisión que lo ve). Entre 21 % y 42 % de las votaciones no
  tiene boletín (proyectos de resolución, trámites): siempre se informa ese porcentaje.
- El primer año de cada periodo incluye la Ley de Presupuestos (Hacienda), que en 2026 explica casi
  la mitad de las votaciones.
