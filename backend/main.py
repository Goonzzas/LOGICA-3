import http.server
import socketserver
import json
import os
import math
import urllib.parse

PORT = 8000
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
JSON_PATH = os.path.join(SCRIPT_DIR, "dict_espanol.json")
EXPANDED_JSON_PATH = os.path.join(SCRIPT_DIR, "palabras_espanol.json")

# Cargar Diccionario en Python
SPANISH_WORDS = []
FREQ_MAP = {}

if os.path.exists(JSON_PATH):
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        for w, freq in data.items():
            SPANISH_WORDS.append(w.lower())
            FREQ_MAP[w.lower()] = freq
else:
    default_words = ["programacion", "algoritmo", "datos", "masivos", "dinamica", "levenshtein", "matriz", "teclado", "predictivo", "ortografia", "hola", "como", "estas"]
    for idx, w in enumerate(default_words):
        SPANISH_WORDS.append(w)
        FREQ_MAP[w] = 1000 - idx * 50

# Incorpora la lista completa del repositorio y mantiene la frecuencia de las
# palabras personalizadas ya incluidas en dict_espanol.json.
if os.path.exists(EXPANDED_JSON_PATH):
    with open(EXPANDED_JSON_PATH, "r", encoding="utf-8") as f:
        for idx, word in enumerate(json.load(f)):
            word = word.lower()
            if word not in FREQ_MAP:
                FREQ_MAP[word] = max(1, 100000 - idx)
            SPANISH_WORDS.append(word)

def levenshtein_dp(s1: str, s2: str):
    n, m = len(s1), len(s2)
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(n + 1): dp[i][0] = i
    for j in range(m + 1): dp[0][j] = j

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j - 1] + cost,
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1
            )

    i, j = n, m
    path = []
    ops = []

    while i > 0 or j > 0:
        path.append({"row": i, "col": j})
        curr = dp[i][j]
        cost = 0 if (i > 0 and j > 0 and s1[i - 1] == s2[j - 1]) else 1

        if i > 0 and j > 0 and curr == dp[i - 1][j - 1] + cost:
            ops.insert(0, {"op": "COINCIDENCIA" if cost == 0 else "SUSTITUCIÓN", "char1": s1[i - 1], "char2": s2[j - 1], "cost": cost})
            i -= 1; j -= 1
        elif i > 0 and curr == dp[i - 1][j] + 1:
            ops.insert(0, {"op": "BORRADO", "char1": s1[i - 1], "char2": "-", "cost": 1})
            i -= 1
        elif j > 0 and curr == dp[i][j - 1] + 1:
            ops.insert(0, {"op": "INSERCIÓN", "char1": "-", "char2": s2[j - 1], "cost": 1})
            j -= 1

    path.append({"row": 0, "col": 0})
    return {"distance": dp[n][m], "matrix": dp, "path": path, "operations": ops}

def levenshtein_distance(s1: str, s2: str):
    """Distancia con memoria lineal para consultar el diccionario completo."""
    if len(s1) > len(s2):
        s1, s2 = s2, s1
    previous = list(range(len(s1) + 1))
    for j, char2 in enumerate(s2, 1):
        current = [j] + [0] * len(s1)
        for i, char1 in enumerate(s1, 1):
            current[i] = min(previous[i] + 1, current[i - 1] + 1,
                             previous[i - 1] + (char1 != char2))
        previous = current
    return previous[-1]

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean_path = path.split('?')[0]
        if clean_path == "/" or clean_path == "/index.html":
            return os.path.join(PUBLIC_DIR, "index.html")
        return os.path.join(PUBLIC_DIR, clean_path.lstrip("/"))

    def do_GET(self):
        if self.path.startswith("/api/health"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            res = {"status": "ok", "engine": "Python 3 HTTP Server", "vocab_size": len(SPANISH_WORDS)}
            self.wfile.write(json.dumps(res).encode("utf-8"))
            return
        super().do_GET()

    def do_POST(self):
        content_len = int(self.headers.get('Content-Length', 0))
        body_bytes = self.rfile.read(content_len) if content_len > 0 else b'{}'
        try:
            req_data = json.loads(body_bytes.decode('utf-8'))
        except:
            req_data = {}

        if self.path.startswith("/api/dp"):
            s1 = req_data.get("s1", "")
            s2 = req_data.get("s2", "")
            res_dp = levenshtein_dp(s1, s2)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res_dp).encode("utf-8"))
            return

        elif self.path.startswith("/api/suggest"):
            query = req_data.get("query", "").strip().lower()
            top_k = req_data.get("top_k", 5)
            clean_query = "".join([c for c in query if c.isalnum()])

            if not clean_query:
                res = {"query": query, "suggestions": []}
            else:
                candidates = []
                for word in SPANISH_WORDS:
                    if abs(len(word) - len(clean_query)) > 3 and not word.startswith(clean_query):
                        continue
                    distance = levenshtein_distance(clean_query, word)
                    freq = FREQ_MAP.get(word, 1)
                    score = distance - (0.3 * math.log10(freq))
                    candidates.append({"word": word, "distance": distance, "freq": freq, "score": score})

                candidates.sort(key=lambda x: x["score"])
                res = {"query": clean_query, "suggestions": candidates[:top_k]}

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))
            return

if __name__ == "__main__":
    print(f"\n=======================================================")
    print(f"🐍 SERVIDOR PYTHON INICIADO EXITOSAMENTE")
    print(f"🌐 Aplicación Web Oficial: http://localhost:{PORT}")
    print(f"📚 Vocabulario Activo: {len(SPANISH_WORDS)} palabras")
    print(f"=======================================================\n")
    with socketserver.TCPServer(("", PORT), RequestHandler) as httpd:
        httpd.serve_forever()
