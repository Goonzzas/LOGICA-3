# 📘 Proyecto v4.0: Teclado Predictivo y Corrector Ortográfico DP
**Asignatura:** Algoritmos para Datos Masivos — Universidad de Antioquia (UdeA)  
**Opción de Proyecto:** Opción A — Programación Dinámica (Comparador de Secuencias)

---

## 🚀 Guía de Instalación y Ejecución Rápida

### Diccionario
El proyecto incluye la lista de [words/an-array-of-spanish-words](https://github.com/words/an-array-of-spanish-words), con 636.598 entradas, en `backend/palabras_espanol.json`. La lista se distribuye bajo licencia MIT; se conserva una copia en `backend/LICENSE-diccionario.txt`. El diccionario personalizado `backend/dict_espanol.json` se combina con esa lista y mantiene sus frecuencias.

### Opción 1: Ejecutar con Node.js (Servidor Principal)
1. Abre tu terminal en la carpeta principal del proyecto `proyecto_teclado_angular_python-v4`.
2. Instala las dependencias y arranca el servidor con una sola orden:
   ```bash
   npm install
   node .
   ```
3. Abre tu navegador en **`http://localhost:3000`**.

### Opción 2: Ejecutar con Python
1. Abre tu terminal en la carpeta `backend/`:
   ```bash
   cd backend
   python main.py
   ```
2. Abre tu navegador en **`http://localhost:8000`**.

---

## 🌟 Características de la Interfaz Web (Miniproyecto UdeA)
- **Vista Oficial Completa:** Incorpora la interfaz completa con diseño IBM Carbon System y Tailwind CSS.
- **Editor de Ancho Completo (`100% Width`):** Edición reactiva con limpieza automática de signos de puntuación.
- **Sugerencias e Corrección Ortográfica:** Muestra las palabras más afines en botones interactivos con autocompletado por clic y subrayado ondulado en rojo para errores.
- **Tablero de Trazabilidad DP:** Visualización de la matriz $(N+1) \times (M+1)$ celda por celda con el **camino de backtracking resaltado en azul**.
- **Log de Operaciones:** Historial secuencial de coincidencia, sustitución, inserción y borrado.
- **Pruebas Obligatorias UdeA:** Suite automatizada con los 4 casos exigidos por el docente (`kitten` vs `sitting`, `GATTACA` vs `GCATGCU`, etc.).
- **Análisis de Eficiencia:** Comparación empírica $O(3^N)$ vs $O(N \cdot M)$ con gráficas dinámicas en Chart.js.
