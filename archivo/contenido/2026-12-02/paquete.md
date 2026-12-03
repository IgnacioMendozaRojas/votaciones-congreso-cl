# Paquete de contenido Cívico · semana 2026-11-26 → 2026-12-02

Ritmo sugerido: 1 carrusel 'La votación de la semana' + 1 pieza extra (Ojo al dato o Explicado simple) + historias 3–4 días.

Reglas: Hechos primero, opinión nunca · Cifras concretas, no adjetivos · Fuente visible en la pieza · Votos completos: a favor, en contra, abstención, no votó · Mismo formato para todos los sectores · Votos y sectores en escala neutra de grises (a favor = mayor contraste), siempre rotulados · El único tono en un gráfico es 'foco' (rosa), para UNA persona o ítem, nunca un sector · Oxblood solo en bloques (portadas, chips, resaltador), nunca dentro de los datos · Máx. ~40 palabras por lámina · Cerrar con una pregunta

## P1 · La votación de la semana (carrusel 6 láminas)

**Titular sugerido:** Rechazado 66 a 65

- Lámina 1: rol: portada · antetitulo: VOTACIÓN · CÁMARA · 2 DE DICIEMBRE DE 2026 · titular: Rechazado 66 a 65 · bajada: Sin boletín: Boletín nan
- Lámina 2: rol: qué se votó · texto: La Cámara votó el proyecto «Boletín nan» (boletín nan).
- Lámina 3: rol: el resultado · texto: 66 a favor, 65 en contra, 1 abstenciones y 23 que no votaron. Resultado: rechazado. · grafico: barra de votación o hemiciclo con los 4 estados en escala neutra (componentes BarraVotacion / Hemiciclo del sistema de diseño)
- Lámina 4: rol: quién votó qué · texto: Así votó cada partido. · datos: P1_votacion_por_partido.csv · grafico: una barra por partido (a favor · en contra · abstención · ausente), mismo orden y escala para todos
- Lámina 5: rol: qué sigue · texto: El proyecto sigue su tramitación. Revisa en qué va en la ficha oficial. · nota_editorial: Completar con el paso siguiente real leyendo la tramitación (ver fuente).
- Lámina 6: rol: tu turno · texto: ¿Tú cómo habrías votado y por qué? Te leemos en los comentarios.

**Cifras:** a_favor: 66 · en_contra: 65 · abstencion: 1 · ausente_o_no_voto: 23 · resultado: Rechazado · quorum: Quórum Simple · boletin: nan · votacion_id: 91817 · fecha: 2026-12-02

**Datos para el gráfico:** P1_votacion_por_partido.csv

**Caption (borrador):**

```
Rechazado 66 a 65: Boletín nan.

Votaron a favor en mayoría: DC, FA, PC, PL, PPD, PR, PS, Humanistas, PDG, Indep.. En contra en mayoría: Evópoli, RN, UDI, PNL, Republicano, PCCH. Divididos: FRVS.

¿Tú cómo habrías votado y por qué?

Fuente: camara.cl · 2 de diciembre de 2026
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://www.camara.cl/legislacion/sala_sesiones/votacion_detalle.aspx?prmIdVotacion=91817 · https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=nan

**Verificar antes de publicar:**

- El nombre del proyecto viene de la API: reescríbelo en lenguaje simple después de leer la ficha.
- Mostrar los 4 estados del voto (a favor, en contra, abstención, ausente) para todos los partidos.
- Lámina 'qué sigue': confirmar el próximo paso en la tramitación oficial antes de publicar.
- Partidos divididos: no atribuir una posición única a esos partidos.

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

## P4 · Explicado simple (carrusel)

**Titular sugerido:** ¿Qué es el proyecto de vivienda que se votó esta semana?

- Lámina 1: antetitulo: EXPLICADO SIMPLE · BOLETÍN 18189-14 · titular: Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepcional de regularización de viviendas y…
- Lámina 2: texto: Lo presentó 8 diputados (moción) de 4 bloques distintos. Tema: Vivienda.
- Lámina 3: texto: Ingresó hace tiempo: tardó 126 días en llegar a votarse en la Sala.
- Lámina 4: texto: Lleva 5 votaciones en la Sala. Estado: en tramitación. · datos: P4_votaciones_proyecto.csv
- Lámina 5: rol: qué cambia para ti · texto: [COMPLETAR leyendo el proyecto: qué cambia en la vida diaria y a quién afecta]

**Cifras:** boletin: 18189-14 · votaciones: 5 · dias_a_sala: 126 · iniciativa: Moción · estado: en tramitación

**Datos para el gráfico:** P4_votaciones_proyecto.csv

**Caption (borrador):**

```
Modifica la ley N° 20.898, con el objeto de ampliar el régimen excepcional de regularización de viviendas y…: qué es, quién lo presentó y en qué va.

¿Qué otro proyecto quieres que expliquemos?

Fuente: camara.cl · senado.cl
#CongresoChile #civicocl #DatosAbiertos #Chile
```

**Fuente:** https://tramitacion.senado.cl/appsenado/templates/tramitacion/index.php?boletin_ini=18189-14 · https://www.bcn.cl/leyfacil (si ya es ley)

**Verificar antes de publicar:**

- La lámina 'qué cambia para ti' NO se puede generar con datos: requiere leer el proyecto.
- Explicar sin evaluar: qué hace, no si es bueno o malo.

## P5 · Tu turno (historias con encuesta)

**Titular sugerido:** ¿Tú cómo habrías votado?

- Encuesta: ¿Tú cómo habrías votado? Sin boletín: Boletín nan → A favor / En contra (respuesta real: Rechazado 66–65)

**Fuente:** camara.cl

**Verificar antes de publicar:**

- Publicar la respuesta real en la historia siguiente, con la fuente.
