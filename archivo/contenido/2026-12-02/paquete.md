# Paquete de contenido Cívico · semana 2026-11-26 → 2026-12-02

Ritmo sugerido: 1 carrusel 'La votación de la semana' + 1 pieza extra (Ojo al dato o Explicado simple) + historias 3–4 días.

Reglas: Hechos primero, opinión nunca · Cifras concretas, no adjetivos · Fuente visible en la pieza · Votos completos: a favor, en contra, abstención, no votó · Mismo formato para todos los sectores · Votos y sectores en escala neutra de grises (a favor = mayor contraste), siempre rotulados · El único tono en un gráfico es 'foco' (rosa), para UNA persona o ítem, nunca un sector · Oxblood solo en bloques (portadas, chips, resaltador), nunca dentro de los datos · Máx. ~40 palabras por lámina · Cerrar con una pregunta

## P1 · La votación de la semana (carrusel 6 láminas)

**Titular sugerido:** Aprobado 121 a 11

- Lámina 1: rol: portada · antetitulo: VOTACIÓN · CÁMARA · 1 DE DICIEMBRE DE 2026 · titular: Aprobado 121 a 11 · bajada: Vivienda: Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepcional de regularización de viviendas y…
- Lámina 2: rol: qué se votó · texto: La Cámara votó el proyecto «Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepcional de regularización de viviendas y…» (boletín 18189-14). En simple: tercer paso: la cámara de origen vota los cambios que hizo la otra.
- Lámina 3: rol: el resultado · texto: 121 a favor, 11 en contra, 4 abstenciones y 19 que no votaron. Resultado: aprobado. · grafico: barra de votación o hemiciclo con los 4 estados en escala neutra (componentes BarraVotacion / Hemiciclo del sistema de diseño)
- Lámina 4: rol: quién votó qué · texto: Así votó cada partido. · datos: P1_votacion_por_partido.csv · grafico: una barra por partido (a favor · en contra · abstención · ausente), mismo orden y escala para todos
- Lámina 5: rol: qué sigue · texto: El proyecto sigue su tramitación. Revisa en qué va en la ficha oficial. · nota_editorial: Completar con el paso siguiente real leyendo la tramitación (ver fuente).
- Lámina 6: rol: tu turno · texto: ¿Tú cómo habrías votado y por qué? Te leemos en los comentarios.

**Cifras:** a_favor: 121 · en_contra: 11 · abstencion: 4 · ausente_o_no_voto: 19 · resultado: Aprobado · quorum: Quórum Simple · boletin: 18189-14 · votacion_id: 91794 · fecha: 2026-12-01

**Datos para el gráfico:** P1_votacion_por_partido.csv

**Caption (borrador):**

```
Aprobado 121 a 11: Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepcional de regularización de viviendas y….

Votaron a favor en mayoría: DC, Indep., PC, PL, PPD, PR, PS, Humanistas, PDG, Demócratas, Evópoli, RN, UDI, PNL, Republicano, PCCH. En contra en mayoría: FA. No votaron: FRVS.

¿Tú cómo habrías votado y por qué?

Fuente: camara.cl · 1 de diciembre de 2026
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion=91794 · https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=18189-14

**Verificar antes de publicar:**

- El nombre del proyecto viene de la API: reescríbelo en lenguaje simple después de leer la ficha.
- Mostrar los 4 estados del voto (a favor, en contra, abstención, ausente) para todos los partidos.
- Lámina 'qué sigue': confirmar el próximo paso en la tramitación oficial antes de publicar.

## P2a · Ojo al dato (post único)

**Titular sugerido:** Rechazado por solo 1 voto: Proyecto de Resolución N° 154 (66–65)

**Cifra protagonista:** 1

**Contexto:** Proyecto de Resolución · 02-12

- Lámina 1: antetitulo: OJO AL DATO · 2 DE DICIEMBRE DE 2026 · cifra: 1 · texto: Rechazado por solo 1 voto: Proyecto de Resolución N° 154 (66–65) · nota: Proyecto de Resolución · 02-12

**Caption (borrador):**

```
Rechazado por solo 1 voto: Proyecto de Resolución N° 154 (66–65).

Proyecto de Resolución · 02-12

¿Te sorprende? Cuéntanos por qué.

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl · sitio: hallazgos.html

**Verificar antes de publicar:**

- Hallazgo automático: verifica la cifra en la fuente enlazada antes de publicar.
- Dar contexto: un dato aislado puede sugerir más de lo que muestra.

## P2b · Ojo al dato (post único)

**Titular sugerido:** Más votos a favor (75) que en contra (69), y aun así se rechazó: Acusación constitucional

**Cifra protagonista:** 75

**Contexto:** Quórum simple: 75 a favor no superaron a 69 en contra + 9 abstenciones. En la práctica, la abstención pesó como un voto en contra.

- Lámina 1: antetitulo: OJO AL DATO · 2 DE DICIEMBRE DE 2026 · cifra: 75 · texto: Más votos a favor (75) que en contra (69), y aun así se rechazó: Acusación constitucional · nota: Quórum simple: 75 a favor no superaron a 69 en contra + 9 abstenciones. En la práctica, la abstención pesó como un voto en contra.

**Caption (borrador):**

```
Más votos a favor (75) que en contra (69), y aun así se rechazó: Acusación constitucional.

Quórum simple: 75 a favor no superaron a 69 en contra + 9 abstenciones. En la práctica, la abstención pesó como un voto en contra.

¿Te sorprende? Cuéntanos por qué.

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl · sitio: hallazgos.html

**Verificar antes de publicar:**

- Hallazgo automático: verifica la cifra en la fuente enlazada antes de publicar.
- Dar contexto: un dato aislado puede sugerir más de lo que muestra.

## P2c · Ojo al dato (post único o carrusel corto)

**Titular sugerido:** Un proyecto tarda 326 días en llegar a votarse

**Cifra protagonista:** 326 días

**Contexto:** Es la mediana entre que un proyecto ingresa y su primera votación en la Sala de la Cámara. El tema más lento: Defensa (1721 días).

- Lámina 1: antetitulo: OJO AL DATO · TRAMITACIÓN · cifra: 326 · texto: días tarda, en mediana, un proyecto en llegar a votarse en la Sala.
- Lámina 2: texto: Por tema: · datos: P2c_dias_a_sala_por_tema.csv · grafico: barras horizontales, misma escala

**Datos para el gráfico:** P2c_dias_a_sala_por_tema.csv

**Caption (borrador):**

```
326 días: eso tarda, en mediana, un proyecto desde que ingresa hasta que la Sala lo vota por primera vez. El tema más lento es Defensa.

¿Qué proyecto crees que debería avanzar más rápido?

Fuente: camara.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** camara.cl (proyectos y votaciones)

**Verificar antes de publicar:**

- Solo cuenta proyectos que ya tuvieron votación en Sala: los que nunca llegan no están (el tiempo real es mayor).
- Mediana, no promedio: explicar 'la mitad tarda más'.

## P3 · ¿Y mi diputado? (carrusel o historia)

**Titular sugerido:** Distrito 22: así votan tus diputados

- Lámina 1: antetitulo: ¿Y MI DIPUTADO? · DISTRITO 22 · titular: Distrito 22 · bajada: Araucanía. Angol, Collipulli, Curacautín, Ercilla, Galvarino, Lautaro, Lonquimay, Los Sauces, Lumaco, Melipeuco, Perquenco, Purén, Renaico, Traiguén, Victoria, Vilcún
- Lámina 2: texto: Son 4 diputados. Su participación en votaciones, asistencia y cuántas veces votaron distinto a su partido. · datos: P3_distrito.csv · grafico: tabla o barras, mismas métricas y escala para cada uno
- Lámina 3: texto: ¿Cómo votó cada uno en la votación de la semana? · datos: P3_distrito.csv (columna voto_en_votacion_de_la_semana)
- Lámina 4: texto: ¿Es tu distrito? Revisa la ficha completa de tus diputados en el link de la bio.

**Cifras:** distrito: 22 · region: Araucanía · diputados: 4

**Datos para el gráfico:** P3_distrito.csv

**Caption (borrador):**

```
Distrito 22 (Araucanía): 4 diputados. Participación, asistencia y cómo votaron esta semana.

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

**Titular sugerido:** ¿Qué es el proyecto de transportes que se votó esta semana?

- Lámina 1: antetitulo: EXPLICADO SIMPLE · BOLETÍN 16397-15 · titular: Modifica la ley N° 18.290, de Tránsito, para aumentar las sanciones por no usar sistemas de retención…
- Lámina 2: texto: Lo presentó 10 diputados (moción) de 2 bloques distintos. Tema: Transportes.
- Lámina 3: texto: Ingresó hace tiempo: tardó 1023 días en llegar a votarse en la Sala.
- Lámina 4: texto: Lleva 2 votaciones en la Sala. Estado: en tramitación. · datos: P4_votaciones_proyecto.csv
- Lámina 5: rol: qué cambia para ti · texto: [COMPLETAR leyendo el proyecto: qué cambia en la vida diaria y a quién afecta]

**Cifras:** boletin: 16397-15 · votaciones: 2 · dias_a_sala: 1023 · iniciativa: Moción · estado: en tramitación

**Datos para el gráfico:** P4_votaciones_proyecto.csv

**Caption (borrador):**

```
Modifica la ley N° 18.290, de Tránsito, para aumentar las sanciones por no usar sistemas de retención…: qué es, quién lo presentó y en qué va.

¿Qué otro proyecto quieres que expliquemos?

Fuente: camara.cl · senado.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=16397-15 · https://www.bcn.cl/leyfacil (si ya es ley)

**Verificar antes de publicar:**

- La lámina 'qué cambia para ti' NO se puede generar con datos: requiere leer el proyecto.
- Explicar sin evaluar: qué hace, no si es bueno o malo.

## P5 · Tu turno (historias con encuesta)

**Titular sugerido:** ¿Tú cómo habrías votado?

- Encuesta: ¿Tú cómo habrías votado? Vivienda: Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepci → A favor / En contra (respuesta real: Aprobado 121–11)
- Encuesta: ¿Lo sabías? → Sí / No (dato: Rechazado por solo 1 voto: Proyecto de Resolución N° 154 (66–65))

**Fuente:** camara.cl

**Verificar antes de publicar:**

- Publicar la respuesta real en la historia siguiente, con la fuente.
