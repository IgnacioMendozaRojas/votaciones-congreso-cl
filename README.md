# Votaciones del Congreso de Chile 🇨🇱

Descarga diaria y automática de **todas las votaciones de la Sala de la Cámara de Diputadas y Diputados**, con el voto de cada diputado, su partido a la fecha, y la ficha de cada proyecto. Sobre eso: análisis de cómo vota cada partido y un generador de **historias de Instagram** (PNG 1080×1920).

Todo corre gratis en GitHub Actions: cada mañana baja lo nuevo, guarda los datos como CSV en el repo (git queda como historial) y deja las historias listas para descargar.

## Qué responde
| Pregunta | Dónde |
|---|---|
| ¿Cómo funciona el proceso, qué significa cada columna? | [`docs/como_se_vota.md`](docs/como_se_vota.md) |
| ¿Qué se votó hoy y qué tan reñido fue? | historias `1_resumen`, `2_votacion` |
| ¿Qué partidos votan en bloque? | `analysis.cohesion()` |
| ¿Quién vota con quién? | `analysis.acuerdo_partidos()` |
| ¿Dónde está cada diputado en el espectro según sus votos? | `analysis.mapa_ideologico()` |
| ¿Quién se desmarca de su partido? | `analysis.disciplina()` |
| ¿Cuánto tarda un proyecto en votarse / publicarse? | `analysis.tiempos_tramitacion()` |
| ¿Cuándo se vota (días, horas, meses)? | `analysis.calendario()` |

## Fuente de datos
Servicios web oficiales de la Cámara ([Datos Abiertos Legislativos](https://www.camara.cl/transparencia/datosAbiertos.aspx)), uso libre:

| Método | Para qué |
|---|---|
| `WSLegislativo.asmx/retornarVotacionesXAnno` | Todas las votaciones de un año (totales, quórum, resultado) |
| `WSLegislativo.asmx/retornarVotacionDetalle` | Voto de cada diputado en una votación |
| `WSLegislativo.asmx/retornarVotacionesXProyectoLey` | Artículo y trámite de cada votación |
| `WSLegislativo.asmx/retornarProyectoLey` | Ficha del proyecto (ingreso, mensaje/moción, autores, publicación) |
| `WSDiputado.asmx/retornarDiputadosPeriodoActual` | Diputados y su historial de militancias |

## Datos (`data/`)
```
votaciones.csv            votacion_id, fecha, boletin, total_si, total_no, total_abstencion, quorum, resultado, tipo
votos/2026.csv            votacion_id, diputado_id, opcion (Si / No / Abstencion / No vota)
votaciones_proyecto.csv   votacion_id, articulo, tramite_constitucional, tramite_reglamentario
proyectos.csv             boletin, nombre, fecha_ingreso, tipo_iniciativa, fecha_publicacion, numero_ley
diputados.csv / militancias.csv
```

## Puesta en marcha
1. Crea un repo en GitHub y sube esta carpeta.
2. **Settings → Actions → General → Workflow permissions → Read and write** (para que el bot guarde los datos).
3. **Actions → Actualización diaria → Run workflow**, con `anno = 2026` para la primera descarga completa. Repite con años anteriores si quieres historia (ojo: militancias de periodos anteriores requieren `retornarDiputadosXPeriodo`, ver hoja de ruta).
4. Desde ahí corre solo cada día a las 07:15 (Chile). Las historias quedan en cada ejecución → **Artifacts**.

Local:
```bash
pip install -r requirements.txt
export PYTHONPATH=src
python -m congreso.update --anno 2026        # descarga
python -m congreso.stories --out stories     # historias del último día con votaciones
python tests/demo_data.py /tmp/demo && python -m congreso.stories --data /tmp/demo   # prueba sin internet
```

## Historias de Instagram
Cada día se generan: resumen del día, la votación más reñida (desglose por partido), cohesión de partidos, quién vota con quién, el mapa de la Cámara y tiempos de tramitación. Las 250 px superiores e inferiores quedan libres para la interfaz de IG. Edita tu `@cuenta` en `config/proyecto.yaml`.

**Criterio editorial sugerido:** describir, no opinar. Mostrar siempre la fuente y la definición de cada métrica (ya viene en el pie de cada imagen). Las posiciones del "mapa" son estimaciones estadísticas, no etiquetas.

## Métodos (resumen)
- **Votación disputada**: la minoría (Sí o No) obtuvo ≥10% de los votos emitidos. Las unanimidades no distinguen a los partidos.
- **Partido**: militancia vigente a la fecha de la votación (`militancias.csv`). Los independientes aparecen como `Indep.` (renombrable en config).
- **Cohesión**: índice de Rice promedio, |Sí − No| / (Sí + No).
- **Mapa**: PCA de la matriz diputado × votación disputada (Sí = +1, No = −1, resto = faltante).

## Hoja de ruta
- [ ] Senado (`tramitacion.senado.cl/wspublico`) para seguir proyectos en ambas cámaras
- [ ] Militancias de periodos anteriores (backfill histórico)
- [ ] Urgencias y estado del proyecto → "proyectos estancados"
- [ ] Asistencia a sesiones (`retornarSesionDetalle`)
- [ ] Clasificar proyectos por tema (materias / comisión del boletín)
- [ ] Publicar un dashboard con GitHub Pages
