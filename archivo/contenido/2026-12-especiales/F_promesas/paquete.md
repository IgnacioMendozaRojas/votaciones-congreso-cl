# Especial F · Promesas en el Congreso

**Corte:** 12-dic-2026. **Reglas:** describir, no evaluar; coma decimal; orden fijo de bloques.

## Base y método
- **Documento:** programa «La fuerza del cambio. Bases programáticas», inscrito en el Servel: https://www.servel.cl/wp-content/uploads/2025/09/JOSE-ANTONIO-KAST-RIST.pdf (38 páginas).
- **Páginas:** las citas indican la página física del PDF.
- **Texto:** el PDF tiene la codificación de texto dañada, así que se transcribió por OCR (tesseract, español). Las citas son breves y conviene verificarlas contra el PDF antes de publicarlas.
- **Criterio de selección:** solo promesas que **requieren una ley** (nueva ley, reforma legal o constitucional, impuestos, tipos penales). Quedan fuera las medidas administrativas, de gestión o presupuestarias, como planes, protocolos, «derogar trámites» o el cierre fronterizo físico.
- **Correspondencia promesa–boletín:**
  - **exacta**: el proyecto se refiere a la misma medida.
  - **probable**: el proyecto trata la materia, pero el alcance no coincide del todo o no se verificó artículo por artículo.
  - **sin proyecto identificado**: no se encontró un proyecto en las listas de mensajes y mociones de la API de la Cámara ni en la ficha del Senado.
- **Estado, urgencias y fechas:** ficha del Senado (`tramitacion.senado.cl/wspublico`), consulta del 11 y 12-dic-2026.
- **Días en trámite:** desde el ingreso hasta la publicación de la ley o hasta el corte.
- **Votación principal en la Cámara:** primera votación «General» en la Sala según los datos del repo (desde ene-2026). Si no hay, la primera votación registrada.
- **No se usaron balances de terceros** (ni del Gobierno ni de la oposición) como base.

## F1 · Tabla principal (`F1_promesas_legislativas.csv`)

| id | promesa (cita breve, p. PDF) | boletín | corresp. | estado | días | urg. | votación principal Cámara |
|---|---|---|---|---|---|---|---|
| F01 | «tipificación del delito de migración irregular» (p. 21) | 15855-25; 15832-25 | probable | En trámite, 1.er trámite, sin urgencia | 1.340 | 0 | sin votación en Sala |
| F02 | «limitaremos el envío de remesas de dinero al exterior» (p. 21) | — | sin proyecto | — | — | — | — |
| F03 | «respaldo político y jurídico […] para el uso legítimo de la fuerza» (p. 21) | 15805-07 | probable | Ley 21.849 | 1.285 | 56 | 111-23-5 (Comisión Mixta) |
| F04 | «respaldo jurídico […] durante estados de excepción» (p. 21) | 18258-07 | probable | Senado · Com. Constitución | 208 | 16 | 119-27-0 |
| F05 | «protección de infraestructura crítica» (p. 21) | 16143-02 | probable | Senado · Com. Defensa | 1.228 | 83 | sin votación en Sala de la Cámara |
| F06 | «delito de pertenencia a una organización criminal» (p. 22) | 18488-07 | probable | Senado · Com. Constitución, sin urgencia | 144 | 0 | — |
| F07 | «decomisaremos sus bienes» (p. 22) | 18488-07 | probable | Senado · Com. Constitución, sin urgencia | 144 | 0 | — |
| F08 | «marco legal […] actividad de inteligencia» (p. 22) | — | sin proyecto | — | — | — | — |
| F09 | «régimen especial de aislamiento […] para líderes criminales» (p. 22) | 18732-07 | probable | Senado · Com. Constitución, sin urgencia | 66 | 0 | — |
| F10 | «reformas necesarias para proteger a la comunidad escolar» (p. 22) | 18156-04 | exacta | Ley 21.827 | 127 | 8 | 103-43-3 |
| F11 | «persecución penal de quienes involucran a niños en delitos» (p. 22) | 17637-07 | probable | Senado · Com. Constitución | 543 | 26 | votada antes de 2026 |
| F12 | «Estatuto de víctimas» (p. 23) | 18709-07 | probable | Ley 21.854 | 39 | 5 | 122-13-0 |
| F13 | «rebaja […] impuesto corporativo […] del actual 27% al 23%» (p. 27) | 18216-05 | exacta | Ley 21.850 | 178 | 10 | 90-59-1 |
| F14 | «Eliminaremos el impuesto a las ganancias de capital […] baja presencia bursátil» (p. 27) | 18216-05 | probable | Ley 21.850 | 178 | 10 | 90-59-1 |
| F15 | «un nuevo estatuto de inversión» (p. 27) | 18216-05 | probable | Ley 21.850 | 178 | 10 | 90-59-1 |
| F16 | «esa tasa de 23% hasta 20% […] empresas que contraten» (p. 27) | — | sin proyecto | — | — | — | — |
| F17 | «impuesto negativo al ingreso» (p. 28) | — | sin proyecto | — | — | — | — |
| F18 | «mantención del impuesto de 12,5%» (p. 28) | — | sin proyecto [FALTA DATO] | — | — | — | — |
| F19 | «legislación laboral moderna […] adaptabilidad laboral» (p. 28) | 18478-13 | exacta | Cámara · Com. Trabajo | 144 | 11 | sin votación en Sala |
| F20 | «Terminaremos con el préstamo de las personas al Estado» (p. 29) | — | sin proyecto | — | — | — | — |
| F21 | «No más tómbola» (p. 35) | 18389-04 | probable | Senado · Com. Educación, urgencia retirada el 2-dic | 172 | 14 | 111-28-1 |
| F22 | «Sala Cuna Universal con cargo al Estado» (p. 36) | 14782-13 | probable | Despachado (30-nov); aprobación presidencial | 1.803 | 39 | 132-0-12 (2.º trámite) |
| F23 | «subvención escolar para jardines infantiles» (p. 36) | — | sin proyecto | — | — | — | — |
| F24 | «Eliminaremos progresivamente las contribuciones a la primera vivienda» (p. 37) | 18216-05 | probable (parcial) | Ley 21.850 | 178 | 10 | 90-59-1 |
| F25 | «viviendas de clase media en zonas cercanas a corredores de Metro» (p. 37) | — | sin proyecto | — | — | — | — |

**Conteo de las 25 promesas legislativas.** Cuatro promesas (F13, F14, F15 y F24) corresponden a la misma Ley 21.850. F06 y F07 comparten el boletín 18488-07.

| situación | filas (promesas) |
|---|---|
| Ley publicada o despachada | 8 (F03, F10, F12, F13, F14, F15, F22, F24) |
| En trámite | 9 (F01, F04, F05, F06, F07, F09, F11, F19, F21) |
| Sin proyecto identificado | 8 (F02, F08, F16, F17, F18, F20, F23, F25) |

## F2 · Votación principal por bloque (`F2_votacion_principal_por_bloque.csv`)
Formato P1: a favor, en contra, abstención, ausente o no votó, total y posición. Los bloques van en el orden fijo. Hay una fila por bloque para cada promesa con votación en la Sala de la Cámara.

## Contexto atribuido (no es base del paquete)
- F20: la subsecretaria de Previsión Social dijo del «Chao préstamo» que «no es prioridad en este momento» (Emol, 5-jul-2026).

## Advertencias
1. **Citas por OCR.** Hay que verificar cada cita contra el PDF del Servel antes de publicarla.
2. **Ley 21.850.** Para F14, F15 y F24 la correspondencia se basa en las materias que BCN asigna a la ley y en el art. 107 de la LIR. El artículo exacto no se transcribió, porque el texto web de BCN se carga parcialmente.
3. **Proyectos del gobierno anterior.** F03 (2023), F05 (2023) y F22 (2022) se ingresaron antes del 11-mar-2026. La fila los vincula a la promesa por su materia, no por quién los presentó.
4. **Votación principal.** Para F03 es la de Comisión Mixta, porque la votación en general fue en 2023 y está fuera del rango del repo. Para F05 y F11 no hay votación en la Sala de la Cámara dentro del repo.
5. **Cobertura de la búsqueda.** «Sin proyecto identificado» significa que no se encontró en las listas consultadas. No descarta que exista una moción parlamentaria con otro nombre.
