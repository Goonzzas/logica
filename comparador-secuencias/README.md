# Comparador de secuencias web

Aplicación web en Streamlit que reutiliza los cuatro algoritmos del notebook: Needleman–Wunsch, Smith–Waterman, Levenshtein y LCS.

## Ejecutar en el computador

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit abre la aplicación en el navegador. En la pestaña **Comparar**, ingresa dos cadenas, escoge el algoritmo y, para los alineamientos, configura los puntajes. ADN/FASTA acepta líneas con números de posición; el programa los elimina. Para que la matriz y sus pasos sean legibles, el comparador limita cada entrada a 250 caracteres y la matriz a 20.000 celdas.

## Secciones de la web

- **Comparar:** cuatro algoritmos, alineamiento con huecos, matriz con camino resaltado y fórmula de la celda seleccionada.
- **Eficiencia:** llamadas de recursión ingenua y celdas de DP para nueve tamaños, tabla y gráfica.
- **Datos reales:** evaluación de diez pares de fragmentos públicos, coordenadas y enlaces a NCBI.
- **Verificaciones:** A1–A4 y cuatro ejemplos adicionales.

## Despliegue compartible

Sube esta carpeta a un repositorio de GitHub y selecciona `app.py` como archivo principal en Streamlit Community Cloud. El despliegue oficial se conecta a un repositorio GitHub y crea una URL `streamlit.app`; revisa la visibilidad del repositorio y de la aplicación antes de compartirla.
