import json
import re
import time
from http.server import BaseHTTPRequestHandler

from algoritmos import DPSequenceComparator
from datos_reales import REAL_PAIRS

MAX_CHARS = 10_000
MAX_CELLS = 1_000_000


def normalize(raw, input_kind):
    if input_kind == "dna":
        chunks = []
        for line in raw.splitlines():
            if line.lstrip().startswith(">"):
                continue
            line = re.sub(r"^\s*\d+\s*", "", line)
            chunks.append(re.sub(r"[^A-Za-z]", "", line).upper())
        return "".join(chunks)
    return " ".join(raw.strip().split())


def compare(payload):
    method = payload.get("method")
    a = normalize(str(payload.get("sequence1", "")), payload.get("input_kind", "text"))
    b = normalize(str(payload.get("sequence2", "")), payload.get("input_kind", "text"))
    if not a and not b:
        raise ValueError("Ingresa al menos una secuencia.")
    if max(len(a), len(b)) > MAX_CHARS or (len(a) + 1) * (len(b) + 1) > MAX_CELLS:
        raise ValueError("El análisis admite hasta 10.000 caracteres por entrada y 1.000.000 de celdas. Prueba con fragmentos más cortos.")
    details = max(len(a), len(b)) <= 150 and (len(a) + 1) * (len(b) + 1) <= 5_000
    match = int(payload.get("match", 1))
    mismatch = int(payload.get("mismatch", -1))
    gap = int(payload.get("gap", -1))

    if method == "nw":
        result = DPSequenceComparator.needleman_wunsch(a, b, match, mismatch, gap, include_details=details)
        summary = {"label": "Puntaje global óptimo", "value": result["score"]}
        alignment = [result["a"], result["b"]]
    elif method == "sw":
        result = DPSequenceComparator.smith_waterman(a, b, match, mismatch, gap, include_details=details)
        summary = {"label": "Puntaje local óptimo", "value": result["score"]}
        alignment = [result["a"], result["b"]]
    elif method == "lev":
        result = DPSequenceComparator.levenshtein(a, b, include_details=details)
        summary = {"label": "Distancia de edición", "value": result["score"]}
        alignment = None
    elif method == "lcs":
        result = DPSequenceComparator.lcs(a, b, include_details=details)
        summary = {"label": "Longitud LCS", "value": result["score"]}
        alignment = None
        summary["subsequence"] = result["subsequence"]
    else:
        raise ValueError("Selecciona un algoritmo válido.")

    return {"sequence1": a, "sequence2": b, "summary": summary,
            "alignment": alignment, "matrix": result["matrix"] if details else None,
            "path": result.get("path", []) if details else [],
            "steps": result.get("steps", []) if details else [],
            "details_available": details}


def run_tests():
    checks = []
    def add(name, got, expected, ok):
        checks.append({"name": name, "got": got, "expected": expected, "passed": bool(ok)})

    a1 = DPSequenceComparator.levenshtein("kitten", "sitting")["score"]
    add("A1 · kitten / sitting", a1, 3, a1 == 3)
    a2 = DPSequenceComparator.needleman_wunsch("GATTACA", "GCATGCU", 1, -1, -1)["score"]
    add("A2 · GATTACA / GCATGCU", a2, 0, a2 == 0)
    a3 = DPSequenceComparator.lcs("AGGTAB", "GXTXAYB")
    add("A3 · AGGTAB / GXTXAYB", f"{a3['score']} ({a3['subsequence']})", "4 (GTAB)", a3["score"] == 4 and a3["subsequence"] == "GTAB")
    a4 = DPSequenceComparator.needleman_wunsch("ACGT", "", 1, -1, -1)["score"]
    add("A4 · ACGT / cadena vacía", a4, -4, a4 == -4)
    nw_same = DPSequenceComparator.needleman_wunsch("ACGT", "ACGT", 1, -1, -1)["score"]
    add("Extra · NW identidad", nw_same, 4, nw_same == 4)
    lev = DPSequenceComparator.levenshtein("gato", "pato")["score"]
    add("Extra · Levenshtein gato / pato", lev, 1, lev == 1)
    lcs = DPSequenceComparator.lcs("ABCBDAB", "BDCABA")["score"]
    add("Extra · LCS ABCBDAB / BDCABA", lcs, 4, lcs == 4)
    sw = DPSequenceComparator.smith_waterman("TTACGTAA", "GGACGTCC", 2, -1, -1)["score"]
    add("Extra · Smith–Waterman local", sw, 8, sw == 8)
    return checks


def run_benchmark():
    rows = []
    base_a, base_b = "GATTACAGA", "GCATGCUGC"
    for n in range(1, 10):
        a, b, calls = base_a[:n], base_b[:n], [0]
        def recursive(i, j):
            calls[0] += 1
            if i == 0: return j
            if j == 0: return i
            cost = 0 if a[i - 1] == b[j - 1] else 1
            return min(recursive(i - 1, j) + 1,
                       recursive(i, j - 1) + 1,
                       recursive(i - 1, j - 1) + cost)
        started = time.perf_counter()
        recursive(n, n)
        recursive_seconds = time.perf_counter() - started
        started = time.perf_counter()
        DPSequenceComparator.levenshtein(a, b)
        dp_seconds = time.perf_counter() - started
        rows.append({"length": n, "recursive_calls": calls[0],
                     "dp_cells": (n + 1) * (n + 1),
                     "recursive_seconds": recursive_seconds,
                     "dp_seconds": dp_seconds})
    return rows


def evaluate_real_pairs():
    rows = []
    for pair in REAL_PAIRS:
        nw = DPSequenceComparator.needleman_wunsch(pair["seq1"], pair["seq2"], 1, -1, -1)
        sw = DPSequenceComparator.smith_waterman(pair["seq1"], pair["seq2"], 2, -1, -1)
        lev = DPSequenceComparator.levenshtein(pair["seq1"], pair["seq2"])["score"]
        rows.append({"pair": pair["id"],
                     "wuhan_interval": f"{pair['wuhan_start_1based']}–{pair['wuhan_end_1based']}",
                     "ratg13_interval": f"{pair['ratg13_start_1based']}–{pair['ratg13_end_1based']}",
                     "nw_score": nw["score"], "sw_score": sw["score"],
                     "levenshtein": lev})
    return rows


def dispatch(payload):
    mode = payload.get("mode", "compare")
    if mode == "compare":
        return compare(payload)
    if mode == "tests":
        return {"checks": run_tests()}
    if mode == "benchmark":
        return {"rows": run_benchmark()}
    if mode == "real_pairs":
        return {"rows": evaluate_real_pairs()}
    raise ValueError("Solicitud desconocida.")


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path.rstrip("/") != "/api/compare":
            self.send_error(404, "No encontrado")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 3_000_000:
                raise ValueError("La solicitud es demasiado grande.")
            payload = json.loads(self.rfile.read(length) or b"{}")
            result = dispatch(payload)
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            body = json.dumps({"error": str(error)}, ensure_ascii=False).encode("utf-8")
            self.send_response(400)
        except Exception:
            body = json.dumps({"error": "No se pudo procesar la solicitud."}).encode("utf-8")
            self.send_response(500)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return
