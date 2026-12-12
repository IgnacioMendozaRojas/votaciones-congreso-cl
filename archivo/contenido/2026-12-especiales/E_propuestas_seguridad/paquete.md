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
