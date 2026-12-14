# Paquete K · Caja fiscal en los cambios de mando

Script: `src/congreso/paquete_k.py` (`PYTHONPATH=src python -m congreso.paquete_k`).

## Archivos
- `K1_transiciones.csv` — tabla principal: una fila por cambio de mando (2010, 2014, 2018, 2022, 2026), coma decimal.
- `K2_largo.csv` — todas las cifras con fecha de corte, unidad, fuente exacta (URL, cuadro, página) y tipo de fuente.
- `K3_huecos.csv` — lo que falta y por qué.

## Método y decisiones
- **Fecha de corte:** 31 de diciembre del año anterior a cada cambio de mando (11 de marzo), es decir, el último cierre anual oficial que existía al asumir el nuevo gobierno. Así las cinco transiciones se miden igual. Para 2026 se agregan en `K2` los datos más cercanos al cambio de mando: FEES y FRP al 28-feb-2026 y deuda bruta al 31-mar-2026.
- **Deuda bruta y neta:** Gobierno Central, según DIPRES. Deuda neta = pasivos financieros brutos − activos financieros totales (un valor negativo significa que el Fisco era acreedor neto). El signo de la «posición financiera neta» es el contrario al de la deuda neta.
- **Balance efectivo y estructural:** el del año calendario anterior al cambio de mando, como % del PIB. Para 2009–2021 se usa la revisión histórica de DIPRES (2022/32); para 2025, el informe BCA 2025. Las cifras estructurales dependen de la metodología vigente en cada año, que cambió varias veces, así que no son estrictamente comparables entre gobiernos.
- **Fondos soberanos:** valor de mercado en millones de US$ (Hacienda/DIPRES). `fees_mas_frp_musd` es el subtotal «Fondos soberanos» del reporte de activos del Tesoro (desde 2014; incluye el FAPP cuando existe). Para 2013 se usa el total del Informe Anual 2013.
- **Todas las cifras están marcadas como `transcrita`:** se leyeron en PDF por la web y deben verificarse contra el original antes de publicar.

## Diferencias detectadas entre fuentes
- Deuda bruta a dic-2013: 12,7 % del PIB en el informe de estadísticas de deuda y 12,8 % en el Cuadro 1 del reporte trimestral (marzo 2026). Ambos son de DIPRES; la diferencia viene de revisiones del PIB. Se usa el informe de estadísticas porque trae bruta, activos y neta en la misma tabla.

## Fecha de corte del paquete
Datos leídos el 13-dic-2026.
