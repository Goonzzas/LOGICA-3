const express = require('express');
const path = require('path');
const fs = require('fs');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

// Diccionario completo incluido desde words/an-array-of-spanish-words.
let spanishWordsList = [];
let frequencyMap = new Map();

const customWords = require('./backend/dict_espanol.json');
Object.entries(customWords).forEach(([word, freq]) => frequencyMap.set(word.toLowerCase(), freq));

// Static require ensures Vercel bundles the expanded dictionary with each API function.
const expandedWords = require('./backend/palabras_espanol.json');
expandedWords.forEach((word, idx) => {
    const normalizedWord = word.toLowerCase();
    if (!frequencyMap.has(normalizedWord)) {
        frequencyMap.set(normalizedWord, Math.max(1, 100000 - idx));
    }
    spanishWordsList.push(normalizedWord);
});

// Conserva las palabras personalizadas aunque no estén en la lista descargada.
const loadedWords = new Set(spanishWordsList);
for (const word of frequencyMap.keys()) {
    if (!loadedWords.has(word)) spanishWordsList.push(word);
}
console.log(`✅ Diccionario español cargado: ${spanishWordsList.length} palabras.`);

// Algoritmo propio de Levenshtein DP
function levenshteinDP(s1, s2) {
    const n = s1.length;
    const m = s2.length;
    const dp = Array.from({ length: n + 1 }, () => Array(m + 1).fill(0));

    for (let i = 0; i <= n; i++) dp[i][0] = i;
    for (let j = 0; j <= m; j++) dp[0][j] = j;

    for (let i = 1; i <= n; i++) {
        for (let j = 1; j <= m; j++) {
            const cost = (s1[i - 1] === s2[j - 1]) ? 0 : 1;
            dp[i][j] = Math.min(
                dp[i - 1][j - 1] + cost, // Sustitución/Coincidencia
                dp[i - 1][j] + 1,       // Borrado
                dp[i][j - 1] + 1        // Inserción
            );
        }
    }

    // Backtracking
    let i = n, j = m;
    const path = [];
    const ops = [];

    while (i > 0 || j > 0) {
        path.push({ row: i, col: j });
        const curr = dp[i][j];
        const cost = (i > 0 && j > 0 && s1[i - 1] === s2[j - 1]) ? 0 : 1;

        if (i > 0 && j > 0 && curr === dp[i - 1][j - 1] + cost) {
            ops.unshift({ op: cost === 0 ? 'COINCIDENCIA' : 'SUSTITUCIÓN', char1: s1[i - 1], char2: s2[j - 1], cost });
            i--; j--;
        } else if (i > 0 && curr === dp[i - 1][j] + 1) {
            ops.unshift({ op: 'BORRADO', char1: s1[i - 1], char2: '-', cost: 1 });
            i--;
        } else if (j > 0 && curr === dp[i][j - 1] + 1) {
            ops.unshift({ op: 'INSERCIÓN', char1: '-', char2: s2[j - 1], cost: 1 });
            j--;
        }
    }
    path.push({ row: 0, col: 0 });

    return { distance: dp[n][m], matrix: dp, path, operations: ops };
}

// Distancia para búsquedas masivas: usa memoria lineal y no construye la matriz
// completa que solo se necesita para la visualización de /api/dp.
function levenshteinDistance(s1, s2) {
    if (s1.length > s2.length) [s1, s2] = [s2, s1];
    let previous = Array.from({ length: s1.length + 1 }, (_, i) => i);
    let current = new Array(s1.length + 1);
    for (let j = 1; j <= s2.length; j++) {
        current[0] = j;
        for (let i = 1; i <= s1.length; i++) {
            current[i] = Math.min(
                previous[i] + 1,
                current[i - 1] + 1,
                previous[i - 1] + (s1[i - 1] === s2[j - 1] ? 0 : 1)
            );
        }
        [previous, current] = [current, previous];
    }
    return previous[s1.length];
}

// APIs REST
app.get('/api/health', (req, res) => {
    res.json({ status: 'ok', engine: 'Node.js Express', vocab_size: spanishWordsList.length });
});

app.post('/api/dp', (req, res) => {
    const { s1, s2 } = req.body;
    if (!s1 || !s2) return res.status(400).json({ error: 'Se requieren s1 y s2' });
    const result = levenshteinDP(s1, s2);
    res.json(result);
});

app.post('/api/suggest', (req, res) => {
    const { query, top_k = 5 } = req.body;
    if (!query) return res.json({ suggestions: [] });

    const cleanQuery = query.trim().toLowerCase().replace(/[.,\/#!$%\^&\*;:{}=\-_`~()?]/g, "");
    if (!cleanQuery) return res.json({ suggestions: [] });

    const results = [];
    const searchSpace = spanishWordsList;

    for (const word of searchSpace) {
        if (Math.abs(word.length - cleanQuery.length) > 3 && !word.startsWith(cleanQuery)) continue;
        const distance = levenshteinDistance(cleanQuery, word);
        const freq = frequencyMap.get(word) || 1;
        const score = distance - (0.3 * Math.log10(freq));
        results.push({ word, distance, freq, score });
    }

    results.sort((a, b) => a.score - b.score);
    res.json({ query: cleanQuery, suggestions: results.slice(0, top_k) });
});

// `frontend/index.html` es la fuente de la interfaz; así Vercel y npm start
// sirven la misma versión que se edita en el repositorio.
const frontendDir = path.join(__dirname, 'frontend');
app.use(express.static(frontendDir));
app.use('/frontend', express.static(frontendDir));

// Read the page explicitly so Vercel includes it in the Express function bundle.
const mainPage = fs.readFileSync(path.join(frontendDir, 'index.html'), 'utf8');
app.get('*', (req, res) => {
    res.type('html').send(mainPage);
});

if (require.main === module) {
    app.listen(PORT, () => {
        console.log(`
=======================================================`);
        console.log(`🚀 SERVIDOR NODE.JS INICIADO EXITOSAMENTE`);
        console.log(`🌐 Aplicación Web Oficial: http://localhost:${PORT}`);
        console.log(`📚 Vocabulario Activo: ${spanishWordsList.length} palabras`);
        console.log(`=======================================================
`);
    });
}

module.exports = app;
