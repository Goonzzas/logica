"""Algoritmos propios del comparador de secuencias."""

class DPSequenceComparator:
    """Implementaciones propias: Needleman–Wunsch, Smith–Waterman, Levenshtein y LCS."""

    @staticmethod
    def needleman_wunsch(a, b, match=1, mismatch=-1, gap=-1, include_details=True):
        n, m = len(a), len(b)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        tb = [[''] * (m + 1) for _ in range(n + 1)]
        steps = []
        for i in range(1, n + 1):
            dp[i][0], tb[i][0] = i * gap, 'U'
            if include_details: steps.append({'i': i, 'j': 0, 'formula': f"D[{i},0] = {i} × gap({gap})", 'value': dp[i][0]})
        for j in range(1, m + 1):
            dp[0][j], tb[0][j] = j * gap, 'L'
            if include_details: steps.append({'i': 0, 'j': j, 'formula': f"D[0,{j}] = {j} × gap({gap})", 'value': dp[0][j]})
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                sub = match if a[i-1] == b[j-1] else mismatch
                candidates = (dp[i-1][j-1] + sub, dp[i-1][j] + gap, dp[i][j-1] + gap)
                dp[i][j] = max(candidates)
                tb[i][j] = 'D' if candidates[0] == dp[i][j] else ('U' if candidates[1] == dp[i][j] else 'L')
                if include_details: steps.append({'i': i, 'j': j, 'formula': f"max(D[{i-1},{j-1}] + {sub} [diagonal], D[{i-1},{j}] + {gap} [arriba], D[{i},{j-1}] + {gap} [izquierda]) = max{candidates}", 'value': dp[i][j]})
        i, j = n, m
        x, y, path = [], [], [(i, j)]
        while i or j:
            if i and j and tb[i][j] == 'D': x.append(a[i-1]); y.append(b[j-1]); i -= 1; j -= 1
            elif i and (j == 0 or tb[i][j] == 'U'): x.append(a[i-1]); y.append('-'); i -= 1
            else: x.append('-'); y.append(b[j-1]); j -= 1
            path.append((i, j))
        return {'score': dp[n][m], 'a': ''.join(reversed(x)), 'b': ''.join(reversed(y)), 'matrix': dp, 'path': path, 'steps': steps}

    @staticmethod
    def smith_waterman(a, b, match=2, mismatch=-1, gap=-1, include_details=True):
        n, m = len(a), len(b)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        tb = [[''] * (m + 1) for _ in range(n + 1)]
        steps, best, end = [], 0, (0, 0)
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                sub = match if a[i-1] == b[j-1] else mismatch
                cand = (dp[i-1][j-1] + sub, dp[i-1][j] + gap, dp[i][j-1] + gap)
                dp[i][j] = max(0, *cand)
                tb[i][j] = '' if dp[i][j] == 0 else ('D' if cand[0] == dp[i][j] else ('U' if cand[1] == dp[i][j] else 'L'))
                if include_details: steps.append({'i': i, 'j': j, 'formula': f"max(0, diagonal={cand[0]}, arriba={cand[1]}, izquierda={cand[2]})", 'value': dp[i][j]})
                if dp[i][j] > best: best, end = dp[i][j], (i, j)
        i, j = end
        x, y, path = [], [], [(i, j)]
        while i and j and dp[i][j] > 0:
            if tb[i][j] == 'D': x.append(a[i-1]); y.append(b[j-1]); i -= 1; j -= 1
            elif tb[i][j] == 'U': x.append(a[i-1]); y.append('-'); i -= 1
            elif tb[i][j] == 'L': x.append('-'); y.append(b[j-1]); j -= 1
            else: break
            path.append((i, j))
        return {'score': best, 'a': ''.join(reversed(x)), 'b': ''.join(reversed(y)), 'matrix': dp, 'path': path, 'steps': steps}

    @staticmethod
    def levenshtein(a, b, include_details=True):
        n, m = len(a), len(b)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        steps = []
        for i in range(n + 1): dp[i][0] = i
        for j in range(m + 1): dp[0][j] = j
        if include_details:
            for i in range(1, n + 1): steps.append({'i': i, 'j': 0, 'formula': f"D[{i},0] = {i} (borrar {i} caracteres)", 'value': i})
            for j in range(1, m + 1): steps.append({'i': 0, 'j': j, 'formula': f"D[0,{j}] = {j} (insertar {j} caracteres)", 'value': j})
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = 0 if a[i-1] == b[j-1] else 1
                cand = (dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + cost)
                dp[i][j] = min(cand)
                if include_details: steps.append({'i': i, 'j': j, 'formula': f"min(borrar={cand[0]}, insertar={cand[1]}, sustituir/coincidir={cand[2]}; costo={cost})", 'value': dp[i][j]})
        i, j = n, m
        path = [(i, j)]
        while i or j:
            if i and j and dp[i][j] == dp[i-1][j-1] + (a[i-1] != b[j-1]): i -= 1; j -= 1
            elif i and dp[i][j] == dp[i-1][j] + 1: i -= 1
            else: j -= 1
            path.append((i, j))
        return {'score': dp[n][m], 'matrix': dp, 'path': path, 'steps': steps}

    @staticmethod
    def lcs(a, b, include_details=True):
        n, m = len(a), len(b)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        steps = []
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                if a[i-1] == b[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                    formula = f"D[{i-1},{j-1}] + 1 = {dp[i][j]} (letras iguales)"
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                    formula = f"max(D[{i-1},{j}]={dp[i-1][j]}, D[{i},{j-1}]={dp[i][j-1]}) = {dp[i][j]}"
                if include_details: steps.append({'i': i, 'j': j, 'formula': formula, 'value': dp[i][j]})
        i, j, chars, path = n, m, [], [(n, m)]
        while i and j:
            if a[i-1] == b[j-1]: chars.append(a[i-1]); i -= 1; j -= 1
            elif dp[i-1][j] >= dp[i][j-1]: i -= 1
            else: j -= 1
            path.append((i, j))
        return {'score': dp[n][m], 'subsequence': ''.join(reversed(chars)), 'matrix': dp, 'path': path, 'steps': steps}
