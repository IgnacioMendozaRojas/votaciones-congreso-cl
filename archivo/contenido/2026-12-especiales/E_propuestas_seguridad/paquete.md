# Especial E · Propuestas críticas: seguridad (ACOT)

Corte: 11 dic 2026. Formato: describir, no evaluar. Coma decimal. Orden de bloques fijo.

## 1. Qué propuso el Gobierno

- El programa de gobierno puso la seguridad como eje.
- La **Agenda contra el Crimen Organizado y el Terrorismo (ACOT)** se anunció el 5–6 de agosto de 2026. Según la prensa, tiene unos 30 proyectos y una reforma constitucional. La Tercera la desglosó en 19 proyectos ya ingresados, 9 nuevos y una reforma constitucional.
- Meta pública: despachar la ACOT antes del 25 de diciembre de 2026.

No existe una lista oficial con número de boletín por propuesta. Por eso, el cruce propuesta → boletín es nuestro. Cada fila lleva la columna `correspondencia_acot` (exacta / probable / sin confirmar).

## 2. Dónde está cada proyecto · tabla principal (`E1_seguimiento_acot.csv`)

| Propuesta | Boletín | Dónde está | Desde | Días | Urgencias (renovadas) |
|---|---|---|---|---|---|
| Uso de la fuerza (RUF) | 15805-07 | **Ley 21.849** (D.O. 16-oct); el TC declaró inadmisible el requerimiento (22-oct) | — | — | 56 (40) |
| Carrera de Carabineros | 17535-25 | Despachado · al Ejecutivo para promulgar | 04-dic | 7 | 30 (19) |
| Flagrancia | 16481-25 | **Ley 21.845** (D.O. 10-oct) | — | — | 16 (2) |
| Expulsión administrativa | 16836-06 | Despachado · control del TC | 22-oct | 50 | 58 (42) |
| Seguridad municipal | 18525-06 | Despachado · control del TC | 04-nov | 37 | 12 (9) |
| Legítima defensa en franco | 16300-07 | Senado · Com. Constitución | 11-ago | 122 | 15 (6) |
| Antiencapuchados | 18211-25 | Senado · Com. Constitución | 24-jun | 170 | 15 (7) |
| Control de identidad FF.AA. (LOC) | 18258-07 | Senado · Com. Constitución | 04-ago | 129 | 16 (8) |
| Transporte de migrantes + tráfico de migrantes | 16948-07 / 18315-07 | Senado · Com. Constitución | 06-oct | 66 | 8 (5) |
| Notificaciones por Carabineros | 15905-25 | Senado · Com. Constitución | 07-may-2024 | 583 | 37 (26) |
| Reclutamiento de menores | 17637-07 | Senado · Com. Constitución | 25-nov-2025 | 381 | 26 (20) |
| Infraestructura crítica | 16143-02 | Senado · Com. Defensa (2.º informe) | 02-ago-2023 | 1.227 | **83 (54)** |
| Explotación sexual de terceros | 18434-07 | Cámara · comisión | 08-jul | 156 | 7 (5) |
| Seguridad portuaria | 18420-25 | Senado · comisiones (2.º informe) | 07-jul | 157 | 2 (1) |
| Antibarricadas | 18584-25 | Senado · Com. Constitución | 23-sep | 79 | 10 (6) |
| Reducción de condenas | 18806-07 | Senado · Com. Constitución | 27-oct | 45 | 2 (0) |
| RC detención para expulsiones | 18314-07 | Senado · Com. Constitución (insistencia) | 07-oct | 65 | 14 (7) |
| RC de senadores (reemplazo) | 18732-07 | Senado · Com. Constitución | 07-oct | 65 | **0** |
| Atentado contra policías | 17662-07 | Senado · Com. Seguridad Pública | 01-sep | 101 | 10 (6) |
| Registros de ADN | 18585-25 | Senado · Com. Seguridad Pública (2.º informe) | 22-sep | 80 | 9 (4) |
| Control de identidad en zonas fronterizas | 15258-25 | Senado · Com. Seguridad Pública | 09-jun | 185 | 9 (4) |
| Juicio en ausencia | 18208-25 | Cámara · comisión | 30-sep | 72 | 17 (15) |
| RC del Gobierno (nuevo estado de excepción) | 18597-07 | **Retirada** (20-oct) | — | — | 2 (1) |

Resumen de los 23 proyectos identificados:

- 2 son ley (flagrancia y uso de la fuerza).
- 3 están despachados por el Congreso y esperan el TC o la promulgación.
- 1 fue retirado (la reforma constitucional del Gobierno).
- 17 siguen en trámite. **10 de esos 17 están en la Comisión de Constitución del Senado**.
- Días en la ubicación actual: mediana de 122 días para los 17 en trámite y de 100,5 para los 10 de esa comisión.
- El caso extremo es infraestructura crítica: 1.227 días en primer trámite y 83 urgencias, 54 de ellas renovadas, en dos gobiernos.

Definiciones:

- **Días**: desde la fecha de la cuenta o del hito que dejó el proyecto donde está, hasta el 11-dic-2026.
- **Urgencias**: las que registra la ficha del Senado. **Renovadas** son las que tienen fecha de retiro, que casi siempre es «retira y hace presente», es decir, el plazo venció y se volvió a poner.
- Plazos legales de cada urgencia (Ley 18.918, art. 27): simple 30 días, suma 15 días y discusión inmediata 6 días.

Fuente: ficha de tramitación del Senado, `tramitacion.senado.cl/wspublico/tramitacion.php?boletin=N` (columna `fuente`), y votaciones de la Cámara desde el repo (`data/votaciones.csv`).

**Sin boletín identificado (8):**

- Del grupo de 19 ya ingresados (5): retención migratoria (si es distinta del 18314-07), compliance del Ministerio de Seguridad, plazo de registros de telecomunicaciones, ingreso clandestino y responsabilidad penal adolescente.
  - Ingreso clandestino: hay mociones de 2023 (15855-25 y 15832-25), pero sin urgencia.
  - Responsabilidad penal adolescente: hay 7 mociones sin urgencia.
  - En ambos casos falta el boletín exacto que usa la Segpres.
- Del grupo de 9 nuevos (3 en esta lista): frontera cero / zona primaria, máquinas de azar y LOC de Gendarmería / PDI. La agencia de decomiso podría ser el 18488-07 (sin urgencia), pero no está confirmado.

## 3. Por qué no avanzan · factores observables

Esta sección no atribuye intenciones. Solo muestra qué tienen en común, según los registros oficiales, los proyectos que siguen en trámite.

1. **Concentración en una sola comisión.** 10 de los 17 proyectos en trámite esperan informe de la Comisión de Constitución del Senado, que además revisa otras materias. Seis llegaron antes del cambio de presidencia del 21 de octubre (15905, 17637, 18211, 16300, 18258 y 18584) y cuatro llegaron después. Los dos más antiguos son de mayo de 2024 y noviembre de 2025.
2. **Urgencias que vencen y se renuevan.** Infraestructura crítica acumuló 83 urgencias y 54 renovaciones. El proyecto de expulsión acumuló 58 urgencias y 42 renovaciones. El de uso de la fuerza, 56 y 40. El 1 de diciembre el Ejecutivo puso discusión inmediata (6 días) a 7 proyectos de esta lista con el mismo mensaje (507-374). Una urgencia vencida no tiene sanción automática.
3. **Quórum especial.** La reforma constitucional 18314-07 necesitaba 4/7 de la Cámara (89 de 155) y obtuvo **88 votos a favor**: quedó rechazada por 1 voto (detalle por bloque en `E2_votacion_18314_por_bloque.csv`). En la insistencia del art. 68, el Senado debe aprobarla por 2/3 de sus miembros presentes. El 18258-07 es una ley orgánica constitucional.
4. **Votaciones divididas en el origen.** Antibarricadas salió 89-41, antiencapuchados 100-36 y atentado contra policías 96-34. Votaciones así anticipan indicaciones y más debate en la segunda cámara.
5. **Controles finales.** El TC revisó o revisa cuatro proyectos: dos por control preventivo pendiente (expulsión y seguridad municipal), uno ya controlado y enviado a promulgación (carrera de Carabineros) y uno por requerimiento de 16 senadores (RUF). Ese requerimiento fue declarado inadmisible por extemporáneo, porque la ley se publicó el 16-oct, antes de su admisión. Dos proyectos pasaron por Comisión Mixta (RUF y expulsión).
6. **Cambio de estrategia en la reforma constitucional.** La reforma del Gobierno (18597-07) bajó de urgencia suma a simple el 1 de septiembre, fue retirada en octubre y la reemplazó una moción de 5 senadores (18732-07). Esa moción **no tiene urgencia** (solo el Ejecutivo puede ponerla) y no registra informe de comisión.
7. **Opiniones previas.** Infraestructura crítica tiene dos informes de la Corte Suprema (2023 y 2025). El proyecto de juicio en ausencia (18208-25) esperó a la Corte Suprema (oficio del 28 de agosto, respuesta en noviembre) y el Senado rechazó una parte (10-24-1).

## 4. Lo que dice cada lado (2–6 dic 2026)

- **Presidente Kast** (2-dic, en X): dijo que los proyectos de seguridad e inmigración están «detenidos» en la Comisión de Constitución del Senado. Agregó: «La obstrucción política no puede anteponerse a las urgencias de la ciudadanía». También pidió sesiones extraordinarias. Fuentes: Emol y CNN Chile.
- **Sen. Vlado Mirosevic (PL)**, presidente de la comisión desde el 21-oct: dijo que el Presidente «falta a la verdad». Su equipo difundió una minuta según la cual pasaron de una sesión semanal a tres. Fuentes: Emol y The Clinic.
- **El Dínamo**, con datos del registro del Senado: 14 sesiones desde el 21 de octubre, un promedio cercano a dos por semana.
- **Vocero de Gobierno (Arenas)**: dijo que el senador podría estar cumpliendo «su objetivo político». Fuente: Emol.
- **Oposición**: atribuyó el atraso a la falta de coordinación del Ejecutivo. **Pdta. del Senado Paulina Núñez (RN)**: respaldó el llamado del Gobierno. Fuente: Emol.
- **Sen. Pedro Araya (PPD)**, expresidente de la comisión: dijo que su sucesor no ha cumplido con todas las urgencias. Fuente: Emol, 6-dic.
- **Sen. Andrés Longton (RN)**: antes del 2 de diciembre ya había descartado terminar la ACOT antes de Navidad. Fuente: Emol.
- **Mirosevic (25-oct)**: sobre la reforma de los senadores, dijo que tenía «serias dudas» y que no tenía por qué suscribir un acuerdo en el que no participó. Fuente: Emol.

Nota de contraste (dato, no juicio):

- La ficha del Senado registra que los 10 proyectos llegaron a la Comisión de Constitución entre mayo de 2024 y el 27 de octubre de 2026.
- El 1 de diciembre, 5 de ellos recibieron discusión inmediata (mensaje 507-374).
- Las dos frases (la de Kast y la de Mirosevic) pueden referirse a hechos distintos: la llegada a la comisión o la urgencia. No las contrastamos como si fueran la misma afirmación.

## 5. Propuesta de piezas

- **E·P1 «¿En qué va la agenda de seguridad?»**: semáforo de los 23 proyectos (ley / despachado / en trámite / retirado), con conteo y fecha de corte.
- **E·P2 «Dónde están»**: barras horizontales con los días en la ubicación actual de los 12 proyectos en trámite, agrupados por comisión.
- **E·P3 «Urgencias que se renuevan»**: urgencias versus renovaciones. Incluye la explicación de los plazos de 30, 15 y 6 días.
- **E·P4 «Le faltó un voto»**: votación del 18314-07 (88/89) por bloque, en el orden fijo, con el quórum explicado.
- **E·P5 «Lo que dice cada lado»**: citas en paralelo, mismo tamaño y misma cantidad por lado.
- **E·P6 «Cómo leer esto»**: los 7 factores observables, sin culpables.

## 6. Advertencias

1. **El cruce ACOT → boletín es nuestro.** 18315-07 (transporte de migrantes), 18584-25, 18585-25, 16481-25 y 18314-07 (retención migratoria) son correspondencias *probables*. El 15258-25 no está confirmado como parte de la ACOT. Hay que avisar en el post que «la lista oficial no publica boletines».
2. **Corrijo un dato interno anterior:** asocié 18585-25 a «registros de telecomunicaciones», pero su título es sobre registros de ADN. El boletín de telecomunicaciones sigue sin identificar.
3. **RUF (15805-07): resuelto.** Ley 21.849, publicada en el D.O. el 16-oct. El TC declaró inadmisible el requerimiento el 22-oct (fuente: prensa; el fallo del TC debe enlazarse). La ficha del Senado sigue mostrando la etapa «Comisión Mixta», porque no se actualizó.
4. **Días en la ubicación actual ≠ días sin trabajo.** La ficha no registra en cuántas sesiones se vio cada proyecto. **[FALTA DATO]**: sesiones por proyecto (citaciones de la comisión).
5. La prensa habla de 12 o 13 proyectos en la Comisión de Constitución. Nosotros identificamos 10, más 18488-07 (decomiso) y otras mociones de senadores sin urgencia.
6. Un conteo de urgencias alto refleja el uso de un instrumento del Ejecutivo. No es una medida de atraso por sí solo.
7. El quórum de 4/7 se calculó sobre 155 diputados en ejercicio (155 con registro en esa votación).
8. Las citas de la sección 4 vienen de prensa enlazada y no se reproducen desde una fuente oficial. Deben ir atribuidas como «según Emol / The Clinic».

## 7. Complemento · votación 90083 (boletín 18314-07, 22 sep 2026)

**Resultado.** 88 Sí, 28 No, 19 abstenciones y 20 «No vota». Total: 155.
- Los totales están verificados de tres formas, que coinciden: los votos individuales del repo, los totales de `data/votaciones.csv` y el detalle de la API de la Cámara (`retornarVotacionDetalle?prmVotacionId=90083`).
- Quórum: reforma constitucional, 4/7 de los diputados en ejercicio (155) = 88,57, es decir, 89 votos. Resultado: **Rechazado**.

### 7.1 Votación por partido (formato P1) · `E3_P1_votacion_90083_por_partido.csv`

| partido | bloque | a_favor | en_contra | abstencion | ausente_o_no_voto | total | posicion |
|---|---|---|---|---|---|---|---|
| Indep. | Cambio por Chile | 2 | 0 | 0 | 0 | 2 | Si |
| PNL | Cambio por Chile | 8 | 0 | 0 | 0 | 8 | Si |
| Republicano | Cambio por Chile | 26 | 0 | 0 | 2 | 28 | Si |
| Demócratas | Chile Grande y Unido | 1 | 0 | 0 | 0 | 1 | Si |
| Evópoli | Chile Grande y Unido | 2 | 0 | 0 | 0 | 2 | Si |
| Indep. | Chile Grande y Unido | 7 | 0 | 0 | 1 | 8 | Si |
| RN | Chile Grande y Unido | 10 | 0 | 0 | 1 | 11 | Si |
| UDI | Chile Grande y Unido | 12 | 0 | 0 | 1 | 13 | Si |
| Indep. | Partido de la Gente | 1 | 0 | 0 | 0 | 1 | Si |
| PDG | Partido de la Gente | 6 | 0 | 6 | 2 | 14 | Dividido |
| DC | Unidad por Chile | 4 | 0 | 0 | 3 | 7 | Si |
| FA | Unidad por Chile | 0 | 13 | 0 | 3 | 16 | No |
| Indep. | Unidad por Chile | 3 | 4 | 5 | 1 | 13 | Dividido |
| PC | Unidad por Chile | 0 | 6 | 0 | 2 | 8 | No |
| PL | Unidad por Chile | 2 | 0 | 0 | 0 | 2 | Si |
| PPD | Unidad por Chile | 0 | 0 | 3 | 1 | 4 | Abstencion |
| PR | Unidad por Chile | 1 | 0 | 0 | 0 | 1 | Si |
| PS | Unidad por Chile | 0 | 4 | 4 | 2 | 10 | Dividido |
| FRVS | Verdes, Regionalistas y Humanistas | 1 | 0 | 0 | 0 | 1 | Si |
| Humanistas | Verdes, Regionalistas y Humanistas | 0 | 1 | 0 | 0 | 1 | No |
| Indep. | Sin bloque | 1 | 0 | 1 | 0 | 2 | Dividido |
| PCCH | Sin bloque | 1 | 0 | 0 | 1 | 2 | Si |
| **Total** | | **88** | **28** | **19** | **20** | **155** | |

- **Posición**: la opción que reúne más del 50 % de los votos emitidos del grupo (Sí, No o Abstención). Si ninguna lo logra, «Dividido».
- **Partido y bloque**: los vigentes de cada diputado según los datos del repo. Los independientes se separan por bloque.

### 7.2 ¿Qué hay dentro de «No vota»? · `E4_no_vota_90083_desglose.csv`
- La API de la votación no informa pareos: no hay campo para ellos, y `TotalDispensado` vale 0. Si hubo pareos, la API no permite verlos.
- Los 20 «No vota» se cruzaron con la asistencia de la sesión 68 (ordinaria, 22-sep, de 10:02 a 13:37; la votación fue a las 13:00). Fuente: `data/asistencia/2026.csv`, API de la Cámara.

| categoría (asistencia de la sesión) | Cambio por Chile | Chile Grande y Unido | Partido de la Gente | Unidad por Chile | Sin bloque | Total |
|---|---|---|---|---|---|---|
| Presente en la sesión, sin voto registrado | 0 | 0 | 1 | 4 | 0 | 5 |
| Licencia médica (art. 42) | 0 | 1 | 1 | 3 | 0 | 5 |
| Permiso especial de Comités Parlamentarios | 1 | 1 | 0 | 3 | 0 | 5 |
| Impedimento grave (art. 42) | 0 | 0 | 0 | 1 | 1 | 2 |
| Actividad oficial con el Presidente de la República (art. 9) | 1 | 0 | 0 | 1 | 0 | 2 |
| Ausente sin justificación registrada | 0 | 1 | 0 | 0 | 0 | 1 |
| **Total** | **2** | **3** | **2** | **12** | **1** | **20** |

Verdes, Regionalistas y Humanistas no tiene diputados en «No vota».

Resumen: 15 de los 20 estaban ausentes de la sesión con una justificación registrada, 1 estaba ausente sin justificación y 5 estaban presentes en la sesión pero sin voto registrado. «Presente en la sesión» no significa que estuviera en la Sala al momento de votar. El CSV no incluye nombres.

### 7.3 Qué cambiaba en el art. 19 N° 7, letra c) (cita textual)
Fuentes:
- **Texto vigente:** Constitución Política, texto de BCN LeyChile (`leychile.cl/Consulta/obtxml?opt=7&idNorma=242302`, versión del 6-abr-2026).
- **Mensaje y texto aprobado:** Informe de la Comisión de Constitución de la Cámara, boletín 18.314-07, fechado el 9-sep-2026 (camara.cl, `verDoc.aspx?prmID=28238&prmTIPO=INFORMEPLEY`). El informe transcribe el texto del mensaje en su sección II.

**Párrafo segundo de la letra c)**

| Versión | Texto |
|---|---|
| Vigente | «Si la autoridad hiciere arrestar o detener a alguna persona, deberá, dentro de las cuarenta y ocho horas siguientes, dar aviso al juez competente, poniendo a su disposición al afectado. El juez podrá, por resolución fundada, ampliar este plazo hasta por cinco días, y hasta por diez días, en el caso que se investigaren hechos calificados por la ley como conductas terroristas.» |
| Mensaje (8-jun-2026) | Sin cambios. |
| Aprobado por la comisión (9-sep-2026) | Intercala, a continuación de «conductas terroristas», la frase: «o cuando la detención tenga por objeto permitir que se solicite la detención previa de la persona detenida o se inicie un procedimiento de extradición pasiva». Esta frase entró como indicación del Ejecutivo. |

**Párrafo final de la letra c)**

| Versión | Texto |
|---|---|
| Vigente | «Este lapso de cuarenta y ocho horas no se considerará para efectos de materialización de expulsiones administrativas. En este último caso, corresponderá a la ley fijar el plazo máximo, el que no podrá, en todo caso, exceder de cinco días corridos;» |
| Mensaje (8-jun-2026) | «Este lapso de cuarenta y ocho horas no se considerará para efectos de la materialización de expulsiones administrativas. Corresponderá a la ley fijar el plazo máximo, el que no podrá ser inferior a cinco ni superior a sesenta días corridos, renovable por sesenta días hasta por dos veces consecutivas, lo que deberá ordenarse fundadamente. La ley contendrá mecanismos de impugnación judicial para las renovaciones.» |
| Aprobado por la comisión y votado en la Sala | «El plazo de cuarenta y ocho horas no será aplicable tratándose de la materialización de expulsiones administrativas. Corresponderá a la ley fijar el plazo máximo, el cual no podrá ser inferior a cinco ni superior a treinta días corridos. El plazo podrá renovarse hasta por tres veces consecutivas, por un período igual o inferior al anteriormente decretado, cuando sea estrictamente necesario para asegurar la ejecución de una medida de expulsión. La renovación deberá ser autorizada judicialmente, en los casos y en la forma que determine la ley, previa solicitud fundada de la autoridad administrativa.» |

**Artículo transitorio aprobado (disposición quincuagésima séptima):** «El Presidente de la República deberá enviar al Congreso Nacional, dentro de los seis meses siguientes a la publicación de esta reforma al literal c) del numeral 7° del artículo 19, un proyecto de ley que adecúe la ley N° 21.325, de Migración y Extranjería y la Ley N° 19.696, que establece el Código Procesal Penal, a lo dispuesto en ella.»

**Lo que cambia, en cifras (sin evaluar)**
- Plazo máximo que puede fijar la ley:
  - Vigente: hasta 5 días.
  - Mensaje: de 5 a 60 días, renovable 2 veces por 60 días cada vez.
  - Texto votado: de 5 a 30 días, renovable hasta 3 veces por un período igual o menor.
- Máximo teórico, sumando las renovaciones:
  - Mensaje: 60 + 2 × 60 = 180 días.
  - Texto votado: 30 + 3 × 30 = 120 días.
  - Es un cálculo nuestro a partir del texto. La ley de implementación podría fijar menos.
- Control judicial de las renovaciones:
  - Mensaje: «mecanismos de impugnación judicial».
  - Texto votado: «autorizada judicialmente».

**Datos del informe**
- Votación en general en la comisión: 9 a favor, 3 en contra y 1 abstención.
- Diputada informante: Lorena Fries.
- Hubo reservas de constitucionalidad.
- La comisión trató el proyecto en 7 sesiones, entre el 7 de julio y el 9 de septiembre de 2026.
- El informe registra un pareo en la comisión. No hay datos de pareos en la Sala.

**Fe de erratas de prensa (contexto):** un medio informó «60 días» como el plazo rechazado. Esa cifra corresponde al mensaje; la Sala votó el texto de la comisión, con 30 días.

### 7.4 Estado de la insistencia (art. 68) · ficha del Senado, consulta del 12-dic-2026
- 22-sep: la Cámara rechaza la idea de legislar y envía el oficio N° 21.588 al Presidente (art. 68).
- 06-oct: se da cuenta del oficio con el que el Presidente pide que el proyecto pase al Senado.
- 07-oct: se da cuenta en el Senado y el proyecto pasa a la **Comisión de Constitución, Legislación, Justicia y Reglamento**.
- Urgencia actual: discusión inmediata. Mensajes en el Senado: 412-374 (27-oct), 452-374 (10-nov), 470-374 (18-nov), 483-374 (24-nov) y 507-374 (1-dic).
- **Sin votación en el Senado.** Etapa: «Insistencia / Informe de comisión». Al 12-dic suma 66 días desde la cuenta del 7-oct.
- Lo que sigue según la nota de la Cámara: el Senado debe aprobarlo por 2/3. Si lo aprueba, vuelve a la Cámara, que solo puede rechazarlo con los 2/3 de sus miembros presentes.

### 7.5 Contexto: otras reformas constitucionales en la Sala desde el 11-mar-2026
- En los datos del repo, desde el 11-mar-2026 **la única votación con quórum de reforma constitucional en la Sala es la 90083**. Fue rechazada por no alcanzar el quórum: 1 de 1.
- Antes del periodo, el 19-ene-2026 (legislatura anterior), la reforma constitucional 18032-07 (Gendarmería) tuvo 4 votaciones: 2 aprobadas y 2 rechazadas. Las rechazadas no lo fueron por quórum: una salió 50-53 y la otra 54-54.
- Contexto más amplio: desde el 11-mar, **11 votaciones de proyectos de ley fueron rechazadas pese a tener más votos Sí que No + Abstención**, porque exigían un quórum especial. Son 10 de quórum calificado y 1 de reforma constitucional. Proyectos: 17690-07, 17522-12, 18216-05, 18525-06, 18314-07, 18643-05 (2) y 18702-05 (4).

### 7.6 Advertencias del complemento
- El quórum de 4/7 se calcula sobre los diputados en ejercicio en cada fecha. El 19-ene-2026 una votación de reforma constitucional se aprobó con 88 votos, lo que es consistente con menos de 155 en ejercicio ese día. Lo dejamos sin verificar.
- **Inconsistencia detectada (no corregida aquí).** `analysis.bloques_orden()`, que usan los paquetes A y B para ordenar sus tablas P1, devuelve el orden inverso al fijo (empieza por Unidad por Chile y termina en Cambio por Chile). Por eso las tablas A3 ya publicadas en el paquete A empiezan por Unidad por Chile. Esta tabla E3 usa el orden fijo correcto. Hay que decidir si se corrige la función.
