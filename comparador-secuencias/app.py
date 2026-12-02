import re
import time

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from algoritmos import DPSequenceComparator
from datos_reales import REAL_PAIRS

st.set_page_config(page_title="Comparador de secuencias", page_icon="🧬", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1200px; padding-top: 2rem;}
.hero {padding: 1.35rem 1.6rem; border-radius: 18px; color: white;
       background: linear-gradient(120deg,#102a43,#176b87); margin-bottom: 1rem;}
.hero h1 {margin:0 0 .35rem 0; font-size:2rem;}
.hero p {margin:0; opacity:.92;}
.metric-card {padding:1rem 1.1rem; border:1px solid #d8e3ec; border-radius:14px;
              background:#f5f9fc; min-height:90px;}
.small-note {color:#536575; font-size:.92rem;}
</style>
<div class="hero"><h1>🧬 Comparador de secuencias</h1>
<p>Programación dinámica · Opción A · Universidad de Antioquia</p></div>
""", unsafe_allow_html=True)
st.caption("Needleman–Wunsch · Smith–Waterman · Levenshtein · LCS")


def normalize_input(raw: str, input_kind: str) -> str:
    """Clean FASTA/numbered DNA input or preserve ordinary text spacing."""
    if input_kind == "ADN / FASTA":
        chunks = []
        for line in raw.splitlines():
            if line.lstrip().startswith(">"):
                continue
            line = re.sub(r"^\s*\d+\s*", "", line)
            chunks.append(re.sub(r"[^A-Za-z]", "", line).upper())
        return "".join(chunks)
    return " ".join(raw.strip().split())


def method_result(method, a, b, match, mismatch, gap):
    if method == "Needleman–Wunsch · global":
        return DPSequenceComparator.needleman_wunsch(a, b, match, mismatch, gap)
    if method == "Smith–Waterman · local":
        return DPSequenceComparator.smith_waterman(a, b, match, mismatch, gap)
    if method == "Levenshtein · edición":
        return DPSequenceComparator.levenshtein(a, b)
    return DPSequenceComparator.lcs(a, b)


def result_summary(method, result):
    if method == "Needleman–Wunsch · global":
        return (f"Puntaje global óptimo: **{result['score']}**",
                f"{result['a']}\n{result['b']}")
    if method == "Smith–Waterman · local":
        return (f"Puntaje local óptimo: **{result['score']}**",
                f"{result['a']}\n{result['b']}")
    if method == "Levenshtein · edición":
        return (f"Distancia de edición: **{result['score']}**",
                "Inserción, borrado y sustitución tienen costo 1.")
    return (f"LCS de longitud **{result['score']}**",
            f"Subsecuencia: **{result['subsequence']}**")


def show_matrix(a, b, result):
    matrix = result["matrix"]
    row_labels = [f"{i} · {ch}" for i, ch in enumerate("∅" + a)]
    col_labels = [f"{j} · {ch}" for j, ch in enumerate("∅" + b)]
    frame = pd.DataFrame(matrix, index=row_labels, columns=col_labels)
    path = set(result.get("path", []))
    styles = pd.DataFrame("", index=frame.index, columns=frame.columns)
    for i, j in path:
        if i < len(styles.index) and j < len(styles.columns):
            styles.iloc[i, j] = "background-color: #b7e4c7; color: #12352a; font-weight: bold"
    styled = frame.style.apply(lambda _: styles, axis=None)
    st.dataframe(styled, width="stretch", height=min(480, 100 + 34 * len(matrix)))
    st.caption("Las celdas verdes forman el camino de reconstrucción (traceback). ∅ representa la cadena vacía.")


compare_tab, efficiency_tab, data_tab, tests_tab = st.tabs([
    "🔎 Comparar", "📈 Eficiencia", "🧬 Datos reales", "✅ Verificaciones"
])

with compare_tab:
    st.subheader("Compara dos textos o secuencias")
    st.write("Para textos, usa frases cortas. Para ADN, puedes pegar una secuencia o un fragmento FASTA con posiciones y espacios.")
    with st.form("compare_form"):
        method = st.selectbox("Algoritmo", [
            "Needleman–Wunsch · global",
            "Smith–Waterman · local",
            "Levenshtein · edición",
            "LCS · subsecuencia",
        ])
        input_kind = st.radio("Tipo de entrada", ["Texto", "ADN / FASTA"], horizontal=True)
        col_a, col_b = st.columns(2)
        with col_a:
            raw_a = st.text_area("Secuencia o texto 1", "GATTACA", height=115)
        with col_b:
            raw_b = st.text_area("Secuencia o texto 2", "GCATGCU", height=115)
        if method in ("Needleman–Wunsch · global", "Smith–Waterman · local"):
            s1, s2, s3 = st.columns(3)
            match = s1.number_input("Coincidencia", value=1, step=1)
            mismatch = s2.number_input("Diferencia", value=-1, step=1)
            gap = s3.number_input("Hueco", value=-1, step=1)
        else:
            match, mismatch, gap = 1, -1, -1
            st.caption("Este algoritmo no usa puntajes de coincidencia, diferencia ni hueco.")
        submitted = st.form_submit_button("Comparar", type="primary", width="stretch")

    if submitted:
        a = normalize_input(raw_a, input_kind)
        b = normalize_input(raw_b, input_kind)
        if not a and not b:
            st.error("Ingresa al menos una secuencia.")
        elif max(len(a), len(b)) > 250 or (len(a) + 1) * (len(b) + 1) > 20_000:
            st.error("Para mostrar la matriz paso a paso, usa entradas de hasta 250 caracteres y menos de 20.000 celdas. En ADN, pega un fragmento más corto.")
        else:
            result = method_result(method, a, b, match, mismatch, gap)
            st.session_state["comparison"] = {
                "method": method, "a": a, "b": b, "result": result
            }

    current = st.session_state.get("comparison")
    if current:
        method = current["method"]
        result = current["result"]
        a, b = current["a"], current["b"]
        headline, detail = result_summary(method, result)
        st.markdown(f"### {headline}")
        if method in ("Needleman–Wunsch · global", "Smith–Waterman · local"):
            st.code(detail, language=None)
        else:
            st.markdown(detail)
        st.markdown("#### Matriz y ruta")
        show_matrix(a, b, result)
        steps = result.get("steps", [])
        if steps:
            st.markdown("#### Explora el cálculo celda por celda")
            k = st.slider("Paso", 0, len(steps) - 1, 0, key=f"step_{method}_{len(a)}_{len(b)}")
            step = steps[k]
            st.info(f"Paso {k + 1} de {len(steps)} · Celda D[{step['i']},{step['j']}] = {step['value']}\n\n{step['formula']}")

with efficiency_tab:
    st.subheader("Recursión sin memoria frente a programación dinámica")
    st.write("El conteo de llamadas muestra el trabajo repetido de la recursión. La tabla DP resuelve cada celda una vez; sus celdas crecen como (n+1)×(m+1).")
    if st.button("Ejecutar comparación de eficiencia", type="primary"):
        lengths = list(range(1, 10))
        recursive_counts, dp_cells, recursive_times, dp_times = [], [], [], []
        base_a, base_b = "GATTACAGA", "GCATGCUGC"
        for n in lengths:
            a, b = base_a[:n], base_b[:n]
            calls = [0]
            def recursive(i, j):
                calls[0] += 1
                if i == 0: return j
                if j == 0: return i
                cost = 0 if a[i-1] == b[j-1] else 1
                return min(recursive(i-1,j)+1, recursive(i,j-1)+1,
                           recursive(i-1,j-1)+cost)
            t0 = time.perf_counter(); rec_value = recursive(n, n); recursive_times.append(time.perf_counter()-t0)
            recursive_counts.append(calls[0])
            t0 = time.perf_counter(); dp_value = DPSequenceComparator.levenshtein(a,b)["score"]; dp_times.append(time.perf_counter()-t0)
            assert rec_value == dp_value
            dp_cells.append((n+1)*(n+1))
        frame = pd.DataFrame({"Longitud N=M":lengths,"Llamadas recursivas":recursive_counts,
                              "Celdas DP":dp_cells,"Tiempo recursivo (s)":recursive_times,
                              "Tiempo DP (s)":dp_times})
        st.session_state["efficiency"] = frame
    if "efficiency" in st.session_state:
        frame = st.session_state["efficiency"]
        st.dataframe(frame, width="stretch", hide_index=True)
        plot_data = frame.set_index("Longitud N=M")[["Llamadas recursivas", "Celdas DP"]]
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.plot(plot_data.index, plot_data["Llamadas recursivas"], "o-", label="Recursión · llamadas")
        ax.plot(plot_data.index, plot_data["Celdas DP"], "s-", label="DP · celdas")
        ax.set_yscale("log"); ax.set_xlabel("Longitud de cada secuencia")
        ax.set_ylabel("Operaciones contadas (escala log)")
        ax.set_title("La DP evita recalcular los mismos subproblemas")
        ax.grid(True, which="both", alpha=.25); ax.legend(); fig.tight_layout()
        st.pyplot(fig); plt.close(fig)
        st.info(f"Para N=9: recursión = {int(frame.iloc[-1]['Llamadas recursivas']):,} llamadas; DP = {int(frame.iloc[-1]['Celdas DP'])} celdas. Los tiempos varían según el equipo; por eso el conteo de operaciones es más estable.")

with data_tab:
    st.subheader("Diez pares reales de fragmentos genómicos")
    st.markdown("Fuente: [SARS‑CoV‑2 Wuhan‑Hu‑1, GenBank MN908947.3](https://www.ncbi.nlm.nih.gov/nuccore/MN908947.3) y [coronavirus RaTG13, GenBank MN996532.1](https://www.ncbi.nlm.nih.gov/nuccore/MN996532.1). Los fragmentos son ventanas de 60 bases; las coordenadas 1-based están en la tabla. Ventanas de RaTG13 se localizaron buscando mayor coincidencia dentro de ±1.000 bases de la coordenada correspondiente de Wuhan‑Hu‑1.")
    st.caption("Los datos están incluidos para que la aplicación no dependa de conexión a NCBI al ejecutarse.")
    if st.button("Evaluar los 10 pares", type="primary"):
        rows=[]
        for p in REAL_PAIRS:
            nw=DPSequenceComparator.needleman_wunsch(p["seq1"],p["seq2"],1,-1,-1)
            sw=DPSequenceComparator.smith_waterman(p["seq1"],p["seq2"],2,-1,-1)
            lev=DPSequenceComparator.levenshtein(p["seq1"],p["seq2"])["score"]
            rows.append({"Par":p["id"],"Wuhan-Hu-1":f"{p['wuhan_start_1based']}–{p['wuhan_end_1based']}",
                         "RaTG13":f"{p['ratg13_start_1based']}–{p['ratg13_end_1based']}",
                         "Longitudes":"60 / 60","NW global":nw["score"],
                         "SW local":sw["score"],"Levenshtein":lev,
                         "Diferencias posición a posición":sum(x!=y for x,y in zip(p["seq1"],p["seq2"]))})
        st.session_state["real_results"] = pd.DataFrame(rows)
    if "real_results" in st.session_state:
        st.dataframe(st.session_state["real_results"], width="stretch", hide_index=True)
        st.success("Evaluados los 10 pares citados.")

with tests_tab:
    st.subheader("Verificaciones del taller y pruebas adicionales")
    if st.button("Ejecutar todas las pruebas", type="primary"):
        checks=[]
        lev=DPSequenceComparator.levenshtein("kitten","sitting")["score"]
        checks.append(("A1 · kitten / sitting",lev,3,lev==3))
        nw=DPSequenceComparator.needleman_wunsch("GATTACA","GCATGCU",1,-1,-1)["score"]
        checks.append(("A2 · GATTACA / GCATGCU",nw,0,nw==0))
        lcs=DPSequenceComparator.lcs("AGGTAB","GXTXAYB")
        checks.append(("A3 · AGGTAB / GXTXAYB",f"{lcs['score']} ({lcs['subsequence']})","4 (GTAB)",lcs['score']==4 and lcs['subsequence']=='GTAB'))
        a4=DPSequenceComparator.needleman_wunsch("ACGT","",1,-1,-1)["score"]
        checks.append(("A4 · ACGT / cadena vacía",a4,-4,a4==-4))
        extra_nw=DPSequenceComparator.needleman_wunsch("ACGT","ACGT",1,-1,-1)
        checks.append(("Extra · NW identidad",extra_nw['score'],4,extra_nw['score']==4))
        extra_lev=DPSequenceComparator.levenshtein("gato","pato")["score"]
        checks.append(("Extra · Levenshtein gato / pato",extra_lev,1,extra_lev==1))
        extra_lcs=DPSequenceComparator.lcs("ABCBDAB","BDCABA")
        checks.append(("Extra · LCS ABCBDAB / BDCABA",extra_lcs['score'],4,extra_lcs['score']==4))
        extra_sw=DPSequenceComparator.smith_waterman("TTACGTAA","GGACGTCC",2,-1,-1)
        checks.append(("Extra · Smith–Waterman local",extra_sw['score'],8,extra_sw['score']==8))
        for name, got, expected, ok in checks:
            st.write(f"{'✅' if ok else '❌'} **{name}** · esperado: `{expected}` · obtenido: `{got}`")
        st.session_state["all_tests_passed"] = all(c[3] for c in checks)
        if st.session_state["all_tests_passed"]:
            st.success("Pasaron las verificaciones obligatorias y las pruebas adicionales.")
        else:
            st.error("Al menos una prueba falló.")

st.divider()
st.caption("Proyecto académico · Las matrices se calculan con implementaciones propias de programación dinámica.")
