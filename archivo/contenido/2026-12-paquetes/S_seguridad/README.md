# Paquete S · Seguridad comparada

Script: `src/congreso/paquete_s.py`. Fecha de corte: 14-dic-2026.

## Archivos
- `S1_homicidios_comparados.csv` / `S2_…_largo.csv`: tasa de homicidios intencionales por 100.000 habitantes, 2010–2023. Chile, Perú, Colombia, Argentina, Uruguay, México y Brasil.
- `S3_homicidios_chile_oficial.csv`: víctimas de homicidio consumado y tasa en Chile, 2018–2025 (fuente oficial chilena).
- `S4_enusc_2024_2025.csv`: victimización y percepción (ENUSC 2025, 136 comunas).

## Fuentes y método
- **Comparación internacional:** Banco Mundial `VC.IHR.PSRC.P5`, que replica la serie de UNODC. Es la misma fuente y definición para los 7 países. **Decisión de método:** para comparar países se usa solo esta serie, también para Chile. La cifra oficial chilena (SPD) va aparte, porque usa otras proyecciones de población: por ejemplo, 2018 = 4,4 (UNODC) frente a 4,5 (SPD).
- La serie internacional llega hasta 2023. El archivo directo de UNODC (con 2024) respondió 404 y queda en la lista por subir.
- **Chile 2018–2025:** Informe Nacional de Víctimas de Homicidios Consumados 2025 (SPD), tasas con proyecciones INE 2024. Transcrita.
- **ENUSC:** síntesis nacional 2025. Las cifras de 2024 se derivan restando la diferencia publicada. **Años no comparables:** desde 2023 la muestra pasó de 102 a 136 comunas. La serie larga 2015–2025 solo es comparable con las 102 comunas y sus factores de expansión; el PDF trae esa serie solo como gráfico, así que falta el archivo de datos.

## Huecos
- Serie histórica ENUSC 2015–2025 (102 comunas) y victimización por nivel socioeconómico: requieren la base o los tabulados de la ENUSC 2025 del INE (por subir).
- Homicidios 2024 de los otros países: archivo de UNODC (por subir).
- CEAD (cead.spd.gob.cl) no respondió desde GitHub.
