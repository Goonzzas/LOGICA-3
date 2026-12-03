# Miniproyecto: teclado predictivo y corrector ortográfico

| Datos académicos |  |
| --- | --- |
| Asignatura | Algoritmos para Datos Masivos, Universidad de Antioquia (UdeA) |
| Tema | Programación dinámica y comparación de secuencias |
| Docente | ORTIZ GARCIA RONALD AKERMAN |
| Integrantes | [Nombres del equipo] |
| Fecha de entrega | [Fecha de entrega] |

## Presentación

Este proyecto implementa un teclado predictivo y corrector ortográfico para español. Cuando una persona escribe una palabra, el sistema compara esa entrada con un diccionario y propone palabras cercanas. La comparación principal usa la **Distancia de Levenshtein**, calculada mediante programación dinámica.

La matriz de programación dinámica permite observar cómo se obtiene la distancia entre dos palabras. Además, el algoritmo reconstruye una secuencia mínima de operaciones para mostrar coincidencias, inserciones, borrados y sustituciones.

## Objetivos

- Aplicar programación dinámica a un problema de comparación de cadenas.
- Calcular el número mínimo de inserciones, borrados y sustituciones entre dos palabras.
- Integrar la distancia en un corrector que consulta un diccionario español y ordena sugerencias.
- Mostrar la matriz y el camino de cálculo para facilitar la explicación del algoritmo.
- Verificar el comportamiento con ejemplos conocidos y casos de borde.

## ¿Cómo funciona la aplicación?

1. La persona escribe texto o una palabra en el editor.
2. El servidor normaliza la entrada y consulta las palabras disponibles en el diccionario.
3. Para cada candidata calcula la distancia de edición. También considera la frecuencia de uso para ordenar palabras similares.
4. La página presenta las sugerencias. Al elegir **Trazar**, muestra la matriz, su resultado y el camino que reconstruyó el algoritmo.

Para buscar en un diccionario grande, el servidor usa una variante que conserva únicamente dos filas de la matriz. Para enseñar el proceso, la función de trazabilidad calcula y conserva la matriz completa.

## Guía de uso de la interfaz

### Escribir y corregir texto

1. Escribe una palabra en **Texto de entrada**. La palabra activa se determina por la posición del cursor.
2. Consulta las sugerencias que aparecen en el panel de la derecha y en la barra predictiva del teclado táctil.
3. Usa **Criterio de ordenamiento** para elegir el orden equilibrado entre distancia y frecuencia, menor distancia Levenshtein o mayor similitud LCS.
4. Cambia el **Umbral máximo Levenshtein** para limitar las sugerencias a 2, 3 o 4 ediciones. Los prefijos pueden mostrarse aunque superen ese umbral.
5. Selecciona una sugerencia para reemplazar la palabra activa. La aplicación conserva la mayúscula inicial cuando corresponde y actualiza la frecuencia de uso.
6. **Ocultar teclado táctil** y **Mostrar teclado táctil** alternan el teclado en pantalla. **Limpiar texto** vacía el editor.

### Trazar la matriz

Abre la pestaña **Trazabilidad DP (Matriz y Backtracking)**. Allí se puede comparar una secuencia de origen A con una secuencia objetivo B, elegir Levenshtein y ajustar los costos. Los campos admiten secuencias de hasta 20 caracteres.

- Usa **Inicio**, **Anterior**, **Siguiente**, **Reproducir** o **Tabla completa** para recorrer el llenado de la matriz.
- Selecciona una celda para leer su valor y la explicación del cálculo.
- La ruta resaltada enseña cómo el backtracking vuelve desde el resultado hasta el origen.
- **Intercambiar A ↔ B** cambia el orden de las secuencias.
- Para abrir el trazador desde una sugerencia, pulsa **Trazar** en esa palabra.

### Verificaciones, eficiencia y diccionario

- **Casos de Verificación:** pulsa **Ejecutar verificación** para volver a calcular los cuatro casos académicos y revisar los doce pares de corrección en español. Los casos permiten abrir su matriz.
- **Comparación de Eficiencia:** ajusta el tamaño de entrada y la escala para comparar la recursión ingenua con programación dinámica. La interfaz limita el tamaño de la recursión para evitar que bloquee el navegador.
- **Diccionario Español:** busca palabras, filtra por categoría, agrega una palabra personalizada o reinicia las frecuencias de uso. El reinicio requiere una segunda confirmación.

La página también muestra indicadores de tamaño del vocabulario, sugerencias aceptadas, traza activa y estado de los casos académicos.

Las palabras que se agregan desde el panel se incorporan al diccionario manejado por la interfaz; esta acción no modifica los archivos JSON del servidor. El vocabulario de sugerencias del backend se mantiene en los archivos JSON del repositorio.

## Algoritmo de Levenshtein

Sean `s1` y `s2` las palabras que queremos comparar. La matriz `dp` tiene `len(s1) + 1` filas y `len(s2) + 1` columnas. Cada celda `dp[i][j]` guarda el mínimo número de operaciones para transformar los primeros `i` caracteres de `s1` en los primeros `j` caracteres de `s2`.

### Inicialización

- `dp[i][0] = i`: para convertir los primeros `i` caracteres en una palabra vacía, hay que borrarlos.
- `dp[0][j] = j`: para convertir una palabra vacía en los primeros `j` caracteres, hay que insertarlos.

### Regla para llenar cada celda

El algoritmo compara tres opciones y guarda la de menor costo:

```text
costo = 0 si los caracteres son iguales; de lo contrario, 1

dp[i][j] = mínimo de:
    dp[i-1][j-1] + costo   # coincidencia o sustitución
    dp[i-1][j]   + 1       # borrado
    dp[i][j-1]   + 1       # inserción
```

La última celda, `dp[len(s1)][len(s2)]`, contiene la distancia final. La función `levenshtein_dp` de [`backend/main.py`](backend/main.py) implementa esta versión en Python.

### Reconstrucción de operaciones

Después de llenar la matriz, el algoritmo empieza en la última celda y retrocede hacia el origen. Comprueba qué celda anterior pudo producir el valor actual:

- La diagonal representa una coincidencia o una sustitución.
- La celda de arriba representa un borrado.
- La celda de la izquierda representa una inserción.

El recorrido guarda las posiciones en `path` y las operaciones en `operations`. La API devuelve esos datos junto con la matriz y la distancia para que la interfaz pueda visualizarlos.

### Ejemplo

Si se compara `algortmo` con `algoritmo`, falta insertar la letra `i`. Por eso la distancia de Levenshtein es **1** y `algoritmo` puede aparecer como sugerencia.

### Costo computacional

Para palabras de longitudes `n` y `m`, la matriz completa necesita **O(n × m)** tiempo y **O(n × m)** memoria. La versión de búsqueda en `levenshtein_distance` mantiene solo la fila anterior y la actual: conserva **O(n × m)** tiempo y reduce la memoria a **O(min(n, m))**.

## Verificación

La interfaz incluye casos de verificación académicos y ejemplos adicionales en español. Entre ellos se encuentran:

| Caso | Entrada | Resultado esperado |
| --- | --- | --- |
| Distancia de Levenshtein | `kitten` → `sitting` | 3 operaciones |
| Alineamiento global | `GATTACA` frente a `GCATGCU` | Puntaje óptimo 0 |
| Subsecuencia común más larga | `AGGTAB` frente a `GXTXAYB` | Longitud 4: `GTAB` |
| Caso de cadena vacía | `ACGT` frente a una cadena vacía | Puntaje −4 para el caso de alineamiento |

El caso de Levenshtein comprueba la distancia de edición. Los otros casos verifican algoritmos de programación dinámica que también se presentan en la interfaz. La sección de verificación muestra el resultado obtenido frente al esperado.

## Estructura del proyecto

```text
.
├── api/                    # Adaptadores de las rutas para Vercel
├── backend/
│   ├── main.py              # Servidor local Python y algoritmos de Levenshtein
│   ├── dict_espanol.json    # Palabras personalizadas y frecuencias
│   ├── palabras_espanol.json # Diccionario español ampliado
│   └── LICENSE-diccionario.txt
├── public/
│   └── index.html           # Interfaz, teclado, trazabilidad y verificación
├── index.js                 # Servidor Express y API usada por el despliegue Node.js
├── package.json
└── vercel.json              # Configuración de funciones y archivos incluidos
```

## Implementación y arquitectura

El repositorio contiene la interfaz web y dos opciones de servidor. La interfaz está en `public/index.html`. Para estudiar y ejecutar la implementación Python se usa `backend/main.py`; para el servidor Express y el despliegue configurado en Vercel se usan `index.js` y los adaptadores de `api/`.

```mermaid
flowchart LR
    U[Usuario] --> W[public/index.html]
    W -->|Ejecución local Python| P[backend/main.py]
    W -->|Ejecución local Node o Vercel| N[index.js / api]
    P --> D[Diccionarios JSON]
    N --> D
    P -->|JSON: sugerencias o matriz| W
    N -->|JSON: sugerencias o matriz| W
```

### Componentes principales

| Componente | Responsabilidad |
| --- | --- |
| `public/index.html` | Editor, teclado virtual, barra predictiva, criterios de orden, matriz interactiva, verificaciones, benchmark y panel de diccionario. |
| `backend/main.py` | Carga los diccionarios, calcula Levenshtein, procesa las peticiones HTTP locales y sirve los archivos de `public/`. |
| `index.js` | Servidor Express, API para sugerencias y trazabilidad, y entrega de la interfaz desde `public/`. |
| `api/dp.js`, `api/suggest.js`, `api/health.js` | Adaptadores que exponen las rutas de Express como funciones de Vercel. |
| `backend/dict_espanol.json` | Palabras personalizadas con frecuencias iniciales. |
| `backend/palabras_espanol.json` | Vocabulario español ampliado que consulta el servidor. |
| `vercel.json` | Configura las funciones y los archivos JSON que deben incluirse en el despliegue. |

### Flujo de las sugerencias

El servidor normaliza la palabra ingresada y recorre las candidatas del vocabulario. Descarta palabras con una diferencia de longitud superior a tres, salvo que sean prefijos de la búsqueda. Calcula la distancia de Levenshtein y combina ese valor con la frecuencia mediante `score = distancia - 0.3 × log10(frecuencia)`. Finalmente ordena por puntuación y devuelve las primeras candidatas. La interfaz aplica el criterio seleccionado y presenta hasta ocho sugerencias.

### Flujo de la trazabilidad

La ruta `/api/dp` recibe las dos secuencias, calcula la matriz completa y reconstruye el camino óptimo. La respuesta incluye la distancia, la matriz, las coordenadas del camino y las operaciones identificadas. La interfaz usa esos datos para animar el cálculo y explicar cada celda.

### Variantes del algoritmo

- `levenshtein_dp(s1, s2)` en Python construye la matriz completa y también devuelve la ruta y las operaciones para la visualización.
- `levenshtein_distance(s1, s2)` en Python conserva dos filas y devuelve únicamente la distancia; se usa al buscar en el diccionario.
- `levenshteinDP` y `levenshteinDistance` en `index.js` ofrecen las implementaciones equivalentes para Express y Vercel.
- La interfaz también contiene rutinas DP para LCS, Needleman–Wunsch y Smith–Waterman, además del panel de comparación de eficiencia.

## Requisitos

- **Python:** Python 3. El servidor de `backend/main.py` usa módulos de la biblioteca estándar; no requiere instalar paquetes Python adicionales.
- **Node.js:** Node.js y npm para ejecutar el servidor Express y el despliegue configurado para Vercel.

## Ejecución local

### Versión Python

Desde la carpeta raíz del repositorio:

```bash
python3 backend/main.py
```

Abre [http://localhost:8000](http://localhost:8000). Para esta demostración, el servidor Python atiende la interfaz y las rutas locales `/api/dp`, `/api/suggest` y `/api/health`.

### Versión Node.js

Desde la carpeta raíz del repositorio:

```bash
npm install
npm start
```

Abre [http://localhost:3000](http://localhost:3000). Esta es la entrada Express configurada para Vercel. El proyecto incluye implementaciones equivalentes de Levenshtein en Python y JavaScript; en la presentación académica se puede explicar la función Python de `backend/main.py` y luego mostrar la interfaz web.

## Rutas locales de Python

| Método y ruta | Función |
| --- | --- |
| `GET /api/health` | Informa si el servidor está activo y el tamaño del vocabulario cargado. |
| `POST /api/dp` | Recibe `s1` y `s2`; devuelve distancia, matriz, camino y operaciones. |
| `POST /api/suggest` | Recibe `query` y, opcionalmente, `top_k`; devuelve las sugerencias ordenadas. |

Las respuestas se serializan como JSON. La ruta `/api/dp` devuelve `distance`, `matrix`, `path` y `operations`. La ruta `/api/suggest` devuelve la consulta normalizada y una lista con palabra, distancia, frecuencia y puntuación.

Ejemplo de solicitud para calcular una matriz:

```bash
curl -X POST http://localhost:8000/api/dp \
  -H 'Content-Type: application/json' \
  -d '{"s1":"algortmo","s2":"algoritmo"}'
```

## Diccionario y atribución

El vocabulario ampliado proviene del proyecto [`words/an-array-of-spanish-words`](https://github.com/words/an-array-of-spanish-words) y se incluye en `backend/palabras_espanol.json`. Las palabras personalizadas y sus frecuencias están en `backend/dict_espanol.json`. Consulta [`backend/LICENSE-diccionario.txt`](backend/LICENSE-diccionario.txt) para la licencia y atribución del diccionario.

## Despliegue

La configuración de Vercel está en `vercel.json`. Las funciones de `api/` dirigen las solicitudes a las rutas correspondientes del servidor Express definido en `index.js`; los archivos de `public/` constituyen la interfaz. La versión Python documentada arriba funciona como ejecución local alternativa para estudiar el algoritmo.

El comando de despliegue depende de que el proyecto esté vinculado a la cuenta y al proyecto de Vercel correspondientes. La configuración del repositorio prepara el enrutamiento y el empaquetado; el servidor Python local no es la función que ejecuta Vercel.

## Referencias del proyecto

- [Repositorio del proyecto](https://github.com/Goonzzas/LOGICA-3)
- [`backend/main.py`: implementación Python](backend/main.py)
- [`public/index.html`: interfaz y material de verificación](public/index.html)
- [Repositorio del diccionario español](https://github.com/words/an-array-of-spanish-words)

