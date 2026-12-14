# Paquete O · Chile comparado

Script: `src/congreso/paquete_o.py` (`PYTHONPATH=src python -m congreso.paquete_o`). Fecha de corte: 14-dic-2026.

Países: Chile, Alemania, España, Reino Unido, Estados Unidos, Uruguay, Perú y Colombia. Los mismos indicadores para todos.

## Archivos
- `O1_tabla_principal.csv`: sistema de gobierno, sistema electoral, umbral legal, censura constructiva, disolución del parlamento, V-Dem (democracia liberal) 2015 y 2025, y duración media de los gabinetes.
- `O2_largo.csv`: lo mismo, con fuente legal y cifras sin redondear.
- `O3_nep_parlgov.csv`: número efectivo de partidos (NEP) por elección según ParlGov (solo DEU, ESP y GBR; es apoyo, no va al post).
- `O4_vdem_serie.csv`: serie V-Dem 1970–2025 de los 8 países.

## Fuentes y método
- **Reglas institucionales:** se transcribieron de la constitución o ley electoral citada en `fuente_legal`. Es una tabla curada: hay que verificar cada fila contra el texto legal antes de publicar. Perú volvió al bicameralismo en 2026, así que la valla y la distribución de escaños se refieren a su nuevo Congreso.
- **V-Dem v16** (`v2x_libdem`, índice de democracia liberal entre 0 y 1): subconjunto en `data/externo/vdem/` con su URL y huella del archivo.
- **Duración de gabinetes:** ParlGov (versión development, descargada el 14-dic-2026). Un gabinete dura desde su inicio hasta el inicio del siguiente; se promedian los gabinetes iniciados desde 1990 y que ya terminaron. **Decisión de método:** el indicador solo existe en sistemas parlamentarios (DEU, ESP, GBR). En los presidenciales no hay «caída de gobierno» equivalente, así que queda vacío. No es un dato faltante.
- **NEP:** ParlGov no cubre CHL, USA, URY, PER ni COL, y su versión descargada llega solo hasta 2021 (DEU) y 2019 (ESP, GBR). Para tener el mismo indicador en los 8 países se usará el índice de Gallagher (*Election Indices*, TCD), que ya está en la segunda ronda de descargas.
- **Confianza en el Parlamento:** Latinobarómetro no cubre a los europeos ni a EE.UU. Se usará la Encuesta Mundial de Valores (WVS), ola 7, que exige registro (está en la lista de archivos por subir).

## Huecos
- NEP comparable (Gallagher): ronda 2.
- Confianza en el Parlamento (WVS ola 7): archivo por subir.
- ParlGov no incluye los gabinetes posteriores a 2021–2022.
