# Comparador de secuencias — Programación dinámica

Aplicación web del mini-proyecto de Algoritmos para Datos Masivos. La página está en `index.html`; los algoritmos propios, en `algoritmos.py`; la función de cálculo para Vercel, en `api/compare.py`.

## Desplegar en Vercel

1. Importa este repositorio en Vercel y establece **Root Directory** en la raíz (`.`).
2. Vercel sirve `index.html` como página y detecta `api/compare.py` como función Python.
3. No hacen falta secretos ni dependencias Python de terceros.

La guía de Vercel documenta que los archivos Python en `/api` se convierten en funciones: https://vercel.com/docs/functions/runtimes/python

## Ejecutar localmente

Con Python 3.12 o posterior:

```bash
python dev_server.py
```

Abre `http://127.0.0.1:8080`.

## Qué incluye

- Needleman–Wunsch global, Smith–Waterman local, Levenshtein y LCS.
- Matriz, alineamiento con huecos y exploración de fórmulas por celda.
- Verificaciones A1–A4, casos extra, comparación de eficiencia y diez pares reales con fuentes NCBI.
- Lector de texto y de ADN/FASTA con números de posición.

Por límite práctico de tabla/API, cada entrada se limita a 150 caracteres y la matriz a 5.000 celdas.
