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

## Afirmaciones públicas sobre la «caja» 2026 (`k_afirmaciones.csv`)
Tres por lado, las más citadas en marzo–abril de 2026. Cita textual breve, quién, cargo, medio, fecha y URL. Son declaraciones, no datos: el post debe contrastarlas con `otros_activos_tesoro_musd` (DIPRES), que es la medida oficial más cercana a la «caja» (46,28 MUS$ al 31-dic-2025).

## Contexto de los retiros del FEES 2019–2021 (`k_contexto_fees.csv`)
Los retiros los ejecuta el Ministerio de Hacienda dentro del marco de la Ley de Presupuestos de cada año y las normas del FEES; los gastos que financiaron se aprobaron por ley en el Congreso (Ley 21.225, Ley 21.288, leyes de Presupuestos). Se incluye la votación en la Cámara de esas leyes desde `data/historico` (opendata.camara.cl). Para las leyes de Presupuestos se muestra la primera votación registrada del boletín: verificar que sea la votación en general.

## Otros activos del Tesoro Público
`otros_activos_tesoro_musd` es el subtotal OATP del reporte de activos del Tesoro (DIPRES). Es la medida oficial que se usa en el debate como «caja fiscal».

## 2009
FEES y FRP: Informe Anual de Fondos Soberanos 2009. Deuda neta 2009: −11,1 % del PIB, según las *Estadísticas de las Finanzas Públicas 2000–2009* de DIPRES (posición acreedora neta del Gobierno Central). **Corrección:** antes se usaba −3,0 %, tomado de un comunicado que se refería al Gobierno Central *consolidado con el Banco Central*. Esa cobertura no es la misma que la del resto de la serie. El mismo documento da una deuda bruta de 5,1 % del PIB (con el PIB de la época), frente al 5,8 % de la serie actual con el PIB revisado.

## Prueba de estrés (`K4_prueba_estres.csv`)
Usa solo sensibilidades publicadas por DIPRES:
- **Crecimiento:** IFP 3T2026. Con menor crecimiento, la deuda llegaría a 46,3 % del PIB en 2031, sobre el nivel prudente de 45 %.
- **Cobre:** IFP 4T2025, Cuadro R.7.3. DIPRES publicó solo escenarios de precio **mayor** al supuesto (US$5,15/lb). No hay un escenario oficial de caída del cobre, y no se inventa uno.
- **Tasas:** ni el IFP ni el CFA publicaron una sensibilidad a alza de tasas (hueco). El informe del CFA no se pudo bajar: respondió 429.
