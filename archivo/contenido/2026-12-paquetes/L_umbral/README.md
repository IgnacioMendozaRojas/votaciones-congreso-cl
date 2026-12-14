# Paquete L · Umbral electoral (simulación)

Script: `src/congreso/paquete_l.py`. Fecha de corte: 14-dic-2026.

## Fuente
Resultados oficiales de la elección de diputados del Tribunal Calificador de Elecciones (TRICEL), un archivo por distrito, hoja «CANDIDATOS» (votos por candidato, partido y lista) y hoja «ELECTOS»:
- 2021: `https://tricel.cl/wp-content/uploads/2022/01/Distrito-{N}-DIPUTADOS-2021.xlsx`
- 2025: archivos `Distrito-NN.xlsx` publicados en tribunalcalificador.cl (ver `data/externo/descargas_log.csv`).

El Servel no respondió (404). El TRICEL es la fuente que califica y proclama la elección.

## Archivos
- `L1_tabla_principal.csv`: por escenario, partidos excluidos, partidos con escaños y número efectivo de partidos (NEP, Laakso-Taagepera) en votos y en escaños.
- `L2_escenarios_por_partido.csv`: votos, % nacional, escaños reales y simulados por partido y escenario.
- `L3_bloques_2025.csv`: escaños por bloque (orden fijo) en cada escenario, 2025.
- `L4_validacion.csv`: comparación entre el algoritmo sin umbral y el resultado real.
- `L5_candidatos.csv`: base de candidatos usada.

## Método y supuestos (decisiones tomadas)
1. **Unidad del umbral:** porcentaje nacional de votos válidamente emitidos de cada partido en la elección de diputados. Se incluye también una variante en la que el umbral se aplica a la **lista** (pacto).
2. **Independientes:** un candidato «INDEPENDIENTE X» cuenta para el partido X, porque usa su cupo. Los «INDEPENDIENTE» sin partido no quedan sujetos al umbral.
3. **Excepción de «N electos»:** N = 4. El partido conserva sus escaños si eligió al menos 4 diputados en el resultado real (mismo número que la regla vigente de subsistencia de partidos). Es un supuesto: ajustar al texto del boletín que se analice.
4. **Redistribución:** los votos de los partidos excluidos **se descartan**, no se transfieren. En cada distrito se repite el D'Hondt entre listas y luego entre partidos dentro de la lista, con los mismos escaños del distrito.
5. **Simplificación:** el reparto dentro de cada lista no considera subpactos. Por eso el algoritmo sin umbral reproduce exactamente los escaños por **bloque** de 2025, pero difiere del real en 8 (2021) y 12 (2025) asignaciones entre partidos de una misma lista. Para medir el efecto del umbral se compara con «sin umbral (algoritmo)», no con «real».

## Huecos
- Boletines de reforma en trámite sobre el umbral: no están en `data/proyectos.csv`. Hay que identificarlos en la Cámara o el Senado y ajustar N y la unidad (partido o lista) a su texto.
- Bloques de 2021: se informa por lista, porque los bloques actuales no existían.
