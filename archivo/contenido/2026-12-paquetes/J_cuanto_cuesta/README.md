# Paquete J · Lo que te dan y lo que cuesta

Script: `src/congreso/paquete_j.py`. Extiende el paquete G (`archivo/contenido/2026-12-especiales/G_bolsillo`, PR #14): las mismas 8 leyes publicadas desde el 11-mar-2026, con el costo fiscal y el financiamiento según el informe financiero (IF) de DIPRES. Fecha de corte: 14-dic-2026.

## Archivos
- `J1_tabla_principal.csv`: ley, qué cambia, monto y vigencia (de G1), votación en general, IF (número y fecha), costo fiscal, financiamiento y fuente.
- `J2_votacion_general_por_bloque.csv`: copia de G2 (votación en general por bloque, en orden fijo).

## Método
- Los IF se descargaron de dipres.gob.cl (`data/externo/raw/J`) y las cifras se **transcribieron** de los PDF: verificar antes de publicar.
- Se usa el IF más reciente encontrado (sustitutivo o complementario, si existe). Cuando el IF es del mensaje y la ley cambió en la tramitación, se indica en `nota`.
- Signos: en los IF, un número negativo empeora el balance fiscal.

## Huecos
- G5 (bono niñez, boletín 18401-31) y G6 (bonos a taxis y pescadores, boletín 18684-05): no se ubicó su IF.
- G2 (ingreso mínimo): falta el IF de la indicación que fijó $553.553.
- G7 (reconstrucción): el efecto consolidado (Tablas 13 y 14) está en imágenes dentro del PDF.
