# Paquete P · Modelos de desarrollo 1980–2025

Script: `src/congreso/paquete_p.py`; los lectores comunes están en `src/congreso/externo.py`. Fecha de corte: 14-dic-2026 (datos del Banco Mundial actualizados el 11-nov-2026; FMI WEO de octubre de 2026; V-Dem v16; Freedom House, edición 2025).

Países: China, Venezuela, Cuba, Vietnam, Corea del Sur, Polonia, Argentina y Chile. Casos de autoritarismo de derecha dentro de la ventana: Chile 1973–1990 y Corea del Sur 1980–1987 (régimen militar de Chun Doo-hwan).

## Archivos
- `P1_tabla_principal.csv`: país × periodo (décadas desde 1980 y 2020–2025), con coma decimal.
- `P2_periodos_largo.csv`: las mismas cifras sin redondear, con el año exacto de cada dato.
- `P3_calidad_dato.csv`: calidad del dato por país, indicador y periodo (oficial / estimación externa / sin dato) y número de años con dato.

## Indicadores (los mismos para todos)
| Indicador | Fuente | Nota |
|---|---|---|
| PIB per cápita PPA (US$ constantes de 2021) e crecimiento anual compuesto | Banco Mundial NY.GDP.PCAP.PP.KD | Solo desde 1990. Para los años 80, Venezuela y Cuba hace falta Maddison 2023 (ronda 2). |
| Inflación: mediana y máximo anual del periodo | Banco Mundial FP.CPI.TOTL.ZG; si cubre menos de la mitad del periodo, FMI WEO PCPIPCH | Se usa la mediana porque la media queda dominada por los años de hiperinflación. |
| Pobreza extrema (US$ 3 diarios, PPA 2021): último año del periodo | Banco Mundial SI.POV.DDAY | |
| Deuda del gobierno y deuda privada (% del PIB) al final del periodo | FMI Global Debt Database | |
| Migración neta (por 1.000 habitantes al año, promedio) | Banco Mundial SM.POP.NETM / SP.POP.TOTL | |
| Democracia liberal (promedio del periodo) | V-Dem v16 v2x_libdem | |
| Estado según Freedom House al cierre del periodo | FIW 1973–2024 | F = libre, PF = parcialmente libre, NF = no libre |

## Regla de calidad del dato (`P3`)
- **Oficial (vía organismo internacional):** cifra publicada por el Banco Mundial o el FMI a partir de estadísticas nacionales.
- **Estimación externa:** índices de expertos (V-Dem, Freedom House) y las cifras de Venezuela desde 2014, porque su banco central suspendió la publicación de estadísticas (las del FMI son estimaciones propias).
- **Sin dato:** ningún valor en la fuente para ese periodo. Cuba no está en el FMI y el Banco Mundial no publica su PIB en PPA, su pobreza ni su inflación: casi todo el bloque económico de Cuba queda «sin dato».

## Huecos
- PIB per cápita de los años 80, de Venezuela (todo el periodo) y de Cuba: Maddison 2023, en la ronda 2.
- Inflación de Argentina en los 80 (hiperinflación): no está en el Banco Mundial ni en el FMI DataMapper. La fuente alternativa es CEPALSTAT (por agregar).
- Deuda del gobierno argentino: no está en la Global Debt Database descargada (por revisar).
