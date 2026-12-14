# Paquete Q · Confianza

Script: `src/congreso/paquete_q.py`. Fecha de corte: 14-dic-2026. Última encuesta CEP con estas preguntas: mayo de 2026.

## Archivos
- `Q1_tabla_principal.csv`: % que tiene «mucha» o «bastante» confianza en el Congreso, los partidos políticos, el Gobierno y los tribunales, por encuesta CEP (2002–2026).
- `Q2_cep_confianza_largo.csv`: lo mismo, sin redondear y con el número de casos.
- `Q3_hitos_voto.csv`: hitos del régimen de voto (voluntario/obligatorio) para marcar en el gráfico.

## Fuente y método
- Base consolidada de la Encuesta CEP 1994–2026 (archivo del 9-sep-2026) y su diccionario, descargados de static.cepchile.cl. Ver `data/externo/descargas_log.csv`.
- **Pregunta usada:** batería `confianza_6` («¿cuánta confianza tiene en cada una de ellas?»), escala de 4 puntos. **Decisión de método:** se suma «mucha» + «bastante» sobre el total que recibió la pregunta (incluye «no sabe» y «no contesta»), con el ponderador `pond` de la CEP.
- Con la misma redacción, la serie empieza en 2002. Antes hay preguntas con otra escala (por ejemplo `confianza_5_a`, con 3 opciones), que no se mezclan con esta.

## Huecos
- Años 90: buscar en la base CEP una pregunta con la misma escala, o dejar constancia del cambio de redacción.
- Latinobarómetro: la base de datos exige registro (está en la lista por subir). Se descargó el informe 2026 en PDF, pero no se transcribió.
- Participación electoral del Servel (1989–2025): la página de resultados históricos del Servel respondió 404 desde GitHub (está en la lista por subir). **Ojo con el denominador:** hasta 2009 el Servel calcula la participación sobre los inscritos y desde 2012 sobre el padrón automático, así que las cifras no son directamente comparables.
