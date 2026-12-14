# Paquete R · ¿Alcanza el sueldo?

Script: `src/congreso/paquete_r.py` (lector BCCh en `src/congreso/externo.py`). Fecha de corte: 14-dic-2026. Último dato de remuneraciones: oct-2026; de IPC: nov-2026.

## Archivos
- `R1_tabla_principal.csv`: diciembre de cada año 2018–2025 y el último mes disponible. Variación en 12 meses de las remuneraciones nominales y reales, índice real, IPC general y tres divisiones, canasta básica y desocupación anual.
- `R2_mensual.csv`: serie mensual completa desde 2018.
- `R3_canasta_basica.csv`: valor de la canasta básica de alimentos (CBA) por persona, con su metodología y URL del PDF.
- `R4_brechas_sexo.csv`: desocupación e informalidad según sexo (transcritas de boletines del INE).

## Fuentes y método
- **Remuneraciones (IR) e IPC:** INE, publicados en la Base de Datos Estadísticos del Banco Central (cuadros citados en el script). Se usan las series empalmadas a base 2023.
- **Divisiones del IPC:** base 2018 hasta dic-2023 y base 2023 desde ene-2024. La variación en 12 meses se calcula dentro de cada base, sin mezclarlas.
- **«Arriendo» y «electricidad»:** no existen como división del IPC. **Decisión de método:** se usa la división *Vivienda y servicios básicos*, que incluye ambos. El detalle por producto está en los boletines del INE (por agregar).
- **Canasta básica:** Ministerio de Desarrollo Social, PDF mensuales. **Corte de serie:** hasta dic-2025 rige la metodología 2012; desde ene-2026, la metodología 2024 (canasta saludable). El salto de $70.857 a $89.xxx entre dic-2025 y ene-2026 es metodológico, no un alza de precios. No se deben comparar entre sí.
- **Desocupación:** tasa anual del INE según el FMI WEO (LUR). El cuadro mensual del BCCh vino vacío; queda en la lista de reintentos.

## Huecos
- Desocupación mensual y por región (cuadro BCCh/INE por reintentar).
- Diferencias por tramo de ingreso: requieren CASEN o la ESI del INE (por agregar).
- Arriendo y electricidad por producto: boletín del IPC (por transcribir).
- Los boletines del ENE y de informalidad son de comienzos de 2026; hay versiones más nuevas por bajar.
