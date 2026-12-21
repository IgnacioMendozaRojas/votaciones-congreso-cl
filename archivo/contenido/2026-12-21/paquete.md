# Paquete de contenido Cívico · semana 2026-12-15 → 2026-12-21

Ritmo sugerido: 1 carrusel 'La votación de la semana' + 1 pieza extra (Ojo al dato o Explicado simple) + historias 3–4 días.

Reglas: Hechos primero, opinión nunca · Cifras concretas, no adjetivos · Fuente visible en la pieza · Votos completos: a favor, en contra, abstención, no votó · Mismo formato para todos los sectores · Votos y sectores en escala neutra de grises (a favor = mayor contraste), siempre rotulados · El único tono en un gráfico es 'foco' (rosa), para UNA persona o ítem, nunca un sector · Oxblood solo en bloques (portadas, chips, resaltador), nunca dentro de los datos · Máx. ~40 palabras por lámina · Cerrar con una pregunta

## P1 · La votación de la semana (carrusel 6 láminas)

**Titular sugerido:** Rechazado 54 a 63

- Lámina 1: rol: portada · antetitulo: VOTACIÓN · CÁMARA · 15 DE DICIEMBRE DE 2026 · titular: Rechazado 54 a 63 · bajada: Familia: Fortalece el ejercicio de la responsabilidad parental
- Lámina 2: rol: qué se votó · texto: La Cámara votó el proyecto «Fortalece el ejercicio de la responsabilidad parental» (boletín 18378-18). En simple: primer paso: se vota en la cámara donde ingresó.
- Lámina 3: rol: el resultado · texto: 54 a favor, 63 en contra, 13 abstenciones y 25 que no votaron. Resultado: rechazado. · grafico: barra de votación o hemiciclo con los 4 estados en escala neutra (componentes BarraVotacion / Hemiciclo del sistema de diseño)
- Lámina 4: rol: quién votó qué · texto: Así votó cada partido. · datos: P1_votacion_por_partido.csv · grafico: una barra por partido (a favor · en contra · abstención · ausente), mismo orden y escala para todos
- Lámina 5: rol: qué sigue · texto: El proyecto sigue su tramitación. Revisa en qué va en la ficha oficial. · nota_editorial: Completar con el paso siguiente real leyendo la tramitación (ver fuente).
- Lámina 6: rol: tu turno · texto: ¿Tú cómo habrías votado y por qué? Te leemos en los comentarios.

**Cifras:** a_favor: 54 · en_contra: 63 · abstencion: 13 · ausente_o_no_voto: 25 · resultado: Rechazado · quorum: Quórum Simple · boletin: 18378-18 · votacion_id: 91924 · fecha: 2026-12-15

**Datos para el gráfico:** P1_votacion_por_partido.csv

**Caption (borrador):**

```
Rechazado 54 a 63: Fortalece el ejercicio de la responsabilidad parental.

Votaron a favor en mayoría: DC, FA, Indep., PC, PL, PPD, PR, PS, FRVS, Humanistas. En contra en mayoría: PNL, Republicano, Demócratas, Evópoli, RN, UDI, PCCH.

¿Tú cómo habrías votado y por qué?

Fuente: camara.cl · 15 de diciembre de 2026
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion=91924 · https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=18378-18

**Verificar antes de publicar:**

- El nombre del proyecto viene de la API: reescríbelo en lenguaje simple después de leer la ficha.
- Mostrar los 4 estados del voto (a favor, en contra, abstención, ausente) para todos los partidos.
- Lámina 'qué sigue': confirmar el próximo paso en la tramitación oficial antes de publicar.

## P2a · Ojo al dato (post único)

**Titular sugerido:** Felix Elliot Bugueño (FA) votó distinto a su partido 13 veces

**Cifra protagonista:** 13

**Contexto:** 59% de sus votos en votaciones disputadas del periodo

- Lámina 1: antetitulo: OJO AL DATO · 21 DE DICIEMBRE DE 2026 · cifra: 13 · texto: Felix Elliot Bugueño (FA) votó distinto a su partido 13 veces · nota: 59% de sus votos en votaciones disputadas del periodo

**Caption (borrador):**

```
Felix Elliot Bugueño (FA) votó distinto a su partido 13 veces.

59% de sus votos en votaciones disputadas del periodo

¿Te sorprende? Cuéntanos por qué.

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl · sitio: diputado/1114.html

**Verificar antes de publicar:**

- Hallazgo automático: verifica la cifra en la fuente enlazada antes de publicar.
- Dar contexto: un dato aislado puede sugerir más de lo que muestra.

## P2b · Ojo al dato (post único)

**Titular sugerido:** Chile Grande y U. se dividió: 4 votaron a favor y 5 en contra en Proyecto de Resolución N° 158

**Cifra protagonista:** 4

**Contexto:** Cohesión del bloque en esa votación: 0.11

- Lámina 1: antetitulo: OJO AL DATO · 21 DE DICIEMBRE DE 2026 · cifra: 4 · texto: Chile Grande y U. se dividió: 4 votaron a favor y 5 en contra en Proyecto de Resolución N° 158 · nota: Cohesión del bloque en esa votación: 0.11

**Caption (borrador):**

```
Chile Grande y U. se dividió: 4 votaron a favor y 5 en contra en Proyecto de Resolución N° 158.

Cohesión del bloque en esa votación: 0.11

¿Te sorprende? Cuéntanos por qué.

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl · sitio: hallazgos.html

**Verificar antes de publicar:**

- Hallazgo automático: verifica la cifra en la fuente enlazada antes de publicar.
- Dar contexto: un dato aislado puede sugerir más de lo que muestra.

## P2c · Ojo al dato (post único o carrusel corto)

**Titular sugerido:** Un proyecto tarda 311 días en llegar a votarse

**Cifra protagonista:** 311 días

**Contexto:** Es la mediana entre que un proyecto ingresa y su primera votación en la Sala de la Cámara. El tema más lento: Defensa (1721 días).

- Lámina 1: antetitulo: OJO AL DATO · TRAMITACIÓN · cifra: 311 · texto: días tarda, en mediana, un proyecto en llegar a votarse en la Sala.
- Lámina 2: texto: Por tema: · datos: P2c_dias_a_sala_por_tema.csv · grafico: barras horizontales, misma escala

**Datos para el gráfico:** P2c_dias_a_sala_por_tema.csv

**Caption (borrador):**

```
311 días: eso tarda, en mediana, un proyecto desde que ingresa hasta que la Sala lo vota por primera vez. El tema más lento es Defensa.

¿Qué proyecto crees que debería avanzar más rápido?

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl (proyectos y votaciones)

**Verificar antes de publicar:**

- Solo cuenta proyectos que ya tuvieron votación en Sala: los que nunca llegan no están (el tiempo real es mayor).
- Mediana, no promedio: explicar 'la mitad tarda más'.

## P3 · ¿Y mi diputado? (carrusel o historia)

**Titular sugerido:** Distrito 25: así votan tus diputados

- Lámina 1: antetitulo: ¿Y MI DIPUTADO? · DISTRITO 25 · titular: Distrito 25 · bajada: Los Lagos. Fresia, Frutillar, Llanquihue, Los Muermos, Osorno, Puerto Octay, Puerto Varas, Purranque, Puyehue, Río Negro, San Juan de la Costa, San Pablo
- Lámina 2: texto: Son 4 diputados. Su participación en votaciones, asistencia y cuántas veces votaron distinto a su partido. · datos: P3_distrito.csv · grafico: tabla o barras, mismas métricas y escala para cada uno
- Lámina 3: texto: ¿Cómo votó cada uno en la votación de la semana? · datos: P3_distrito.csv (columna voto_en_votacion_de_la_semana)
- Lámina 4: texto: ¿Es tu distrito? Revisa la ficha completa de tus diputados en el link de la bio.

**Cifras:** distrito: 25 · region: Los Lagos · diputados: 4

**Datos para el gráfico:** P3_distrito.csv

**Caption (borrador):**

```
Distrito 25 (Los Lagos): 4 diputados. Participación, asistencia y cómo votaron esta semana.

Cada semana revisamos un distrito distinto, con las mismas métricas para todos.

¿Quieres que revisemos el tuyo?

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl (votaciones, asistencia, fichas)

**Verificar antes de publicar:**

- Mismo formato y escala para todos los diputados del distrito (regla de imparcialidad).
- Si se destaca a un diputado, usar 'foco' (rosa) solo para él; el resto en la escala neutra.
- Sin fotos de parlamentarios: nombre, partido y distrito en texto.
- Una ausencia puede estar justificada (licencia, misión oficial): no presentarla como falta sin ese matiz.

## P4 · Explicado simple (carrusel)

**Titular sugerido:** ¿Qué es el proyecto de constitución y justicia que se votó esta semana?

- Lámina 1: antetitulo: EXPLICADO SIMPLE · BOLETÍN 15589-07 · titular: Modifica la ley N°20.084, que establece un sistema de responsabilidad de los adolescentes por infracciones a…
- Lámina 2: texto: Lo presentó 10 diputados (moción) de 2 bloques distintos. Tema: Constitución y justicia.
- Lámina 3: texto: Ingresó hace tiempo: tardó 1463 días en llegar a votarse en la Sala.
- Lámina 4: texto: Lleva 14 votaciones en la Sala. Estado: en tramitación. · datos: P4_votaciones_proyecto.csv
- Lámina 5: rol: qué cambia para ti · texto: [COMPLETAR leyendo el proyecto: qué cambia en la vida diaria y a quién afecta]

**Cifras:** boletin: 15589-07 · votaciones: 14 · dias_a_sala: 1463 · iniciativa: Moción · estado: en tramitación

**Datos para el gráfico:** P4_votaciones_proyecto.csv

**Caption (borrador):**

```
Modifica la ley N°20.084, que establece un sistema de responsabilidad de los adolescentes por infracciones a…: qué es, quién lo presentó y en qué va.

¿Qué otro proyecto quieres que expliquemos?

Fuente: camara.cl · senado.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=15589-07 · https://www.bcn.cl/leyfacil (si ya es ley)

**Verificar antes de publicar:**

- La lámina 'qué cambia para ti' NO se puede generar con datos: requiere leer el proyecto.
- Explicar sin evaluar: qué hace, no si es bueno o malo.

## P5 · Tu turno (historias con encuesta)

**Titular sugerido:** ¿Tú cómo habrías votado?

- Encuesta: ¿Tú cómo habrías votado? Familia: Fortalece el ejercicio de la responsabilidad parental → A favor / En contra (respuesta real: Rechazado 54–63)
- Encuesta: ¿Lo sabías? → Sí / No (dato: Felix Elliot Bugueño (FA) votó distinto a su partido 13 veces)

**Fuente:** camara.cl

**Verificar antes de publicar:**

- Publicar la respuesta real en la historia siguiente, con la fuente.
