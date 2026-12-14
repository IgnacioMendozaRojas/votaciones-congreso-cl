# Especial G · Tu bolsillo 2026

**Corte:** 12-dic-2026. **Reglas:** describir, no evaluar; coma decimal; orden fijo de bloques.

## Método
- **Universo:** las 36 leyes publicadas desde el 11-mar-2026 con votación en la Sala de la Cámara (paquete D2).
- **Criterio de selección:** se incluyen las leyes que cambian **directamente** ingresos o gastos de las personas (bonos, salario mínimo, precios regulados de combustibles y electricidad, impuestos o subsidios a personas).
- **Qué cambia, montos y vigencia:** según el texto de cada ley en BCN LeyChile (columna `fuente_texto`). En la Ley 21.850 se usa el calendario A4 del paquete A, que ya se había verificado contra el texto en BCN.
- **Votación:** la primera votación «General» de la Sala de la Cámara (repo), por bloque.

## G1 · Tabla principal (`G1_leyes_bolsillo.csv`)

| ley | tema | qué cambia (resumen del texto) | monto o % | desde → hasta | votación general Cámara |
|---|---|---|---|---|---|
| 21.811 | Kerosene y bono taxis | Mecanismo de impuesto o crédito para contener el precio del kerosene; aporte de hasta US$60 millones al Fondo; bono a taxis y colectivos solo para combustible | $100.000 al mes por vehículo | Kerosene: 26-mar → 30-sep-2026. Bono: desde 1-abr-2026, por 6 meses | 109-3-37 |
| 21.830 | Salario mínimo | Sube el ingreso mínimo; reajusta la asignación familiar y el subsidio familiar | $553.553 (18 a 65 años); $412.938; $356.815; SUF $22.601 | Desde 1-may-2026; reajuste por IPC desde 1-ene-2027 | 136-1-12 |
| 21.833 | Electricidad | Crea el Fondo de Estabilización de Tarifas para clientes regulados; financia el subsidio eléctrico residencial | La ley no fija un monto por hogar | Desde 31-jul-2026 | 89-34-9 |
| 21.836 | Subsidio a la tasa hipotecaria | Amplía el subsidio de hasta 60 pb de la Ley 21.748: de 50.000 a 80.000 cupos; viviendas de hasta 6.000 UF (antes 4.000) | 60 pb; 80.000 cupos | Hasta 31-may-2028 | 139-0-0 |
| 21.840 | Bono niñez | Bono único por niño o niña de hasta 13 años del 80 % más vulnerable (RSH) | $30.000 por niño | Pago desde sep-2026; incluye nacidos hasta 15-mar-2027 | 121-0-0 |
| 21.848 | Bonos taxis y pescadores | Extiende el bono de taxis de 6 a 9 meses; nuevo bono a pescadores artesanales (embarcaciones de hasta 12 m), solo para combustible | $100.000 al mes | Pescadores: oct → dic-2026 | 139-0-0 |
| 21.850 | Reconstrucción (medidas a personas) | Exención de IVA en la venta de viviendas; rebaja del impuesto a herencias y donaciones; opción para tributar arriendos de vivienda económica; facilidades de pago con la Tesorería | IVA exento; −50 % en herencias y donaciones (las que indica la ley) | IVA: dic-2026 → dic-2027. Herencias: 1-dic-2026 → 30-nov-2027. Arriendos: desde 1-ene-2027 | 90-59-1 |
| 21.857 | Gasolina y diésel | El precio de referencia de las gasolinas no puede superar el vigente al 5-nov-2026; el del diésel queda $100/litro bajo ese valor; reintegro de peajes al transporte de carga en 2027 | Diésel: −$100 por litro | 17-nov-2026 → 7-abr-2027 | 125-3-0 |

## G2 · Votación general por bloque (`G2_votacion_general_por_bloque.csv`)
Cada celda muestra Sí-No-Abstención y, entre paréntesis, la posición del bloque.

| ley | Cambio por Chile | Chile Grande y Unido | Partido de la Gente | Unidad por Chile | Verdes, Reg. y Hum. | Sin bloque |
|---|---|---|---|---|---|---|
| 21.811 | 37-0-0 (Sí) | 33-0-0 (Sí) | 14-0-0 (Sí) | 20-3-36 (Abst.) | 1-0-1 (Div.) | 4-0-0 (Sí) |
| 21.830 | 36-0-1 (Sí) | 35-0-0 (Sí) | 14-0-0 (Sí) | 47-1-9 (Sí) | 1-0-1 (Div.) | 3-0-1 (Sí) |
| 21.833 | 31-0-0 (Sí) | 31-0-1 (Sí) | 12-0-0 (Sí) | 13-31-8 (No) | 0-1-0 (No) | 2-2-0 (Div.) |
| 21.836 | 38-0-0 (Sí) | 33-0-0 (Sí) | 14-0-0 (Sí) | 49-0-0 (Sí) | 2-0-0 (Sí) | 3-0-0 (Sí) |
| 21.840 | 30-0-0 (Sí) | 29-0-0 (Sí) | 10-0-0 (Sí) | 49-0-0 (Sí) | no votó | 3-0-0 (Sí) |
| 21.848 | 35-0-0 (Sí) | 32-0-0 (Sí) | 15-0-0 (Sí) | 51-0-0 (Sí) | 2-0-0 (Sí) | 4-0-0 (Sí) |
| 21.850 | 38-0-0 (Sí) | 35-0-0 (Sí) | 14-0-0 (Sí) | 0-57-0 (No) | 0-1-1 (Div.) | 3-1-0 (Sí) |
| 21.857 | 33-1-0 (Sí) | 32-0-0 (Sí) | 12-0-0 (Sí) | 43-2-0 (Sí) | 1-0-0 (Sí) | 4-0-0 (Sí) |

## Fuera de la selección
- **Reajuste del sector público 2026–27** (18940-05): aún no es ley. Está en el paquete B.
- **Reajuste 2025–26** (Ley 21.806): se publicó el 5-feb-2026, antes del 11-mar.
- **Ley 21.816** (evasión en el transporte): cambia multas a infractores, no ingresos o gastos generales.
- **Leyes 21.818 y 21.851:** no cambian ingresos ni gastos de las personas según su texto. La 21.818 regula pensiones de sobrevivencia en casos de violencia intrafamiliar; la 21.851 trata multas sobre fertilizantes.

## Advertencias
1. **Kerosene y combustibles (21.811 y 21.857):** las leyes fijan mecanismos y topes, no un precio final. El precio de venta depende de los decretos y del mercado.
2. **Tarifas eléctricas (21.833):** el efecto en la cuenta de cada hogar depende de decretos tarifarios. La ley no lo cuantifica.
3. **Ley 21.850:** también rebaja el impuesto de primera categoría a las empresas (27 % → 23 % en 2029). Eso no es un ingreso directo de personas y queda fuera de la tabla.
4. **Votación del 21.848:** es la del segundo trámite, porque el proyecto se originó en el Senado.
