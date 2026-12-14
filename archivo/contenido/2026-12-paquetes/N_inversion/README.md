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
- Datos incómodos del Banco Mundial (indicadores de gobernanza, WGI): la API devolvió respuestas vacías; hay que reintentar con el código de indicador actual.
