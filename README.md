# Cívico · Votaciones del Congreso de Chile 🇨🇱

*Lo que se vota te toca.* Motor de datos de [@civicocl](https://instagram.com/civicocl).

Observatorio automático del Congreso. **Cada mañana** descarga todo lo nuevo, actualiza los datos (CSV versionados en el repo), detecta los **hallazgos** más interesantes y publica un sitio en GitHub Pages con tres niveles:

1. **Resumen** (portada): cifras del día, 5 claves del día y 5 de la semana, escritas automáticamente.
2. **Detalle**: página del día (votaciones, personas, partidos y bloques, temas/edad/zona, proyectos, trabajo y costo) y resumen semanal.
3. **Fichas**: un reporte por proyecto, una ficha por diputado/a y una por partido, enlazadas entre sí.

**Los lunes** genera además el **paquete de contenido semanal** para Instagram (`contenido/AAAA-MM-DD/`): piezas por pilar de la marca Cívico con titulares, textos por lámina, cifras exactas, CSV para cada gráfico, fuente, caption y lo que hay que verificar. El diseño de las piezas se hace fuera de este repo, con la identidad de marca de Cívico; el sitio web sí usa esa identidad v2 "Oxblood nocturno" (noche/marfil, oxblood en bloques, rosa como acento y foco, votos en escala neutra de grises; Fraunces + IBM Plex; isotipo del hemiciclo en `assets/`).

## Qué puedes analizar
Toda métrica se puede cortar por **parlamentario, partido, bloque, rango etario, zona, región, sexo o tema** (argumento `grupo=`).

| Pregunta | Función (`congreso.analysis`) | Dónde aparece |
|---|---|---|
| ¿Qué se votó hoy y qué tan reñido fue? | `votaciones_del_dia` | portada, detalle |
| ¿Quién vota más Sí / más No? | `perfil_voto(df, "parlamentario", solo_disputadas=True)` | detalle · personas |
| ¿Quién se desmarca de su partido? | `disciplina` | boletín |
| ¿Qué partidos votan en bloque? | `cohesion(df, "partido")` | detalle · partidos |
| ¿Qué bloques votan juntos? | `acuerdo(df, "bloque")` | detalle · partidos |
| ¿Dónde está cada uno según sus votos? | `mapa_ideologico` | fichas |
| ¿Qué temas apoya cada bloque? | `tema_por_grupo(df, "bloque")` | detalle · temas |
| ¿Apoyan más los proyectos del Gobierno o de parlamentarios? | `iniciativa_por_grupo` | boletín |
| ¿Quién falta más? (justificado o no) | `asistencia` | detalle · personas |
| ¿Dónde se atascan los proyectos? | `cuellos_de_botella`, `estancados` | detalle · proyectos |
| ¿Votan distinto por edad o zona? | `perfil_voto(df, "rango_edad")`, `"zona"` | detalle · temas |
| Gasto frente a trabajo (mociones, participación, asistencia) | `productividad` | detalle · costo, fichas |
| ¿Qué proyectos mirar primero? | `relevancia` (índice proxy, explicado) | boletín |
| Senado | `cargar_senado` → mismas funciones | boletín |

## Fuentes
| Dato | Fuente | Estado |
|---|---|---|
| Votaciones, voto a voto, proyectos, autores, militancias, edad | API Datos Abiertos Cámara (`opendata.camara.cl`) | ✅ estable |
| Sesiones y asistencia (con justificación) | API Cámara (`WSSala`) | ✅ estable |
| Distrito, región, bancada, pacto electoral | Ficha web de cada diputado (`camara.cl/diputados/detalle/biografia.aspx`) | 🟡 scraping (semanal) |
| Senado: votaciones nominales y estado del proyecto | `tramitacion.senado.cl/wspublico` | 🧪 experimental |
| Gastos operacionales mensuales (diputados) | `camara.cl/diputados/detalle/gastosoperacionales.aspx` | 🧪 experimental (mensual) |
| Dieta | `config/temas.yaml` (verificar valor) | manual |

"Experimental" quiere decir que el formato se armó desde la documentación y no se pudo probar contra el servidor real al construir el repo. Si el primer run falla en esas fuentes, el log dice dónde, y el resto del pipeline sigue igual.

## Hallazgos automáticos
`congreso/hallazgos.py` corre detectores sobre el día y la semana y redacta frases listas para publicar:
votaciones muy reñidas · más Sí que No pero rechazado por quórum · bloque dividido · alianzas inusuales entre bloques ·
votos contra el propio partido · proyectos que llegan a Sala tras larga espera · nuevas leyes · proyectos del Ejecutivo rechazados ·
caídas de asistencia · tema dominante. Se ordenan por un puntaje de interés (máx. 2 por tipo) y se guardan en `data/hallazgos.csv`.
Para agregar un detector, escribe una función `det_x(ctx)` y súmala a `DETECTORES`.

## Configuración (`config/`)
- `partidos.yaml`: nombre legible de cada partido y su bloque (pacto electoral 2025). Los colores siguen el orden fijo de los bloques.
- `temas.yaml`: tema según el sufijo del boletín (ej. `-05` = Hacienda) y la dieta.
- `territorio.yaml`: distrito y circunscripción → región → macrozona, y los rangos etarios.
- `proyecto.yaml`: tu `@cuenta`, cómo orientar el mapa y alias de partidos.

## Puesta en marcha
1. Crea el repo en GitHub y sube esta carpeta.
2. **Settings → Actions → General → Workflow permissions → Read and write.**
3. **Settings → Pages → Source: GitHub Actions.**
4. **Actions → "Actualización diaria y boletín" → Run workflow** con `anno = 2026` y `fuentes = todas`, para la primera descarga completa (puede tardar 1–2 h).
5. Desde ahí corre solo:
   - Todos los días a las 07:15 de Chile: datos, hallazgos y sitio en `https://<usuario>.github.io/<repo>/`. Los lunes, también el paquete de contenido (o cuando marques "paquete" al lanzarlo a mano). El paquete queda en `archivo/contenido/` y en Actions → Artifacts.
   - El día 15 de cada mes: gastos operacionales.

Local:
```bash
pip install -r requirements.txt
export PYTHONPATH=src
python -m congreso.update --fuentes todas         # descarga
python -m congreso.sitio --out site               # sitio completo (agrega --semanal para el paquete de contenido)
python tests/demo_data.py /tmp/demo && python -m congreso.sitio --data /tmp/demo --out /tmp/site --marca "DATOS DE PRUEBA" --semanal
```

## Criterio editorial
- Describir, no opinar. Cada historia trae su definición y su fuente al pie.
- **Bloque** = pacto electoral con que se presentaron (dato oficial), no una etiqueta ideológica. El **mapa** es una estimación estadística.
- **Trabajo vs. costo** es descriptivo. Firmar muchas mociones no es lo mismo que legislar bien, y el gasto operacional financia oficinas y traslados en el distrito. Muestra siempre el contexto.
- Antes de publicar un dato fuerte sobre una persona, revisa la fuente original (el boletín enlaza cada votación y cada proyecto).

## Hoja de ruta
- [ ] Gastos del Senado (hoy se publican en PDF/planillas; ver `docs/como_se_vota.md`)
- [ ] Senado: votaciones de proyectos que no pasan por la Cámara
- [ ] Urgencias del Ejecutivo en el tiempo (`tramitacion.php`) → plazos incumplidos
- [ ] Votaciones en comisiones
- [ ] Militancias de periodos anteriores (backfill histórico)
