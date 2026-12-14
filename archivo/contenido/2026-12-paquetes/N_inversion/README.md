# Paquete N · Inversión

Script: `src/congreso/paquete_n.py`. Fecha de corte: 14-dic-2026. Último trimestre: FBCF II-2026, IED III-2026; cobre nov-2026.

## Archivos
- `N1_tabla_principal_chile.csv` / `N2_trimestral_chile.csv`: FBCF trimestral (volumen encadenado, referencia 2018, miles de millones de $) y su variación anual, IED que entra a Chile (pasivos de inversión directa de la balanza de pagos, MUS$), TPM y precio promedio del cobre.
- `N1b_ied_comparada.csv` / `N3_ied_comparada_anual.csv`: IED (entrada neta) como % del PIB y per cápita para Chile, Perú, Colombia, México, Brasil, Argentina y Uruguay.

## Fuentes
- FBCF: BCCh, Cuentas Nacionales, cuadro `CCNN2018_S4_P4_TRIM`.
- IED Chile: BCCh, Balanza de Pagos, cuadro `BP6M_CF_PAS`, serie «Inversión directa pasivos».
- TPM: BCCh, cuadro `PEM_TPMyTASAS`. Es el promedio mensual del último mes del trimestre, no el valor del último día.
- Cobre: Banco Mundial, *Commodity Price Data (Pink Sheet)*, «Copper» (US$/tonelada métrica), mensual (actualizado al 2-dic-2026).
- IED comparada: Banco Mundial, `BX.KLT.DINV.CD.WD`, `BX.KLT.DINV.WD.GD.ZS` y población `SP.POP.TOTL`. **Decisión de método:** se usa el Banco Mundial y no UNCTAD, porque da la misma definición (entrada neta, balanza de pagos) para los 7 países y se descarga por API. UNCTAD queda como verificación.

## Huecos
- Catastro de la Corporación de Bienes de Capital (anunciado frente a ejecutado): la página del CBC respondió 404 y el catastro puede ser de pago.
- SEIA (proyectos ingresados y aprobados por trimestre y monto): la página de estadísticas del SEA respondió 404. Sin estas dos fuentes **no se puede separar la inversión decidida antes del cambio de gobierno**.


## Datos incómodos: gobernanza (`N4_wgi.csv`)
Fuente: Banco Mundial, *Worldwide Governance Indicators*, revisión 2025 (datos 1996–2025), archivo `wgidataset_with_sourcedata-2026.xlsx`, guardado como `data/externo/wgi/wgi_revision2025.csv` (fecha de corte: publicación vigente al 14-dic-2026). Años 2012, 2022 y 2025, para los mismos 7 países.

Decisión de método: la revisión 2025 cambió la metodología, publica un puntaje de 0 a 100 y ya no publica el percentil. Para comparar posiciones, el script **calcula** el percentil: % de economías con una estimación menor, en la misma dimensión y el mismo año. El CSV trae también la estimación y el puntaje oficiales. Como toda la serie se recalculó, estas cifras reemplazan a las de la versión anterior del paquete (actualización 2023) y no deben mezclarse con ellas.

- Entre 2012 y 2025, Chile baja en los 6 indicadores. Calidad regulatoria pasa del percentil 92,9 al 75,9, y estabilidad política del 64,3 al 50,0.
- Entre 2022 y 2025, Chile sube en 4 indicadores (efectividad del gobierno, de 77,4 a 80,7; estabilidad política, de 45,3 a 50,0; estado de derecho y voz), se mantiene en control de la corrupción (82,7) y baja en calidad regulatoria (de 80,7 a 75,9).
- En 2025, Uruguay supera a Chile en 4 de los 6 indicadores (control de la corrupción, estabilidad política, estado de derecho y voz y rendición de cuentas). En 2022 lo superaba en 5.
- Chile sigue primero entre los 7 en calidad regulatoria y efectividad del gobierno en 2025.
