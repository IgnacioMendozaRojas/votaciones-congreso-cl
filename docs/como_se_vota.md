# Cómo se vota una ley en Chile (guía para leer los datos)

> Resumen de referencia para interpretar los datos. Para el detalle legal: Constitución
> (arts. 63–75), Ley 18.918 Orgánica Constitucional del Congreso, y las guías de la
> [Biblioteca del Congreso (BCN)](https://www.bcn.cl/formacioncivica). Revisa las
> cifras antes de publicarlas como hechos.

## Las dos cámaras
| | Cámara de Diputadas y Diputados | Senado |
|---|---|---|
| Integrantes | 155 | 50 |
| Datos abiertos | `opendata.camara.cl` (este repo) | `tramitacion.senado.cl` (fase 2) |

## Cómo nace un proyecto (columna `tipo_iniciativa`)
- **Mensaje**: lo presenta el Presidente de la República. Algunas materias (gasto público, impuestos, etc.) solo pueden iniciarse por mensaje.
- **Moción**: la presentan parlamentarios (hasta 10 diputados o 5 senadores).

Cada proyecto recibe un **número de boletín** (ej. `18189-14`; los dígitos finales indican la comisión/materia). Es la llave que une todo en estos datos.

## El recorrido (columna `tramite_constitucional`)
1. **Primer trámite – cámara de origen.** Se da cuenta en Sala y pasa a una **comisión**. La comisión emite un primer informe y la Sala vota **en general** (¿se legisla o no sobre esto?). Luego se presentan indicaciones (cambios), hay un segundo informe y la Sala vota **en particular** (artículo por artículo). Si el proyecto implica gasto, pasa además por la Comisión de Hacienda.
2. **Segundo trámite – cámara revisora.** La otra cámara repite el proceso y puede aprobar, modificar o rechazar.
3. **Tercer trámite.** Si la revisora hizo cambios, la cámara de origen los vota.
4. **Comisión mixta.** Si hay desacuerdo, una comisión con miembros de ambas cámaras propone una salida, que vuelve a votarse en ambas.
5. **Veto / observaciones del Presidente**, que el Congreso vota.
6. **Tribunal Constitucional** (control obligatorio para ciertas normas, como las orgánicas constitucionales).
7. **Promulgación y publicación** en el Diario Oficial → número de ley (`numero_ley`, `fecha_publicacion`).

Por eso **un mismo proyecto genera muchas votaciones**: en general, en particular, cada artículo con votación separada, modificaciones del Senado, informe de comisión mixta, etc. En los datos verás decenas de votaciones con el mismo boletín en un solo día (la Ley de Presupuestos genera cientos).

## Urgencias (por qué algunos proyectos vuelan)
El Ejecutivo puede poner urgencia a un proyecto, lo que fija un plazo a cada cámara: *simple* (30 días), *suma* (15 días) o *discusión inmediata* (6 días). Gran parte de la agenda la marca el Gobierno con urgencias; cruzar urgencias con tiempos de tramitación es una buena historia.

## Quórum (columna `quorum`)
- **Simple**: mayoría de los presentes. Es la mayoría de los casos.
- **Calificado / orgánico constitucional**: mayoría absoluta de los diputados **en ejercicio** (no de los presentes). Aquí la ausencia cuenta como un voto en contra en la práctica.
- **Reforma constitucional**: 4/7 de los en ejercicio.

Ojo: un proyecto puede tener más votos Sí que No y aun así ser **rechazado** si no alcanza el quórum. Compara `total_si` con `resultado`.

## Las opciones de voto (columna `opcion`)
| Valor API | En los datos | Qué significa |
|---|---|---|
| 1 | `Si` | Afirmativo |
| 0 | `No` | En contra |
| 2 | `Abstencion` | Presente, no se pronuncia |
| 4 | `No vota` | Ausente o no marcó voto |
| — | `Dispensado` | Exento de votar (inhabilidad, pareo u otra razón reglamentaria) |

## Cuándo se vota
La Sala vota en sus sesiones semanales; hay semanas distritales (sin sesiones de Sala) en que los diputados trabajan en sus distritos. **No lo asumas: míralo en los datos** con `analysis.calendario()` (días, horas y meses de votación). Las votaciones de madrugada (ej. el Presupuesto en noviembre) son buena historia.

## Qué parte del espectro vota qué
El repo **no asigna a mano** "izquierda/derecha" a los partidos. Estima posiciones solo con los votos:
- **Cohesión (índice de Rice)**: si un partido vota en bloque.
- **Acuerdo entre partidos**: % de votaciones disputadas en que dos partidos votaron igual.
- **Mapa ideológico (PCA)**: ubica a cada diputado en un eje según con quién coincide. El signo del eje es arbitrario; lo orientas tú en `config/proyecto.yaml`.

Es el mismo principio que métodos académicos como W-NOMINATE. Para comparar, existe un dataset publicado de posiciones ideológicas de la Cámara 2002–2026 (Fábrega, *Data in Brief*, 2025).

## Asistencia, gastos y dieta (para la sección "trabajo y costo")
- **Asistencia**: la Cámara registra la asistencia a cada sesión de Sala y si la ausencia fue justificada (licencia médica, misión oficial, etc.). Una ausencia justificada no es lo mismo que "faltar".
- **Dieta**: la remuneración es la misma para todos los diputados y senadores, y se publica en las secciones de transparencia de ambas cámaras.
- **Asignaciones / gastos operacionales**: además de la dieta, cada parlamentario recibe recursos para oficina distrital, traslados, difusión, personal de apoyo y asesorías. Los fiscaliza el Consejo Resolutivo de Asignaciones Parlamentarias. La Cámara publica el gasto mensual de cada diputado con unos dos meses de desfase. Gastar más puede reflejar un distrito más grande o más lejano, así que compara dentro de la misma zona.
- **Mociones**: un diputado puede firmar muchos proyectos (hasta 10 firmas por moción). La cifra más informativa es cuántos llegan a votarse en Sala y cuántos se convierten en ley.
