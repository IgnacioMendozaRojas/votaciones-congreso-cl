# Especiales F, G y H (dic 2026)

Copia de `archivo/contenido/2026-12-especiales/{F_promesas,G_bolsillo,H_casa_propia}/paquete.md` del repo. CSV y script (`src/congreso/especiales_fgh.py`) en el repo. Corte: 12 dic 2026.

---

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

---

# Especial G · Tu bolsillo 2026

**Corte:** 12-dic-2026. **Reglas:** describir, no evaluar; coma decimal; orden fijo de bloques.

## Método
- **Universo:** las 36 leyes publicadas desde el 11-mar-2026 con votación en la Sala de la Cámara (paquete D2).
- **Criterio de selección:** se incluyen las leyes que cambian **directamente** ingresos o gastos de las personas (bonos, salario mínimo, precios regulados de combustibles y electricidad, impuestos o subsidios a personas).
- **Qué cambia, montos y vigencia:** según el texto de cada ley en BCN LeyChile (columna `fuente_texto`). En la Ley 21.850 se usa el calendario A4 del paquete A, que ya se había verificado contra el texto en BCN.
- **Votación:** la primera votación «General» de la Sala de la Cámara (repo), por bloque.

## G1 · Tabla principal (`G1_leyes_bolsillo.csv`)

| ley | tema | qué cambia (resumen del texto) | monto o % | desde → hasta | votación general Cámara |
|---|---|---|---|---|---|
| 21.811 | Kerosene y bono taxis | Mecanismo de impuesto o crédito para contener el precio del kerosene; aporte de hasta US$60 millones al Fondo; bono a taxis y colectivos solo para combustible | $100.000 al mes por vehículo | Kerosene: 26-mar → 30-sep-2026. Bono: desde 1-abr-2026, por 6 meses | 109-3-37 |
| 21.830 | Salario mínimo | Sube el ingreso mínimo; reajusta la asignación familiar y el subsidio familiar | $553.553 (18 a 65 años); $412.938; $356.815; SUF $22.601 | Desde 1-may-2026; reajuste por IPC desde 1-ene-2027 | 136-1-12 |
| 21.833 | Electricidad | Crea el Fondo de Estabilización de Tarifas para clientes regulados; financia el subsidio eléctrico residencial | La ley no fija un monto por hogar | Desde 31-jul-2026 | 89-34-9 |
| 21.836 | Subsidio a la tasa hipotecaria | Amplía el subsidio de hasta 60 pb de la Ley 21.748: de 50.000 a 80.000 cupos; viviendas de hasta 6.000 UF (antes 4.000) | 60 pb; 80.000 cupos | Hasta 31-may-2028 | 139-0-0 |
| 21.840 | Bono niñez | Bono único por niño o niña de hasta 13 años del 80 % más vulnerable (RSH) | $30.000 por niño | Pago desde sep-2026; incluye nacidos hasta 15-mar-2027 | 121-0-0 |
| 21.848 | Bonos taxis y pescadores | Extiende el bono de taxis de 6 a 9 meses; nuevo bono a pescadores artesanales (embarcaciones de hasta 12 m), solo para combustible | $100.000 al mes | Pescadores: oct → dic-2026 | 139-0-0 |
| 21.850 | Reconstrucción (medidas a personas) | Exención de IVA en la venta de viviendas; rebaja del impuesto a herencias y donaciones; opción para tributar arriendos de vivienda económica; facilidades de pago con la Tesorería | IVA exento; −50 % en herencias y donaciones (las que indica la ley) | IVA: dic-2026 → dic-2027. Herencias: 1-dic-2026 → 30-nov-2027. Arriendos: desde 1-ene-2027 | 90-59-1 |
| 21.857 | Gasolina y diésel | El precio de referencia de las gasolinas no puede superar el vigente al 5-nov-2026; el del diésel queda $100/litro bajo ese valor; reintegro de peajes al transporte de carga en 2027 | Diésel: −$100 por litro | 17-nov-2026 → 7-abr-2027 | 125-3-0 |

## G2 · Votación general por bloque (`G2_votacion_general_por_bloque.csv`)
Cada celda muestra Sí-No-Abstención y, entre paréntesis, la posición del bloque.

| ley | Cambio por Chile | Chile Grande y Unido | Partido de la Gente | Unidad por Chile | Verdes, Reg. y Hum. | Sin bloque |
|---|---|---|---|---|---|---|
| 21.811 | 37-0-0 (Sí) | 33-0-0 (Sí) | 14-0-0 (Sí) | 20-3-36 (Abst.) | 1-0-1 (Div.) | 4-0-0 (Sí) |
| 21.830 | 36-0-1 (Sí) | 35-0-0 (Sí) | 14-0-0 (Sí) | 47-1-9 (Sí) | 1-0-1 (Div.) | 3-0-1 (Sí) |
| 21.833 | 31-0-0 (Sí) | 31-0-1 (Sí) | 12-0-0 (Sí) | 13-31-8 (No) | 0-1-0 (No) | 2-2-0 (Div.) |
| 21.836 | 38-0-0 (Sí) | 33-0-0 (Sí) | 14-0-0 (Sí) | 49-0-0 (Sí) | 2-0-0 (Sí) | 3-0-0 (Sí) |
| 21.840 | 30-0-0 (Sí) | 29-0-0 (Sí) | 10-0-0 (Sí) | 49-0-0 (Sí) | no votó | 3-0-0 (Sí) |
| 21.848 | 35-0-0 (Sí) | 32-0-0 (Sí) | 15-0-0 (Sí) | 51-0-0 (Sí) | 2-0-0 (Sí) | 4-0-0 (Sí) |
| 21.850 | 38-0-0 (Sí) | 35-0-0 (Sí) | 14-0-0 (Sí) | 0-57-0 (No) | 0-1-1 (Div.) | 3-1-0 (Sí) |
| 21.857 | 33-1-0 (Sí) | 32-0-0 (Sí) | 12-0-0 (Sí) | 43-2-0 (Sí) | 1-0-0 (Sí) | 4-0-0 (Sí) |

## Fuera de la selección
- **Reajuste del sector público 2026–27** (18940-05): aún no es ley. Está en el paquete B.
- **Reajuste 2025–26** (Ley 21.806): se publicó el 5-feb-2026, antes del 11-mar.
- **Ley 21.816** (evasión en el transporte): cambia multas a infractores, no ingresos o gastos generales.
- **Leyes 21.818 y 21.851:** no cambian ingresos ni gastos de las personas según su texto. La 21.818 regula pensiones de sobrevivencia en casos de violencia intrafamiliar; la 21.851 trata multas sobre fertilizantes.

## Advertencias
1. **Kerosene y combustibles (21.811 y 21.857):** las leyes fijan mecanismos y topes, no un precio final. El precio de venta depende de los decretos y del mercado.
2. **Tarifas eléctricas (21.833):** el efecto en la cuenta de cada hogar depende de decretos tarifarios. La ley no lo cuantifica.
3. **Ley 21.850:** también rebaja el impuesto de primera categoría a las empresas (27 % → 23 % en 2029). Eso no es un ingreso directo de personas y queda fuera de la tabla.
4. **Votación del 21.848:** es la del segundo trámite, porque el proyecto se originó en el Senado.

---

# Especial H · Casa propia (boletín 18643-05)

**Corte:** 12-dic-2026. **Reglas:** describir, no evaluar; coma decimal; orden fijo de bloques.

## H1 · Ficha

| dato | valor | fuente |
|---|---|---|
| Nombre | Reforma al mercado de capitales y financiamiento de la casa propia | ficha del Senado |
| Iniciativa / origen | Mensaje · Cámara | ficha del Senado |
| Ingreso | 9-sep-2026 | ficha del Senado |
| Cámara (1.er trámite) | Comisión de Hacienda: informe del 26-oct. Sala: aprobado en general y en particular el 27-oct (51 votaciones) | ficha del Senado; repo |
| Senado (2.º trámite) | Cuenta del 28-oct; Comisión de Hacienda, etapa «segundo informe»; indicaciones del Ejecutivo (30-nov) y parlamentarias (1-dic). Sin votación en la Sala del Senado registrada | ficha del Senado (consulta del 12-dic) |
| Corte Suprema | Consultada el 26-oct; respondió el 4-nov | ficha del Senado |
| Urgencias | 11: 5 «suma» (9-sep a 21-oct) y 6 «discusión inmediata» (21-oct a 1-dic) | ficha del Senado |
| Días en trámite | 94 (9-sep → 12-dic) | cálculo |

## H2 · Qué propone para las personas
Según las notas oficiales de camara.cl del 9-sep, 2-oct y 27-oct-2026:
- **Fondo Nacional para la Vivienda (Fonavi):** vigencia de diez años, administrado por BancoEstado, con un aporte fiscal de hasta US$2.000 millones.
- **Créditos hipotecarios:** a 30 años, con un pie de 10 %.
- **Destinatarios:** personas naturales que compran una vivienda de uso habitacional que sea su única vivienda.
- **Ahorro para el pie:** el postulante acredita 30 meses de aportes estables y una meta de ahorro de 7 % del valor de la vivienda. El Estado aporta una bonificación complementaria de 3 % para completar el 10 %.
- **Meta del mensaje:** financiar unas 150 mil viviendas, nuevas o usadas, en cuatro años.
- **Quién administra las cuentas de ahorro:** bancos, administradoras de fondos, compañías de seguros de vida, cooperativas y cajas de compensación. La Sala **rechazó** que también pudieran hacerlo las AFP.
- **Resto del proyecto:** normas generales del mercado de capitales y de fondos que no se resumen aquí.

**[FALTA DATO]: cita textual del mensaje y del texto aprobado.** Los documentos de camara.cl (mensaje y oficio) se descargan como archivo y no se revisaron. Las cifras de arriba vienen de las notas oficiales de la Cámara, no del articulado.

## H3 · Las 51 votaciones en la Sala (27-oct-2026) · `H2_votaciones_sala.csv`, `H3_resumen_votaciones.csv`

| | Quórum simple | Quórum calificado (78 votos) | Total |
|---|---|---|---|
| Aprobadas | 31 | 3 | **34** |
| Rechazadas | 10 | 7 | **17** |
| Total | 41 | 10 | **51** |

- **Por tipo:** 2 votaciones generales y 49 particulares. Todas fueron del primer trámite.
- **Empates (Sí = No):** 1. Es la votación 90693 (numeral 6 del artículo décimo tercero, con indicación renovada): 69-69-2, quórum calificado, rechazada.
- **Rechazadas por no alcanzar los 78 votos pese a tener más Sí que No + Abstención:** 2. La 90689 salió 70-67-2 y la 90694 salió 73-65-1.
- **Las más ajustadas entre las rechazadas, sin contar el empate:**
  - 90664: 69-70-1 (calificado).
  - 90687: 69-68-2 (calificado; tuvo más Sí que No, pero quedó bajo 78).
  - 90700: 68-70-1 (calificado).
  - 90691: 70-67-3 (simple). Se rechazó porque el Sí no superó la suma de No y Abstención: 70 frente a 70.
- **Origen de las rechazadas:** casi todas son indicaciones o admisibilidades de diputados. El texto de cada una está en la columna `articulo` del CSV.

## H4 · Votación en general por bloque · votación 90654: 100 Sí · 35 No · 1 Abst. · Aprobado (quórum simple) · `H4_votacion_general_por_bloque.csv`

| bloque | a_favor | en_contra | abstencion | ausente_o_no_voto | total | posicion |
|---|---|---|---|---|---|---|
| Cambio por Chile | 37 | 0 | 0 | 1 | 38 | Sí |
| Chile Grande y Unido | 30 | 0 | 0 | 5 | 35 | Sí |
| Partido de la Gente | 14 | 0 | 0 | 1 | 15 | Sí |
| Unidad por Chile | 16 | 33 | 1 | 11 | 61 | No |
| Verdes, Regionalistas y Humanistas | 0 | 1 | 0 | 1 | 2 | No |
| Sin bloque | 3 | 1 | 0 | 0 | 4 | Sí |

## Advertencias
1. **Fuente del contenido:** H2 resume notas oficiales de la Cámara, no el texto legal. Antes de publicar cifras como «150 mil viviendas» o «US$2.000 millones» hay que contrastarlas con el mensaje o el informe financiero.
2. **AFP:** no identificamos cuál de las 51 votaciones corresponde al rechazo de la participación de las AFP. La nota de la Cámara informa el resultado, pero no el número de votación.
3. **Estado en el Senado:** la etapa «segundo informe» indica que la comisión revisa indicaciones. La ficha no registra votación en la Sala del Senado.
4. **Regla de aprobación usada en el conteo:** con quórum simple, se aprueba si Sí > No + Abstención. Con quórum calificado se necesitan 78 votos a favor.
