"""
Retos de la ruta Estadistica con Python: 8 del curso 1, estadistica descriptiva
(tarea E1), 8 del curso 2, probabilidad (tarea E2), 10 del curso 3, inferencia
(tarea E3), y 6 del curso 4, bayesiana (tarea E4).

Como los curados, se completan pasando sus tests ocultos en el editor, y la
`reference_solution` no sale nunca por la API.
"""

# flake8: noqa: E501 -- contenido curado: enunciados largos en español.

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.logica_retos import sincronizar_retos

ESTADISTICA_SOURCE = "pycode-estadistica-descriptiva"
PROBABILIDAD_SOURCE = "pycode-probabilidad"
INFERENCIA_SOURCE = "pycode-inferencia"
BAYESIANA_SOURCE = "pycode-bayesiana"

# Cada entrada lleva los campos de `coding_challenges` menos `source`.
ESTADISTICA_RETOS: list[dict] = [
    {
        "slug": "pycode-estadistica-descriptiva-frecuencias-acumuladas",
        "title": "Tabla de frecuencias acumuladas a mano",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "easy",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "Escribe `tabla_frecuencias(datos)` que reciba una lista de valores (números o\n"
            "textos que se puedan ordenar) y devuelva una lista de tuplas\n"
            "`(valor, n_i, f_i, N_i, F_i)`, una por cada valor distinto, en orden creciente:\n"
            "\n"
            "- `n_i`: frecuencia absoluta (cuántas veces aparece el valor), un `int`.\n"
            "- `f_i = n_i / n`: frecuencia relativa, un `float`.\n"
            "- `N_i`: frecuencia absoluta acumulada, la suma de `n_j` para los valores\n"
            "  menores o iguales, un `int`.\n"
            "- `F_i = N_i / n`: frecuencia relativa acumulada, un `float`.\n"
            "\n"
            "Hazlo sin pandas ni `collections.Counter`: cuenta con un diccionario. Si la lista\n"
            "está vacía, lanza `ValueError`.\n"
            "\n"
            "Ejemplo: `tabla_frecuencias([2, 1, 2, 3])` →\n"
            "`[(1, 1, 0.25, 1, 0.25), (2, 2, 0.5, 3, 0.75), (3, 1, 0.25, 4, 1.0)]`\n"
        ),
        "starter_code": (
            "def tabla_frecuencias(datos):\n"
            "    # TODO: cuenta cada valor con un diccionario, ordena los valores\n"
            "    # y acumula las frecuencias\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def tabla_frecuencias(datos):\n"
            "    datos = list(datos)\n"
            "    n = len(datos)\n"
            "    if n == 0:\n"
            '        raise ValueError("la lista no puede estar vacía")\n'
            "    conteo = {}\n"
            "    for x in datos:\n"
            "        conteo[x] = conteo.get(x, 0) + 1\n"
            "    tabla = []\n"
            "    acumulado = 0\n"
            "    for valor in sorted(conteo):\n"
            "        ni = conteo[valor]\n"
            "        acumulado += ni\n"
            "        tabla.append((valor, ni, ni / n, acumulado, acumulado / n))\n"
            "    return tabla\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "t = tabla_frecuencias([2, 1, 2, 3])\n"
                    "assert t == [(1, 1, 0.25, 1, 0.25), (2, 2, 0.5, 3, 0.75), (3, 1, 0.25, 4, 1.0)], t\n"
                ),
            },
            {
                "name": "la última frecuencia acumulada es n y la relativa es 1",
                "code": (
                    "import math\n"
                    "datos = [5, 3, 5, 5, 8, 3, 1, 8, 8, 8, 2]\n"
                    "t = tabla_frecuencias(datos)\n"
                    "assert [fila[0] for fila in t] == [1, 2, 3, 5, 8], 'los valores van en orden creciente y sin repetir'\n"
                    "assert t[-1][3] == len(datos)\n"
                    "assert math.isclose(t[-1][4], 1.0)\n"
                    "assert sum(fila[1] for fila in t) == len(datos)\n"
                    "assert math.isclose(sum(fila[2] for fila in t), 1.0)\n"
                ),
            },
            {
                "name": "las acumuladas no decrecen y F_i = N_i / n",
                "code": (
                    "import math\n"
                    "datos = ['B', 'A', 'C', 'A', 'B', 'B']\n"
                    "t = tabla_frecuencias(datos)\n"
                    "assert [fila[0] for fila in t] == ['A', 'B', 'C']\n"
                    "assert [fila[1] for fila in t] == [2, 3, 1]\n"
                    "assert [fila[3] for fila in t] == [2, 5, 6]\n"
                    "for v, ni, fi, Ni, Fi in t:\n"
                    "    assert math.isclose(Fi, Ni / 6) and math.isclose(fi, ni / 6)\n"
                ),
            },
            {
                "name": "una lista vacía lanza ValueError",
                "code": (
                    "try:\n"
                    "    tabla_frecuencias([])\n"
                    "except ValueError:\n"
                    "    pass\n"
                    "else:\n"
                    "    raise AssertionError('con una lista vacía no hay frecuencias relativas: debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-cuantil-lineal",
        "title": "Cuantil con interpolación lineal sin NumPy",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "medium",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "Escribe `cuantil(x, p)` que calcule el cuantil de orden `p` (con `0 <= p <= 1`)\n"
            "de una lista de números `x` sin usar NumPy, con el método de interpolación\n"
            "lineal (el tipo 7 de Hyndman y Fan, que es el que usa `np.quantile` por\n"
            "defecto):\n"
            "\n"
            "1. Ordena los datos: `x_(1) <= x_(2) <= ... <= x_(n)`.\n"
            "2. Calcula `h = (n − 1)·p` y `k = ⌊h⌋` (posiciones contadas desde 0).\n"
            "3. Si `k + 1 < n`, el cuantil es `x_ord[k] + (h − k)·(x_ord[k+1] − x_ord[k])`;\n"
            "   si no, es `x_ord[n − 1]`.\n"
            "\n"
            "Lanza `ValueError` si la lista está vacía o si `p` está fuera de `[0, 1]`.\n"
            "Devuelve un `float`.\n"
            "\n"
            "Ejemplo: `cuantil([1, 2, 3, 4], 0.25)` → `1.75`, porque `h = 0.75`, `k = 0`\n"
            "y `1 + 0.75·(2 − 1) = 1.75`.\n"
        ),
        "starter_code": (
            "def cuantil(x, p):\n"
            "    # TODO: ordena, calcula h = (n - 1) * p e interpola entre las dos\n"
            "    # posiciones vecinas\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import math\n"
            "\n"
            "def cuantil(x, p):\n"
            "    datos = sorted(x)\n"
            "    n = len(datos)\n"
            "    if n == 0:\n"
            '        raise ValueError("la lista no puede estar vacía")\n'
            "    if not 0 <= p <= 1:\n"
            '        raise ValueError("p debe estar en [0, 1]")\n'
            "    h = (n - 1) * p\n"
            "    k = math.floor(h)\n"
            "    if k + 1 < n:\n"
            "        return float(datos[k] + (h - k) * (datos[k + 1] - datos[k]))\n"
            "    return float(datos[n - 1])\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo y los extremos",
                "code": (
                    "import math\n"
                    "assert math.isclose(cuantil([1, 2, 3, 4], 0.25), 1.75)\n"
                    "assert cuantil([4, 1, 3, 2], 0) == 1.0, 'p = 0 da el mínimo'\n"
                    "assert cuantil([4, 1, 3, 2], 1) == 4.0, 'p = 1 da el máximo'\n"
                    "assert cuantil([7], 0.3) == 7.0, 'con un solo dato, todos los cuantiles son ese dato'\n"
                ),
            },
            {
                "name": "coincide con np.quantile en datos desordenados",
                "code": (
                    "import math\n"
                    "import numpy as np\n"
                    "x = [12, 3, 7, 7, 20, 1, 15, 9, 4, 11, 6]\n"
                    "for p in [0.1, 0.25, 0.5, 0.6, 0.75, 0.9, 0.99]:\n"
                    "    esperado = float(np.quantile(x, p))\n"
                    "    obtenido = cuantil(x, p)\n"
                    "    assert math.isclose(obtenido, esperado, rel_tol=1e-12), (p, obtenido, esperado)\n"
                ),
            },
            {
                "name": "no modifica la lista original",
                "code": (
                    "x = [3, 1, 2]\n"
                    "assert cuantil(x, 0.5) == 2.0\n"
                    "assert x == [3, 1, 2], 'usa sorted(x), no x.sort(): la lista del usuario no debe cambiar'\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    "for args in [([], 0.5), ([1, 2], -0.1), ([1, 2], 1.5)]:\n"
                    "    try:\n"
                    "        cuantil(*args)\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError(f'cuantil{args} debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-varianza-welford",
        "title": "Varianza en una sola pasada (algoritmo de Welford)",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "hard",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "La fórmula abreviada `s² = (Σx² − n·x̄²)/(n − 1)` pierde casi todas las cifras\n"
            "cuando los datos son grandes y parecidos entre sí (cancelación catastrófica).\n"
            "El algoritmo de Welford (1962) calcula la media y la varianza recorriendo los\n"
            "datos **una sola vez** y sin ese problema. Para cada dato nuevo `x`:\n"
            "\n"
            "```\n"
            "n     = n + 1\n"
            "delta = x − media\n"
            "media = media + delta / n\n"
            "M2    = M2 + delta·(x − media)      # aquí media ya es la nueva\n"
            "```\n"
            "\n"
            "Al final, `M2` es la suma de cuadrados de las desviaciones a la media, y la\n"
            "varianza es `M2 / (n − ddof)`.\n"
            "\n"
            "Escribe `varianza_welford(datos, ddof=1)` que reciba cualquier iterable\n"
            "(también un generador, que solo se puede recorrer una vez) y devuelva la\n"
            "tupla `(media, varianza)` como `float`. Lanza `ValueError` si `n − ddof <= 0`.\n"
            "No conviertas los datos en lista: el reto es una sola pasada.\n"
        ),
        "starter_code": (
            "def varianza_welford(datos, ddof=1):\n"
            "    n = 0\n"
            "    media = 0.0\n"
            "    M2 = 0.0\n"
            "    # TODO: recorre los datos una sola vez y actualiza n, media y M2\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def varianza_welford(datos, ddof=1):\n"
            "    n = 0\n"
            "    media = 0.0\n"
            "    M2 = 0.0\n"
            "    for x in datos:\n"
            "        n += 1\n"
            "        delta = x - media\n"
            "        media += delta / n\n"
            "        M2 += delta * (x - media)\n"
            "    if n - ddof <= 0:\n"
            '        raise ValueError("se necesitan más datos que ddof")\n'
            "    return float(media), float(M2 / (n - ddof))\n"
        ),
        "hidden_tests": [
            {
                "name": "media y varianza de un caso pequeño",
                "code": (
                    "import math\n"
                    "m, v = varianza_welford([2, 4, 4, 4, 5, 5, 7, 9])\n"
                    "assert math.isclose(m, 5.0)\n"
                    "assert math.isclose(v, 32 / 7), v\n"
                    "m, v = varianza_welford([2, 4, 4, 4, 5, 5, 7, 9], ddof=0)\n"
                    "assert math.isclose(v, 4.0), 'con ddof = 0 se divide entre n'\n"
                ),
            },
            {
                "name": "funciona con un generador (una sola pasada)",
                "code": (
                    "import math\n"
                    "gen = (x for x in [1.0, 2.0, 3.0, 4.0])\n"
                    "m, v = varianza_welford(gen)\n"
                    "assert math.isclose(m, 2.5) and math.isclose(v, 5 / 3), (m, v)\n"
                ),
            },
            {
                "name": "no sufre cancelación catastrófica",
                "code": (
                    "import math\n"
                    "datos = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]\n"
                    "m, v = varianza_welford(iter(datos))\n"
                    "assert math.isclose(v, 30.0, rel_tol=1e-9), f'la varianza exacta es 30 y obtuviste {v}'\n"
                    "assert math.isclose(m, 1e9 + 10, rel_tol=1e-15)\n"
                ),
            },
            {
                "name": "coincide con statistics.variance",
                "code": (
                    "import math, random, statistics\n"
                    "random.seed(7)\n"
                    "x = [random.gauss(50, 12) for _ in range(500)]\n"
                    "m, v = varianza_welford(iter(x))\n"
                    "assert math.isclose(v, statistics.variance(x), rel_tol=1e-10)\n"
                    "assert math.isclose(m, statistics.fmean(x), rel_tol=1e-12)\n"
                ),
            },
            {
                "name": "valida n − ddof",
                "code": (
                    "try:\n"
                    "    varianza_welford([3.0])\n"
                    "except ValueError:\n"
                    "    pass\n"
                    "else:\n"
                    "    raise AssertionError('con un solo dato y ddof = 1 no hay varianza muestral: debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-gini",
        "title": "Coeficiente de Gini desde cero",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "medium",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "El coeficiente de Gini de `n` valores no negativos `x_1, ..., x_n` con media\n"
            "`x̄ > 0` es\n"
            "\n"
            "```\n"
            "G = ( Σ_i Σ_j |x_i − x_j| ) / (2·n²·x̄)\n"
            "```\n"
            "\n"
            "Vale 0 cuando todos los valores son iguales y su máximo, con `n` valores, es\n"
            "`1 − 1/n` (un solo valor positivo y el resto ceros).\n"
            "\n"
            "Escribe `gini(x)` sin NumPy. Para que sea eficiente, ordena los datos y usa la\n"
            "fórmula equivalente\n"
            "\n"
            "```\n"
            "G = ( 2·Σ_{i=1..n} i·x_(i) ) / (n·Σ x_i)  −  (n + 1)/n\n"
            "```\n"
            "\n"
            "donde `x_(1) <= ... <= x_(n)` son los datos ordenados e `i` empieza en 1.\n"
            "Lanza `ValueError` si la lista está vacía, si hay valores negativos o si la\n"
            "suma es 0. Devuelve un `float`.\n"
        ),
        "starter_code": (
            "def gini(x):\n"
            "    # TODO: valida, ordena y aplica la fórmula con los datos ordenados\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def gini(x):\n"
            "    datos = sorted(x)\n"
            "    n = len(datos)\n"
            "    if n == 0:\n"
            '        raise ValueError("la lista no puede estar vacía")\n'
            "    if datos[0] < 0:\n"
            '        raise ValueError("el coeficiente de Gini se define para valores no negativos")\n'
            "    total = sum(datos)\n"
            "    if total == 0:\n"
            '        raise ValueError("la suma de los valores debe ser positiva")\n'
            "    ponderada = sum(i * v for i, v in enumerate(datos, start=1))\n"
            "    return float(2 * ponderada / (n * total) - (n + 1) / n)\n"
        ),
        "hidden_tests": [
            {
                "name": "valores iguales dan 0 y el máximo es 1 − 1/n",
                "code": (
                    "import math\n"
                    "assert math.isclose(gini([5, 5, 5, 5]), 0.0, abs_tol=1e-12)\n"
                    "assert math.isclose(gini([0, 0, 0, 10]), 0.75), 'con n = 4 el máximo es 1 − 1/4'\n"
                ),
            },
            {
                "name": "coincide con la fórmula de la doble suma",
                "code": (
                    "import math, random\n"
                    "random.seed(3)\n"
                    "x = [random.expovariate(1 / 30) for _ in range(60)]\n"
                    "n = len(x)\n"
                    "media = sum(x) / n\n"
                    "doble = sum(abs(a - b) for a in x for b in x) / (2 * n * n * media)\n"
                    "assert math.isclose(gini(x), doble, rel_tol=1e-10), (gini(x), doble)\n"
                ),
            },
            {
                "name": "no depende de la escala ni del orden",
                "code": (
                    "import math\n"
                    "x = [3, 1, 4, 1, 5, 9, 2, 6]\n"
                    "g = gini(x)\n"
                    "assert math.isclose(gini([1000 * v for v in x]), g), 'multiplicar por una constante no cambia G'\n"
                    "assert math.isclose(gini(list(reversed(x))), g)\n"
                ),
            },
            {
                "name": "valida los datos",
                "code": (
                    "for x in [[], [1, -2, 3], [0, 0, 0]]:\n"
                    "    try:\n"
                    "        gini(x)\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError(f'gini({x}) debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-atipicos-iqr",
        "title": "Atípicos con la regla de Tukey (IQR)",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "easy",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "La regla de Tukey marca como atípico todo dato que cae fuera de las vallas\n"
            "\n"
            "```\n"
            "[Q1 − k·IQR,  Q3 + k·IQR],   IQR = Q3 − Q1\n"
            "```\n"
            "\n"
            "con `k = 1.5` por defecto. Un dato exactamente en la valla no es atípico.\n"
            "\n"
            "Escribe `atipicos_iqr(x, k=1.5)` que calcule `Q1` y `Q3` con\n"
            "`np.quantile(x, 0.25)` y `np.quantile(x, 0.75)` (interpolación lineal) y\n"
            "devuelva un diccionario con las claves:\n"
            "\n"
            '- `"vallas"`: la tupla `(inferior, superior)` como `float`.\n'
            '- `"atipicos"`: la lista de los datos atípicos, en el orden en que aparecen en\n'
            "  `x`, con repeticiones si se repiten.\n"
            "\n"
            "Ejemplo: para `[1, 2, 3, 4, 5, 6, 7, 8, 30]`, `Q1 = 3`, `Q3 = 7`, `IQR = 4`,\n"
            "las vallas son `(-3.0, 13.0)` y el único atípico es `30`.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def atipicos_iqr(x, k=1.5):\n"
            "    # TODO: calcula Q1, Q3, IQR, las vallas y filtra los datos que caen fuera\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def atipicos_iqr(x, k=1.5):\n"
            "    q1 = float(np.quantile(x, 0.25))\n"
            "    q3 = float(np.quantile(x, 0.75))\n"
            "    iqr = q3 - q1\n"
            "    inferior = q1 - k * iqr\n"
            "    superior = q3 + k * iqr\n"
            '    return {"vallas": (inferior, superior),\n'
            '            "atipicos": [v for v in x if v < inferior or v > superior]}\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "r = atipicos_iqr([1, 2, 3, 4, 5, 6, 7, 8, 30])\n"
                    "assert r['vallas'] == (-3.0, 13.0), r['vallas']\n"
                    "assert r['atipicos'] == [30]\n"
                ),
            },
            {
                "name": "detecta atípicos por los dos lados y conserva el orden",
                "code": (
                    "x = [-40, 10, 11, 12, 13, 14, 15, 16, 90, 90]\n"
                    "r = atipicos_iqr(x)\n"
                    "assert r['atipicos'] == [-40, 90, 90], r\n"
                ),
            },
            {
                "name": "un dato en la valla no es atípico",
                "code": (
                    "# Q1 = 3, Q3 = 7, la valla superior es 13\n"
                    "r = atipicos_iqr([1, 2, 3, 4, 5, 6, 7, 8, 13])\n"
                    "assert r['vallas'][1] == 13.0\n"
                    "assert r['atipicos'] == [], 'la desigualdad es estricta: 13 está en la valla'\n"
                ),
            },
            {
                "name": "k controla qué tan lejos están las vallas",
                "code": (
                    "x = [1, 2, 3, 4, 5, 6, 7, 8, 30]\n"
                    "assert atipicos_iqr(x, k=3)['vallas'] == (-9.0, 19.0)\n"
                    "assert atipicos_iqr(x, k=6)['atipicos'] == [], 'con k = 6 la valla superior es 31'\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-v-cramer",
        "title": "V de Cramér desde una tabla de contingencia",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "medium",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "Para una tabla de contingencia con `r` filas, `c` columnas y total `n`, la\n"
            "frecuencia esperada de la celda `(i, j)` bajo independencia es\n"
            "`E_ij = (total de la fila i)·(total de la columna j)/n`, y\n"
            "\n"
            "```\n"
            "χ² = Σ_ij (O_ij − E_ij)² / E_ij,      V = √( χ² / (n·(min(r, c) − 1)) )\n"
            "```\n"
            "\n"
            "Escribe `v_cramer(tabla)` que reciba la tabla como lista de listas de\n"
            "frecuencias y devuelva la tupla `(chi2, V)` como `float`, **sin scipy** (sin\n"
            "`chi2_contingency`, que además aplica por defecto la corrección de Yates en\n"
            "tablas 2×2, que aquí no se usa).\n"
            "\n"
            "Lanza `ValueError` si la tabla tiene menos de 2 filas o menos de 2 columnas,\n"
            "o si alguna fila o columna suma 0.\n"
        ),
        "starter_code": (
            "def v_cramer(tabla):\n"
            "    # TODO: totales por fila y por columna, frecuencias esperadas, chi2 y V\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import math\n"
            "\n"
            "def v_cramer(tabla):\n"
            "    r = len(tabla)\n"
            "    c = len(tabla[0]) if r else 0\n"
            "    if r < 2 or c < 2:\n"
            '        raise ValueError("la tabla debe tener al menos 2 filas y 2 columnas")\n'
            "    filas = [sum(f) for f in tabla]\n"
            "    columnas = [sum(tabla[i][j] for i in range(r)) for j in range(c)]\n"
            "    if min(filas) == 0 or min(columnas) == 0:\n"
            '        raise ValueError("ninguna fila ni columna puede sumar 0")\n'
            "    n = sum(filas)\n"
            "    chi2 = 0.0\n"
            "    for i in range(r):\n"
            "        for j in range(c):\n"
            "            esperado = filas[i] * columnas[j] / n\n"
            "            chi2 += (tabla[i][j] - esperado) ** 2 / esperado\n"
            "    return float(chi2), float(math.sqrt(chi2 / (n * (min(r, c) - 1))))\n"
        ),
        "hidden_tests": [
            {
                "name": "tabla 2x2 sin corrección de Yates",
                "code": (
                    "import math\n"
                    "from scipy import stats\n"
                    "t = [[30, 10], [10, 30]]\n"
                    "chi2, v = v_cramer(t)\n"
                    "assert math.isclose(chi2, 20.0), chi2\n"
                    "assert math.isclose(v, 0.5), v\n"
                    "assert math.isclose(chi2, stats.chi2_contingency(t, correction=False)[0])\n"
                ),
            },
            {
                "name": "coincide con scipy en una tabla 3x4",
                "code": (
                    "import math\n"
                    "import numpy as np\n"
                    "from scipy import stats\n"
                    "t = [[12, 5, 8, 20], [7, 14, 9, 3], [10, 10, 2, 15]]\n"
                    "chi2, v = v_cramer(t)\n"
                    "assert math.isclose(chi2, stats.chi2_contingency(t, correction=False)[0], rel_tol=1e-12)\n"
                    "assert math.isclose(v, stats.contingency.association(np.array(t), method='cramer'), rel_tol=1e-12)\n"
                ),
            },
            {
                "name": "independencia exacta da V = 0 y asociación perfecta da V = 1",
                "code": (
                    "import math\n"
                    "assert math.isclose(v_cramer([[10, 20], [30, 60]])[1], 0.0, abs_tol=1e-12)\n"
                    "assert math.isclose(v_cramer([[25, 0, 0], [0, 25, 0], [0, 0, 25]])[1], 1.0)\n"
                ),
            },
            {
                "name": "valida la tabla",
                "code": (
                    "for t in [[[1, 2, 3]], [[1], [2]], [[0, 0], [3, 4]], [[0, 5], [0, 4]]]:\n"
                    "    try:\n"
                    "        v_cramer(t)\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError(f'v_cramer({t}) debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-ecdf",
        "title": "Función de distribución empírica desde cero",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "medium",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "La función de distribución empírica de `x_1, ..., x_n` es\n"
            "\n"
            "```\n"
            "F_n(t) = #{ i : x_i <= t } / n\n"
            "```\n"
            "\n"
            "Es una función escalonada, continua por la derecha, que salta `n_i/n` en cada\n"
            "valor observado (más si el valor se repite).\n"
            "\n"
            "Escribe `ecdf(x)` que devuelva **una función** `F` tal que `F(t)` dé `F_n(t)`\n"
            "como `float` para cualquier número `t`. Ordena los datos una sola vez, dentro\n"
            "de `ecdf`, y dentro de `F` usa `bisect.bisect_right` para contar cuántos datos\n"
            "son menores o iguales a `t`. Lanza `ValueError` si la lista está vacía.\n"
            "\n"
            "Ejemplo: con `F = ecdf([3, 1, 2, 2])`, `F(0) = 0.0`, `F(1) = 0.25`,\n"
            "`F(2) = 0.75`, `F(2.5) = 0.75` y `F(3) = 1.0`.\n"
        ),
        "starter_code": (
            "import bisect\n"
            "\n"
            "def ecdf(x):\n"
            "    # TODO: ordena los datos y devuelve una función F(t)\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import bisect\n"
            "\n"
            "def ecdf(x):\n"
            "    datos = sorted(x)\n"
            "    n = len(datos)\n"
            "    if n == 0:\n"
            '        raise ValueError("la lista no puede estar vacía")\n'
            "\n"
            "    def F(t):\n"
            "        return bisect.bisect_right(datos, t) / n\n"
            "\n"
            "    return F\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "F = ecdf([3, 1, 2, 2])\n"
                    "assert [F(t) for t in [0, 1, 2, 2.5, 3, 100]] == [0.0, 0.25, 0.75, 0.75, 1.0, 1.0]\n"
                ),
            },
            {
                "name": "es continua por la derecha en los datos",
                "code": (
                    "F = ecdf([10, 20, 30, 40])\n"
                    "assert F(20) == 0.5, 'en t = 20 ya cuenta el dato 20'\n"
                    "assert F(19.999999) == 0.25, 'justo antes de 20 todavía no'\n"
                ),
            },
            {
                "name": "coincide con scipy.stats.ecdf",
                "code": (
                    "import math, random\n"
                    "from scipy import stats\n"
                    "random.seed(11)\n"
                    "x = [round(random.gauss(0, 1), 1) for _ in range(80)]\n"
                    "F = ecdf(x)\n"
                    "G = stats.ecdf(x).cdf\n"
                    "for t in [-3, -1.2, -0.5, 0, 0.3, 0.7, 1.5, 3]:\n"
                    "    assert math.isclose(F(t), float(G.evaluate(t))), t\n"
                ),
            },
            {
                "name": "no depende de que la lista original cambie después",
                "code": (
                    "x = [5, 1, 3]\n"
                    "F = ecdf(x)\n"
                    "x.append(0)\n"
                    "assert F(0) == 0.0, 'ecdf debe guardar una copia ordenada de los datos'\n"
                ),
            },
            {
                "name": "una lista vacía lanza ValueError",
                "code": (
                    "try:\n"
                    "    ecdf([])\n"
                    "except ValueError:\n"
                    "    pass\n"
                    "else:\n"
                    "    raise AssertionError('debe lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-estadistica-descriptiva-media-recortada",
        "title": "Media recortada sin scipy",
        "source_path": "estadistica/curso1_descriptiva/retos_curso1.py",
        "difficulty": "easy",
        "topic": "estadistica-descriptiva",
        "prompt": (
            "La media recortada al `α` (con `0 <= α < 0.5`) quita los `k = ⌊α·n⌋` datos más\n"
            "pequeños y los `k` más grandes y promedia los `n − 2k` restantes. Es la\n"
            "definición de `scipy.stats.trim_mean`.\n"
            "\n"
            "Escribe `media_recortada(x, alfa)` sin scipy ni NumPy. Devuelve un `float`.\n"
            "Lanza `ValueError` si la lista está vacía o si `alfa` no está en `[0, 0.5)`.\n"
            "\n"
            "Ejemplo: para `[1, 2, 3, 4, 100]` y `alfa = 0.2`, `k = ⌊0.2·5⌋ = 1`; se quitan\n"
            "el 1 y el 100 y la media de `[2, 3, 4]` es `3.0`.\n"
        ),
        "starter_code": (
            "def media_recortada(x, alfa):\n"
            "    # TODO: ordena, calcula k = floor(alfa * n), recorta y promedia\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import math\n"
            "\n"
            "def media_recortada(x, alfa):\n"
            "    datos = sorted(x)\n"
            "    n = len(datos)\n"
            "    if n == 0:\n"
            '        raise ValueError("la lista no puede estar vacía")\n'
            "    if not 0 <= alfa < 0.5:\n"
            '        raise ValueError("alfa debe estar en [0, 0.5)")\n'
            "    k = math.floor(alfa * n)\n"
            "    centro = datos[k:n - k]\n"
            "    return float(sum(centro) / len(centro))\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "assert media_recortada([1, 2, 3, 4, 100], 0.2) == 3.0\n"
                    "assert media_recortada([1, 2, 3, 4, 100], 0) == 22.0, 'con alfa = 0 es la media'\n"
                ),
            },
            {
                "name": "k usa la parte entera, no el redondeo",
                "code": (
                    "import math\n"
                    "# n = 10, alfa = 0.15: k = floor(1.5) = 1, no 2\n"
                    "x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 1000]\n"
                    "assert math.isclose(media_recortada(x, 0.15), 5.5)\n"
                ),
            },
            {
                "name": "coincide con scipy.stats.trim_mean",
                "code": (
                    "import math, random\n"
                    "from scipy import stats\n"
                    "random.seed(5)\n"
                    "x = [random.expovariate(1 / 8) for _ in range(37)]\n"
                    "for a in [0.0, 0.05, 0.1, 0.25, 0.49]:\n"
                    "    assert math.isclose(media_recortada(x, a), float(stats.trim_mean(x, a)), rel_tol=1e-12), a\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    "for args in [([], 0.1), ([1, 2, 3], 0.5), ([1, 2, 3], -0.1)]:\n"
                    "    try:\n"
                    "        media_recortada(*args)\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError(f'media_recortada{args} debe lanzar ValueError')\n"
                ),
            },
        ],
    },
]

PROBABILIDAD_RETOS: list[dict] = [
    {
        "slug": "pycode-probabilidad-cumpleanos",
        "title": "El problema del cumpleaños, exacto y simulado",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "medium",
        "topic": "probabilidad",
        "prompt": (
            "En un grupo de n personas, ¿cuál es la probabilidad de que al menos dos cumplan\n"
            "años el mismo día? Supón 365 días equiprobables e independientes entre personas\n"
            "(sin años bisiestos).\n"
            "\n"
            "1. Escribe `prob_cumpleanos(n)` con la fórmula exacta por complemento:\n"
            "   P(todos distintos) = (365/365)·(364/365)·...·((365 − n + 1)/365), así que\n"
            "   P(al menos una coincidencia) = 1 − P(todos distintos). Para n > 365 la\n"
            "   probabilidad es 1; para n ≤ 1, es 0.\n"
            "2. Escribe `simular_cumpleanos(n, R, semilla)` que simule R grupos de n personas\n"
            "   con `np.random.default_rng(semilla).integers(0, 365, size=(R, n))` y devuelva\n"
            "   la tupla `(f, ee)`: la frecuencia de grupos con alguna coincidencia y su\n"
            "   error estándar √(f(1 − f)/R).\n"
            "\n"
            "Con n = 23 la probabilidad ya pasa de 1/2.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def prob_cumpleanos(n):\n"
            "    # TODO: producto de (365 - i)/365 para i = 0, ..., n - 1\n"
            "    pass\n"
            "\n"
            "def simular_cumpleanos(n, R, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    dias = rng.integers(0, 365, size=(R, n))\n"
            "    # TODO: ¿cuántas filas tienen algún día repetido?\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def prob_cumpleanos(n):\n"
            "    if n <= 1:\n"
            "        return 0.0\n"
            "    if n > 365:\n"
            "        return 1.0\n"
            "    distintos = 1.0\n"
            "    for i in range(n):\n"
            "        distintos *= (365 - i) / 365\n"
            "    return 1.0 - distintos\n"
            "\n"
            "def simular_cumpleanos(n, R, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    dias = np.sort(rng.integers(0, 365, size=(R, n)), axis=1)\n"
            "    hay = np.any(dias[:, 1:] == dias[:, :-1], axis=1)\n"
            "    f = hay.mean()\n"
            "    return float(f), float(np.sqrt(f * (1 - f) / R))\n"
        ),
        "hidden_tests": [
            {
                "name": "valores exactos",
                "code": (
                    "import math\n"
                    "assert abs(prob_cumpleanos(23) - 0.5072972343239854) < 1e-12\n"
                    "assert prob_cumpleanos(1) == 0 and prob_cumpleanos(366) == 1\n"
                ),
            },
            {
                "name": "creciente en n",
                "code": (
                    "v = [prob_cumpleanos(n) for n in range(1, 80)]\n"
                    "assert all(a <= b for a, b in zip(v, v[1:]))\n"
                    "assert prob_cumpleanos(22) < 0.5 < prob_cumpleanos(23)\n"
                ),
            },
            {
                "name": "la simulación coincide con la fórmula",
                "code": (
                    "f, ee = simular_cumpleanos(23, 100_000, 7)\n"
                    "assert abs(f - prob_cumpleanos(23)) < 4 * ee\n"
                    "assert abs(ee - (f * (1 - f) / 100_000) ** 0.5) < 1e-12\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-monty-hall",
        "title": "Monty Hall por simulación",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "medium",
        "topic": "probabilidad",
        "prompt": (
            "Hay tres puertas: detrás de una hay un carro y detrás de las otras, cabras. Eliges\n"
            "una puerta. El presentador, que sabe dónde está el carro, abre **siempre** otra\n"
            "puerta que tiene una cabra (si puede elegir entre dos, elige al azar) y te ofrece\n"
            "cambiar a la puerta que queda cerrada.\n"
            "\n"
            "Escribe `simular_monty_hall(R, cambiar, semilla)` que simule R juegos con\n"
            "`np.random.default_rng(semilla)`, eligiendo al azar la puerta del carro y tu\n"
            "primera elección, y devuelva la frecuencia de victorias si `cambiar` es True\n"
            "(siempre cambias) o False (nunca cambias).\n"
            "\n"
            "La teoría dice 2/3 si cambias y 1/3 si no. Tu simulación debe modelar al\n"
            "presentador: no basta con escribir 2/3.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def simular_monty_hall(R, cambiar, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    carro = rng.integers(0, 3, size=R)\n"
            "    eleccion = rng.integers(0, 3, size=R)\n"
            "    # TODO: la puerta que abre el presentador y la que queda para cambiar\n"
            "    return float(np.mean(eleccion == carro))\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def simular_monty_hall(R, cambiar, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    carro = rng.integers(0, 3, size=R)\n"
            "    eleccion = rng.integers(0, 3, size=R)\n"
            "    abre = np.empty(R, dtype=int)\n"
            "    for i in range(R):\n"
            "        opciones = [d for d in range(3) if d != eleccion[i] and d != carro[i]]\n"
            "        abre[i] = opciones[rng.integers(0, len(opciones))]\n"
            "    if cambiar:\n"
            "        final = 3 - eleccion - abre\n"
            "    else:\n"
            "        final = eleccion\n"
            "    return float(np.mean(final == carro))\n"
        ),
        "hidden_tests": [
            {
                "name": "cambiar gana 2/3",
                "code": (
                    "R = 60_000\n"
                    "f = simular_monty_hall(R, True, 1)\n"
                    "assert abs(f - 2/3) < 4 * ((2/9) / R) ** 0.5\n"
                ),
            },
            {
                "name": "no cambiar gana 1/3 y cambiar 2/3",
                "code": (
                    "R = 60_000\n"
                    "f = simular_monty_hall(R, False, 2)\n"
                    "assert abs(f - 1/3) < 4 * ((2/9) / R) ** 0.5\n"
                    "g = simular_monty_hall(R, True, 2)\n"
                    "assert abs(g - 2/3) < 4 * ((2/9) / R) ** 0.5\n"
                ),
            },
            {
                "name": "las dos estrategias suman 1 con la misma semilla",
                "code": (
                    "assert abs(simular_monty_hall(5_000, True, 3) + simular_monty_hall(5_000, False, 3) - 1) < 1e-12\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-prueba-diagnostica",
        "title": "Prueba diagnóstica y tasa base",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "easy",
        "topic": "probabilidad",
        "prompt": (
            "Una prueba tiene sensibilidad P(+ | enfermo) y especificidad P(− | sano), y la\n"
            "enfermedad tiene prevalencia P(enfermo).\n"
            "\n"
            "Escribe `valores_predictivos(prevalencia, sensibilidad, especificidad)` que\n"
            "devuelva la tupla `(vpp, vpn)`:\n"
            "\n"
            "- valor predictivo positivo: P(enfermo | +);\n"
            "- valor predictivo negativo: P(sano | −).\n"
            "\n"
            "Usa el teorema de Bayes. Si algún argumento no está en [0, 1], lanza\n"
            "`ValueError`. La función debe funcionar con `Fraction` para dar resultados\n"
            "exactos.\n"
            "\n"
            "Ejemplo: con prevalencia 0,001, sensibilidad 0,999 y especificidad 0,99, el VPP\n"
            "es exactamente 1/11: de cada 11 positivos, solo 1 está enfermo.\n"
        ),
        "starter_code": (
            "def valores_predictivos(prevalencia, sensibilidad, especificidad):\n"
            "    # TODO: P(+) por probabilidad total y después Bayes\n"
            "    return sensibilidad, especificidad\n"
        ),
        "reference_solution": (
            "def valores_predictivos(prevalencia, sensibilidad, especificidad):\n"
            "    for v in (prevalencia, sensibilidad, especificidad):\n"
            "        if not 0 <= v <= 1:\n"
            "            raise ValueError('los tres valores deben estar en [0, 1]')\n"
            "    p_pos = sensibilidad * prevalencia + (1 - especificidad) * (1 - prevalencia)\n"
            "    p_neg = 1 - p_pos\n"
            "    vpp = sensibilidad * prevalencia / p_pos\n"
            "    vpn = especificidad * (1 - prevalencia) / p_neg\n"
            "    return vpp, vpn\n"
        ),
        "hidden_tests": [
            {
                "name": "ejemplo exacto",
                "code": (
                    "from fractions import Fraction as F\n"
                    "vpp, vpn = valores_predictivos(F(1, 1000), F(999, 1000), F(99, 100))\n"
                    "assert vpp == F(1, 11)\n"
                    "assert vpn == F(99, 100) * F(999, 1000) / (1 - (F(999, 1000) * F(1, 1000) + F(1, 100) * F(999, 1000)))\n"
                ),
            },
            {
                "name": "prevalencia alta",
                "code": (
                    "vpp, vpn = valores_predictivos(0.3, 0.9, 0.8)\n"
                    "assert abs(vpp - 0.27 / (0.27 + 0.14)) < 1e-12\n"
                    "assert abs(vpn - 0.56 / (0.56 + 0.03)) < 1e-12\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    "try:\n"
                    "    valores_predictivos(0.1, 1.2, 0.9)\n"
                    "except ValueError:\n"
                    "    pass\n"
                    "else:\n"
                    "    raise AssertionError('una sensibilidad de 1,2 no es una probabilidad')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-pmf-binomial",
        "title": "Función de masa binomial sin scipy",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "hard",
        "topic": "probabilidad",
        "prompt": (
            "Escribe `pmf_binomial(k, n, p)` que devuelva P(X = k) para X ~ Bin(n, p) sin\n"
            "usar scipy.\n"
            "\n"
            "La fórmula C(n, k) pᵏ (1 − p)ⁿ⁻ᵏ es correcta, pero calculada directamente falla\n"
            "con n grande: C(2000, 1000) tiene más de 600 cifras y no cabe en un número de\n"
            "punto flotante (Python lanza `OverflowError` al convertirlo). Calcula en\n"
            "escala logarítmica con `math.lgamma` (ln Γ(m + 1) = ln m!) y `math.log1p`, y\n"
            "vuelve con `math.exp` al final.\n"
            "\n"
            "Casos borde: si k no es un entero entre 0 y n, la probabilidad es 0. Si p = 0\n"
            "o p = 1, la masa está toda en k = 0 o k = n.\n"
        ),
        "starter_code": (
            "from math import comb\n"
            "\n"
            "def pmf_binomial(k, n, p):\n"
            "    return comb(n, k) * p ** k * (1 - p) ** (n - k)\n"
        ),
        "reference_solution": (
            "import math\n"
            "\n"
            "def pmf_binomial(k, n, p):\n"
            "    if k != int(k) or k < 0 or k > n:\n"
            "        return 0.0\n"
            "    k = int(k)\n"
            "    if p == 0:\n"
            "        return 1.0 if k == 0 else 0.0\n"
            "    if p == 1:\n"
            "        return 1.0 if k == n else 0.0\n"
            "    log_c = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)\n"
            "    return math.exp(log_c + k * math.log(p) + (n - k) * math.log1p(-p))\n"
        ),
        "hidden_tests": [
            {
                "name": "coincide con scipy en casos pequeños",
                "code": (
                    "from scipy import stats\n"
                    "for n, p in [(10, 0.5), (20, 0.3), (7, 0.9)]:\n"
                    "    for k in range(n + 1):\n"
                    "        assert abs(pmf_binomial(k, n, p) - stats.binom.pmf(k, n, p)) < 1e-12\n"
                    "assert pmf_binomial(-1, 10, 0.5) == 0, 'fuera del soporte la probabilidad es 0'\n"
                ),
            },
            {
                "name": "n grande sin desbordarse",
                "code": (
                    "from scipy import stats\n"
                    "v = pmf_binomial(1000, 2000, 0.5)\n"
                    "assert abs(v - stats.binom.pmf(1000, 2000, 0.5)) < 1e-12\n"
                ),
            },
            {
                "name": "casos borde",
                "code": (
                    "assert pmf_binomial(-1, 5, 0.3) == 0 and pmf_binomial(6, 5, 0.3) == 0\n"
                    "assert pmf_binomial(0, 5, 0.0) == 1 and pmf_binomial(5, 5, 1.0) == 1 and pmf_binomial(2, 5, 1.0) == 0\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-exponencial-inversa",
        "title": "Exponencial por transformada inversa",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "medium",
        "topic": "probabilidad",
        "prompt": (
            "**Método de la transformada inversa**: si U ~ Uniforme(0, 1) y F es una FDA\n"
            "continua y estrictamente creciente, X = F⁻¹(U) tiene FDA F, porque\n"
            "P(F⁻¹(U) ≤ x) = P(U ≤ F(x)) = F(x).\n"
            "\n"
            "Para Exp(λ), F(x) = 1 − e^(−λx), así que F⁻¹(u) = −ln(1 − u)/λ.\n"
            "\n"
            "Escribe `exponencial_inversa(tasa, n, semilla)` que genere n uniformes con\n"
            "`np.random.default_rng(semilla).random(n)` y devuelva el array de las n\n"
            "exponenciales obtenidas con F⁻¹. No uses `rng.exponential` ni scipy para\n"
            "generar.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def exponencial_inversa(tasa, n, semilla):\n"
            "    u = np.random.default_rng(semilla).random(n)\n"
            "    return -np.log(1 - u) * tasa\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def exponencial_inversa(tasa, n, semilla):\n"
            "    u = np.random.default_rng(semilla).random(n)\n"
            "    return -np.log1p(-u) / tasa\n"
        ),
        "hidden_tests": [
            {
                "name": "media y desviación 1/λ",
                "code": (
                    "import numpy as np\n"
                    "x = exponencial_inversa(0.16, 200_000, 1)\n"
                    "assert x.shape == (200_000,) and x.min() >= 0\n"
                    "assert abs(x.mean() - 6.25) < 4 * 6.25 / np.sqrt(x.size)\n"
                    "assert abs(x.std() - 6.25) < 0.1\n"
                ),
            },
            {
                "name": "prueba de Kolmogorov-Smirnov",
                "code": (
                    "from scipy import stats\n"
                    "x = exponencial_inversa(2.0, 100_000, 2)\n"
                    "assert stats.kstest(x, stats.expon(scale=0.5).cdf).statistic < 0.01\n"
                ),
            },
            {
                "name": "aplica F⁻¹(u) = −ln(1 − u)/λ a las uniformes de la semilla",
                "code": (
                    "import numpy as np\n"
                    "u = np.random.default_rng(5).random(10)\n"
                    "assert np.allclose(exponencial_inversa(0.5, 10, 5), -np.log(1 - u) / 0.5)\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-box-muller",
        "title": "Normales con Box–Muller",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "medium",
        "topic": "probabilidad",
        "prompt": (
            "**Transformación de Box–Muller**: si U₁ y U₂ son uniformes en (0, 1)\n"
            "independientes,\n"
            "\n"
            "    Z₁ = √(−2 ln U₁)·cos(2πU₂),   Z₂ = √(−2 ln U₁)·sin(2πU₂)\n"
            "\n"
            "son dos normales estándar **independientes**.\n"
            "\n"
            "Escribe `box_muller(n, semilla)` que devuelva un array de n normales estándar\n"
            "generadas así, a partir de uniformes de `np.random.default_rng(semilla).random`.\n"
            "Genera ⌈n/2⌉ pares y devuelve los primeros n valores (así funciona también con n\n"
            "impar). Cuidado: `random()` puede devolver 0 y ln 0 = −∞; usa 1 − U, que está en\n"
            "(0, 1].\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def box_muller(n, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    u1, u2 = rng.random(n), rng.random(n)\n"
            "    return np.sqrt(-2 * np.log(u1)) * np.cos(2 * np.pi * u2) / 2\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def box_muller(n, semilla):\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    m = (n + 1) // 2\n"
            "    u1 = 1 - rng.random(m)\n"
            "    u2 = rng.random(m)\n"
            "    r = np.sqrt(-2 * np.log(u1))\n"
            "    z = np.concatenate([r * np.cos(2 * np.pi * u2), r * np.sin(2 * np.pi * u2)])\n"
            "    return z[:n]\n"
        ),
        "hidden_tests": [
            {
                "name": "largo exacto, también impar, y desviación 1",
                "code": (
                    "assert box_muller(10, 1).shape == (10,) and box_muller(7, 1).shape == (7,)\n"
                    "assert abs(box_muller(200_000, 4).std() - 1) < 0.01\n"
                ),
            },
            {
                "name": "media 0 y varianza 1",
                "code": (
                    "z = box_muller(400_000, 2)\n"
                    "assert abs(z.mean()) < 0.01 and abs(z.var() - 1) < 0.01\n"
                ),
            },
            {
                "name": "prueba de Kolmogorov-Smirnov contra la normal",
                "code": (
                    "from scipy import stats\n"
                    "assert stats.kstest(box_muller(100_000, 3), stats.norm.cdf).statistic < 0.01\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-pi-monte-carlo",
        "title": "π por Monte Carlo, con su error",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "easy",
        "topic": "probabilidad",
        "prompt": (
            "Si (X, Y) es uniforme en el cuadrado [0, 1]², la probabilidad de caer dentro del\n"
            "cuarto de círculo x² + y² ≤ 1 es su área, π/4. Con n puntos, la proporción p̂\n"
            "que cae dentro estima π/4 y 4p̂ estima π, con error estándar 4·√(p̂(1 − p̂)/n).\n"
            "\n"
            "Escribe `estimar_pi(n, semilla)` que genere los puntos con\n"
            "`np.random.default_rng(semilla).random((n, 2))` y devuelva la tupla\n"
            "`(pi_estimado, error_estandar)`.\n"
            "\n"
            "Para ganar una cifra decimal hay que multiplicar n por 100: el error baja como\n"
            "1/√n.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def estimar_pi(n, semilla):\n"
            "    puntos = np.random.default_rng(semilla).random((n, 2))\n"
            "    dentro = np.sum(puntos ** 2, axis=1) <= 1\n"
            "    return float(dentro.mean()), 0.0\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def estimar_pi(n, semilla):\n"
            "    puntos = np.random.default_rng(semilla).random((n, 2))\n"
            "    dentro = np.sum(puntos ** 2, axis=1) <= 1\n"
            "    p = dentro.mean()\n"
            "    return float(4 * p), float(4 * np.sqrt(p * (1 - p) / n))\n"
        ),
        "hidden_tests": [
            {
                "name": "dentro de 4 errores estándar",
                "code": (
                    "import math\n"
                    "pi_e, ee = estimar_pi(1_000_000, 1)\n"
                    "assert abs(pi_e - math.pi) < 4 * ee\n"
                ),
            },
            {
                "name": "fórmula del error",
                "code": (
                    "pi_e, ee = estimar_pi(10_000, 2)\n"
                    "p = pi_e / 4\n"
                    "assert abs(ee - 4 * (p * (1 - p) / 10_000) ** 0.5) < 1e-12\n"
                ),
            },
            {
                "name": "el error baja como 1/√n",
                "code": (
                    "_, e1 = estimar_pi(10_000, 3)\n"
                    "_, e2 = estimar_pi(1_000_000, 3)\n"
                    "assert 8 < e1 / e2 < 12\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-probabilidad-covarianza-cero-dependencia",
        "title": "Covarianza cero sin independencia",
        "source_path": "estadistica/curso2_probabilidad/retos_curso2.py",
        "difficulty": "medium",
        "topic": "probabilidad",
        "prompt": (
            "Sea X ~ N(0, 1) e Y = X² − 1. Entonces E[Y] = 0 y\n"
            "Cov(X, Y) = E[X³] − E[X]·E[X² − 1] = 0, porque los momentos impares de la normal\n"
            "estándar son 0. Pero Y es una función de X: muy dependientes.\n"
            "\n"
            "Escribe `covarianza_y_dependencia(n, semilla)` que simule n valores de X con\n"
            "`np.random.default_rng(semilla).standard_normal(n)`, calcule Y y devuelva un\n"
            "diccionario con:\n"
            "\n"
            '- `"cov"`: la covarianza muestral de X e Y (divisor n − 1);\n'
            '- `"p_y_grande"`: la frecuencia de Y > 3;\n'
            '- `"p_y_grande_dado_x_chico"`: la frecuencia de Y > 3 entre los casos con\n'
            "  |X| < 1.\n"
            "\n"
            "La segunda es positiva (P(Y > 3) = P(|X| > 2) ≈ 0,0455) y la tercera es 0: saber\n"
            "X cambia por completo la distribución de Y, aunque la covarianza sea 0.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def covarianza_y_dependencia(n, semilla):\n"
            "    x = np.random.default_rng(semilla).standard_normal(n)\n"
            "    y = x ** 2 - 1\n"
            '    return {"cov": float(np.mean(x * y)), "p_y_grande": 0.0, "p_y_grande_dado_x_chico": 0.0}\n'
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def covarianza_y_dependencia(n, semilla):\n"
            "    x = np.random.default_rng(semilla).standard_normal(n)\n"
            "    y = x ** 2 - 1\n"
            "    return {\n"
            '        "cov": float(np.cov(x, y, ddof=1)[0, 1]),\n'
            '        "p_y_grande": float(np.mean(y > 3)),\n'
            '        "p_y_grande_dado_x_chico": float(np.mean(y[np.abs(x) < 1] > 3)),\n'
            "    }\n"
        ),
        "hidden_tests": [
            {
                "name": "covarianza cercana a 0 aunque Y > 3 ocurre",
                "code": (
                    "import numpy as np\n"
                    "r = covarianza_y_dependencia(400_000, 1)\n"
                    'assert abs(r["cov"]) < 4 * np.sqrt(10 / 400_000)\n'
                    'assert r["p_y_grande"] > 0.04\n'
                ),
            },
            {
                "name": "covarianza muestral con divisor n − 1",
                "code": (
                    "import numpy as np\n"
                    "r = covarianza_y_dependencia(50, 2)\n"
                    "x = np.random.default_rng(2).standard_normal(50)\n"
                    'assert abs(r["cov"] - np.cov(x, x**2 - 1)[0, 1]) < 1e-12\n'
                ),
            },
            {
                "name": "la dependencia se ve en las condicionales",
                "code": (
                    "from scipy import stats\n"
                    "r = covarianza_y_dependencia(400_000, 3)\n"
                    "p = 2 * stats.norm.sf(2)\n"
                    'assert abs(r["p_y_grande"] - p) < 4 * (p * (1 - p) / 400_000) ** 0.5\n'
                    'assert r["p_y_grande_dado_x_chico"] == 0.0\n'
                ),
            },
        ],
    },
]

INFERENCIA_RETOS: list[dict] = [
    {
        "slug": "pycode-inferencia-sesgo-de-s",
        "title": "El sesgo de la desviación estándar muestral",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "S² es insesgado para σ² con datos independientes, pero S = √S² no lo es: con\n"
            "datos normales, E[S] = c₄(n)·σ con\n"
            "\n"
            "    c₄(n) = √(2/(n − 1))·Γ(n/2)/Γ((n − 1)/2).\n"
            "\n"
            "Escribe `sesgo_de_s(n, sigma, R, semilla)` que simule R muestras normales de\n"
            "tamaño n con `np.random.default_rng(semilla).normal(0, sigma, size=(R, n))` y\n"
            "devuelva el diccionario\n"
            "\n"
            '    {"media_s": ..., "ee": ..., "teorica": ..., "sesgo_relativo": ...}\n'
            "\n"
            "con la media de las R desviaciones S (divisor n − 1), su error estándar de Monte\n"
            "Carlo (desviación de las S entre √R), el valor teórico c₄(n)·σ y el sesgo\n"
            "relativo (media_s − σ)/σ. Usa `math.lgamma` para c₄.\n"
        ),
        "starter_code": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def sesgo_de_s(n, sigma, R, semilla):\n"
            "    x = np.random.default_rng(semilla).normal(0, sigma, size=(R, n))\n"
            "    s = x.std(axis=1)        # TODO: ¿qué divisor usa S?\n"
            "    # TODO: media, error de Monte Carlo, valor teórico y sesgo relativo\n"
            '    return {"media_s": float(s.mean())}\n'
        ),
        "reference_solution": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def sesgo_de_s(n, sigma, R, semilla):\n"
            "    x = np.random.default_rng(semilla).normal(0, sigma, size=(R, n))\n"
            "    s = x.std(axis=1, ddof=1)\n"
            "    c4 = math.sqrt(2 / (n - 1)) * math.exp(math.lgamma(n / 2) - math.lgamma((n - 1) / 2))\n"
            "    media = float(s.mean())\n"
            '    return {"media_s": media, "ee": float(s.std(ddof=1) / math.sqrt(R)),\n'
            '            "teorica": c4 * sigma, "sesgo_relativo": (media - sigma) / sigma}\n'
        ),
        "hidden_tests": [
            {
                "name": "la simulación coincide con c4(n)·σ",
                "code": (
                    "r = sesgo_de_s(5, 2.0, 200_000, 1)\n"
                    'assert abs(r["media_s"] - r["teorica"]) < 4 * r["ee"]\n'
                    'assert abs(r["teorica"] - 2.0 * 0.939985603) < 1e-6\n'
                ),
            },
            {
                "name": "sesgo relativo negativo y pequeño con n grande",
                "code": (
                    "r = sesgo_de_s(100, 1.0, 20_000, 2)\n"
                    'assert -0.01 < r["sesgo_relativo"] < 0\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-emv-exponencial",
        "title": "Máxima verosimilitud de una exponencial",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Para datos X₁, ..., Xₙ ~ Exp(tasa λ), la log-verosimilitud es\n"
            "ℓ(λ) = n·log λ − λ·Σxᵢ, el EMV es λ̂ = 1/x̄ y la información de Fisher de una\n"
            "observación es I(λ) = 1/λ². Así, el error estándar aproximado de λ̂ es\n"
            "λ̂/√n (reemplazando λ por λ̂ en 1/√(n·I(λ))).\n"
            "\n"
            "Escribe `emv_exponencial(x, nivel=0.95)` que devuelva\n"
            "\n"
            '    {"lam": λ̂, "ee": λ̂/√n, "ic": (λ̂ − z·ee, λ̂ + z·ee), "logL": ℓ(λ̂)}\n'
            "\n"
            "con z = Φ⁻¹(1 − (1 − nivel)/2). Si algún dato es negativo o la lista está\n"
            "vacía, lanza `ValueError`.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "from scipy import stats\n"
            "\n"
            "def emv_exponencial(x, nivel=0.95):\n"
            "    x = np.asarray(x, dtype=float)\n"
            "    lam = x.mean()          # TODO: ¿es la media o su inverso?\n"
            '    return {"lam": float(lam)}\n'
        ),
        "reference_solution": (
            "import numpy as np\n"
            "from scipy import stats\n"
            "\n"
            "def emv_exponencial(x, nivel=0.95):\n"
            "    x = np.asarray(x, dtype=float)\n"
            "    if x.size == 0 or np.any(x < 0):\n"
            '        raise ValueError("datos no válidos para una exponencial")\n'
            "    n = x.size\n"
            "    lam = 1 / x.mean()\n"
            "    ee = lam / np.sqrt(n)\n"
            "    z = stats.norm.ppf(1 - (1 - nivel) / 2)\n"
            "    logL = n * np.log(lam) - lam * x.sum()\n"
            '    return {"lam": float(lam), "ee": float(ee),\n'
            '            "ic": (float(lam - z * ee), float(lam + z * ee)), "logL": float(logL)}\n'
        ),
        "hidden_tests": [
            {
                "name": "estimación y log-verosimilitud",
                "code": (
                    "import numpy as np\n"
                    "from scipy import stats\n"
                    "x = [0.5, 2.0, 1.1, 0.3, 1.6]\n"
                    "r = emv_exponencial(x)\n"
                    'assert abs(r["lam"] - 1 / 1.1) < 1e-12\n'
                    'assert abs(r["logL"] - stats.expon.logpdf(x, scale=1.1).sum()) < 1e-10\n'
                ),
            },
            {
                "name": "intervalo de Wald",
                "code": (
                    "from scipy import stats\n"
                    "r = emv_exponencial([0.5, 2.0, 1.1, 0.3, 1.6], 0.9)\n"
                    "z = stats.norm.ppf(0.95)\n"
                    "lam = 1 / 1.1\n"
                    'assert abs(r["ic"][0] - (lam - z * lam / 5 ** 0.5)) < 1e-12 and abs(r["ee"] - lam / 5 ** 0.5) < 1e-12\n'
                ),
            },
            {
                "name": "datos inválidos",
                "code": (
                    "for mal in ([], [1.0, -0.2]):\n"
                    "    try:\n"
                    "        emv_exponencial(mal)\n"
                    "        assert False\n"
                    "    except ValueError:\n"
                    "        pass\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-cobertura-wald-wilson",
        "title": "Cobertura exacta de Wald contra Wilson",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "hard",
        "topic": "inferencia",
        "prompt": (
            "Sin statsmodels, compara la cobertura exacta de los intervalos de Wald y de\n"
            "Wilson para una proporción.\n"
            "\n"
            "1. `ic_wald(k, n, z)`: p̂ ± z·√(p̂(1 − p̂)/n), sin recortar a [0, 1].\n"
            "2. `ic_wilson(k, n, z)`: centro (p̂ + z²/(2n))/(1 + z²/n) y semiancho\n"
            "   z/(1 + z²/n)·√(p̂(1 − p̂)/n + z²/(4n²)).\n"
            "3. `cobertura(n, p, metodo, z)`: Σₖ P(X = k)·[p está en el intervalo de k],\n"
            '   con X ~ Bin(n, p), para `metodo` igual a `"wald"` o `"wilson"`. Puedes usar\n'
            "   `math.comb` o `scipy.stats.binom.pmf`.\n"
            "4. `peor_cobertura(n, metodo, z, malla)`: el mínimo de `cobertura` sobre los\n"
            "   valores de p de la lista `malla`.\n"
            "\n"
            "Con n = 30 y z = 1,96, la peor cobertura de Wald sobre una malla de p entre\n"
            "0,01 y 0,99 baja de 0,6; la de Wilson se queda cerca de 0,8 o más.\n"
        ),
        "starter_code": (
            "import math\n"
            "\n"
            "def ic_wald(k, n, z):\n"
            "    p = k / n\n"
            "    m = z * math.sqrt(p * (1 - p) / n)\n"
            "    return p - m, p + m\n"
            "\n"
            "def ic_wilson(k, n, z):\n"
            "    # TODO\n"
            "    return ic_wald(k, n, z)\n"
            "\n"
            "def cobertura(n, p, metodo, z):\n"
            "    # TODO: suma de probabilidades binomiales\n"
            "    return 0.95\n"
            "\n"
            "def peor_cobertura(n, metodo, z, malla):\n"
            "    return min(cobertura(n, p, metodo, z) for p in malla)\n"
        ),
        "reference_solution": (
            "import math\n"
            "\n"
            "def ic_wald(k, n, z):\n"
            "    p = k / n\n"
            "    m = z * math.sqrt(p * (1 - p) / n)\n"
            "    return p - m, p + m\n"
            "\n"
            "def ic_wilson(k, n, z):\n"
            "    p = k / n\n"
            "    d = 1 + z**2 / n\n"
            "    centro = (p + z**2 / (2 * n)) / d\n"
            "    semi = z / d * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))\n"
            "    return centro - semi, centro + semi\n"
            "\n"
            "def cobertura(n, p, metodo, z):\n"
            '    f = ic_wald if metodo == "wald" else ic_wilson\n'
            "    total = 0.0\n"
            "    for k in range(n + 1):\n"
            "        bajo, alto = f(k, n, z)\n"
            "        if bajo <= p <= alto:\n"
            "            total += math.comb(n, k) * p**k * (1 - p) ** (n - k)\n"
            "    return total\n"
            "\n"
            "def peor_cobertura(n, metodo, z, malla):\n"
            "    return min(cobertura(n, p, metodo, z) for p in malla)\n"
        ),
        "hidden_tests": [
            {
                "name": "Wilson coincide con statsmodels",
                "code": (
                    "from statsmodels.stats.proportion import proportion_confint\n"
                    "for k, n in [(0, 30), (4, 30), (29, 30)]:\n"
                    "    a = ic_wilson(k, n, 1.959963984540054)\n"
                    '    b = proportion_confint(k, n, alpha=0.05, method="wilson")\n'
                    "    assert abs(a[0] - b[0]) < 1e-10 and abs(a[1] - b[1]) < 1e-10\n"
                ),
            },
            {
                "name": "cobertura exacta de Wald",
                "code": (
                    "import numpy as np\n"
                    "from scipy import stats\n"
                    "z = 1.959963984540054\n"
                    "k = np.arange(21)\n"
                    "p = 0.1\n"
                    "ph = k / 20\n"
                    "m = z * np.sqrt(ph * (1 - ph) / 20)\n"
                    "esperada = stats.binom.pmf(k, 20, p)[(ph - m <= p) & (p <= ph + m)].sum()\n"
                    'assert abs(cobertura(20, 0.1, "wald", z) - esperada) < 1e-12\n'
                ),
            },
            {
                "name": "Wald cubre mucho peor que Wilson",
                "code": (
                    "malla = [i / 100 for i in range(1, 100)]\n"
                    "z = 1.959963984540054\n"
                    'w, s = peor_cobertura(30, "wald", z, malla), peor_cobertura(30, "wilson", z, malla)\n'
                    "assert w < 0.6 and s > 0.8\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-valor-p-t-a-mano",
        "title": "Valor p de una prueba t sin scipy",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "hard",
        "topic": "inferencia",
        "prompt": (
            "Calcula el valor p bilateral de una prueba t de una muestra usando solo `math`\n"
            "y `numpy`.\n"
            "\n"
            "1. `densidad_t(x, gl)`: la densidad de la t de Student,\n"
            "   Γ((gl + 1)/2) / (√(gl·π)·Γ(gl/2)) · (1 + x²/gl)^(−(gl + 1)/2).\n"
            "   Usa `math.lgamma`.\n"
            "2. `cola_t(t, gl, m=20000)`: P(T ≥ t) para t ≥ 0, como 1/2 menos la integral de\n"
            "   la densidad entre 0 y t, aproximada con la regla de Simpson con m\n"
            "   subintervalos (m par).\n"
            "3. `prueba_t(x, mu0)`: devuelve `(t, p)` con t = (x̄ − mu0)/(s/√n) y\n"
            "   p = 2·P(Tₙ₋₁ ≥ |t|).\n"
            "\n"
            "El resultado debe coincidir con `scipy.stats.ttest_1samp` hasta 10⁻⁷.\n"
        ),
        "starter_code": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def densidad_t(x, gl):\n"
            "    # TODO\n"
            "    return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)\n"
            "\n"
            "def cola_t(t, gl, m=20000):\n"
            "    # TODO: Simpson entre 0 y t\n"
            "    return 0.5\n"
            "\n"
            "def prueba_t(x, mu0):\n"
            "    x = np.asarray(x, dtype=float)\n"
            "    t = (x.mean() - mu0) / (x.std(ddof=1) / math.sqrt(x.size))\n"
            "    return float(t), 2 * cola_t(abs(t), x.size - 1)\n"
        ),
        "reference_solution": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def densidad_t(x, gl):\n"
            "    c = math.lgamma((gl + 1) / 2) - math.lgamma(gl / 2) - 0.5 * math.log(gl * math.pi)\n"
            "    return np.exp(c) * (1 + np.asarray(x, float) ** 2 / gl) ** (-(gl + 1) / 2)\n"
            "\n"
            "def cola_t(t, gl, m=20000):\n"
            "    if m % 2:\n"
            "        m += 1\n"
            "    u = np.linspace(0.0, t, m + 1)\n"
            "    f = densidad_t(u, gl)\n"
            "    h = t / m\n"
            "    integral = h / 3 * (f[0] + f[-1] + 4 * f[1:-1:2].sum() + 2 * f[2:-1:2].sum())\n"
            "    return float(0.5 - integral)\n"
            "\n"
            "def prueba_t(x, mu0):\n"
            "    x = np.asarray(x, dtype=float)\n"
            "    t = (x.mean() - mu0) / (x.std(ddof=1) / math.sqrt(x.size))\n"
            "    return float(t), 2 * cola_t(abs(t), x.size - 1)\n"
        ),
        "hidden_tests": [
            {
                "name": "densidad",
                "code": (
                    "from scipy import stats\n"
                    "for x, gl in [(0.0, 3), (1.7, 5), (-2.2, 12)]:\n"
                    "    assert abs(float(densidad_t(x, gl)) - stats.t.pdf(x, gl)) < 1e-12\n"
                ),
            },
            {
                "name": "valor p igual al de scipy",
                "code": (
                    "from scipy import stats\n"
                    "x = [3.4, 2.9, 4.1, 3.8, 2.7, 3.6, 4.4, 3.1, 3.9, 2.8]\n"
                    "t, p = prueba_t(x, 3.0)\n"
                    "r = stats.ttest_1samp(x, 3.0)\n"
                    "assert abs(t - r.statistic) < 1e-10 and abs(p - r.pvalue) < 1e-7\n"
                ),
            },
            {
                "name": "cola de una t con pocos gl",
                "code": (
                    "from scipy import stats\n"
                    "assert abs(cola_t(2.5, 2) - stats.t.sf(2.5, 2)) < 1e-8\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-potencia-t-no-central",
        "title": "Potencia exacta de la t de una muestra",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Para la prueba t bilateral de una muestra, H₀: μ = μ₀, con datos normales de\n"
            "desviación σ, el estadístico tiene, si la media real es μ₀ + δ, una t no\n"
            "central con n − 1 gl y parámetro de no centralidad λ = (δ/σ)·√n.\n"
            "\n"
            "1. `potencia_t1(d, n, alfa=0.05)`: con d = δ/σ, devuelve\n"
            "   P(T' > c) + P(T' < −c), c = t(1 − α/2; n − 1), usando `stats.nct`.\n"
            "2. `n_minimo(d, potencia=0.8, alfa=0.05)`: el menor entero n ≥ 2 con\n"
            "   potencia_t1(d, n, alfa) ≥ potencia.\n"
            "\n"
            "Comprueba tu resultado con `statsmodels.stats.power.TTestPower`.\n"
        ),
        "starter_code": (
            "import math\n"
            "from scipy import stats\n"
            "\n"
            "def potencia_t1(d, n, alfa=0.05):\n"
            "    z = stats.norm.ppf(1 - alfa / 2)\n"
            "    return float(stats.norm.sf(z - d * math.sqrt(n)))   # TODO: es la aproximación normal\n"
            "\n"
            "def n_minimo(d, potencia=0.8, alfa=0.05):\n"
            "    n = 2\n"
            "    while potencia_t1(d, n, alfa) < potencia:\n"
            "        n += 1\n"
            "    return n\n"
        ),
        "reference_solution": (
            "import math\n"
            "from scipy import stats\n"
            "\n"
            "def potencia_t1(d, n, alfa=0.05):\n"
            "    gl, lam = n - 1, d * math.sqrt(n)\n"
            "    c = stats.t.ppf(1 - alfa / 2, gl)\n"
            "    return float(stats.nct.sf(c, gl, lam) + stats.nct.cdf(-c, gl, lam))\n"
            "\n"
            "def n_minimo(d, potencia=0.8, alfa=0.05):\n"
            "    n = 2\n"
            "    while potencia_t1(d, n, alfa) < potencia:\n"
            "        n += 1\n"
            "    return n\n"
        ),
        "hidden_tests": [
            {
                "name": "coincide con TTestPower",
                "code": (
                    "from statsmodels.stats.power import TTestPower\n"
                    "for d, n in [(0.5, 20), (0.8, 10), (0.3, 60)]:\n"
                    "    assert abs(potencia_t1(d, n) - TTestPower().power(effect_size=d, nobs=n, alpha=0.05)) < 1e-6\n"
                ),
            },
            {
                "name": "tamaño de muestra",
                "code": (
                    "import math\n"
                    "from statsmodels.stats.power import TTestPower\n"
                    "assert n_minimo(0.5) == math.ceil(TTestPower().solve_power(effect_size=0.5, power=0.8, alpha=0.05))\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-holm-desde-cero",
        "title": "Valores p ajustados de Holm",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "El método de Holm controla la tasa de error por familia con m pruebas. Con los\n"
            "valores p ordenados p₍₁₎ ≤ ... ≤ p₍ₘ₎, el valor p ajustado del j-ésimo es\n"
            "\n"
            "    p̃₍ⱼ₎ = max_{i ≤ j} min(1, (m − i + 1)·p₍ᵢ₎),\n"
            "\n"
            "y se rechaza Hᵢ si su p ajustado es ≤ α. Escribe `holm(p, alfa=0.05)` que\n"
            "devuelva la tupla `(rechaza, p_ajustados)`, dos listas en el **orden original**\n"
            'de `p`. Debe coincidir con `multipletests(p, method="holm")` de statsmodels.\n'
        ),
        "starter_code": (
            "def holm(p, alfa=0.05):\n"
            "    m = len(p)\n"
            "    ajustados = [min(1.0, m * x) for x in p]      # TODO: esto es Bonferroni\n"
            "    return [a <= alfa for a in ajustados], ajustados\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def holm(p, alfa=0.05):\n"
            "    p = np.asarray(p, dtype=float)\n"
            "    m = p.size\n"
            "    orden = np.argsort(p)\n"
            "    escalados = np.minimum(1.0, (m - np.arange(m)) * p[orden])\n"
            "    ajust_ord = np.maximum.accumulate(escalados)\n"
            "    ajustados = np.empty(m)\n"
            "    ajustados[orden] = ajust_ord\n"
            "    return [bool(a <= alfa) for a in ajustados], [float(a) for a in ajustados]\n"
        ),
        "hidden_tests": [
            {
                "name": "coincide con multipletests",
                "code": (
                    "import numpy as np\n"
                    "from statsmodels.stats.multitest import multipletests\n"
                    "p = [0.041, 0.001, 0.20, 0.012, 0.81, 0.030, 0.008, 0.47]\n"
                    "r, a = holm(p)\n"
                    'r2, a2, _, _ = multipletests(p, alpha=0.05, method="holm")\n'
                    "assert list(r2) == r and np.allclose(a, a2)\n"
                ),
            },
            {
                "name": "monotonía",
                "code": (
                    "r, a = holm([0.01, 0.011, 0.02, 0.5])\n"
                    "# escalados: 0.04, 0.033, 0.04, 0.5; el máximo acumulado los deja en 0.04\n"
                    "assert all(abs(v - e) < 1e-12 for v, e in zip(a, [0.04, 0.04, 0.04, 0.5])) and r == [True, True, True, False]\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-bootstrap-percentil",
        "title": "Intervalo bootstrap percentil para una correlación",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Sin `scipy.stats.bootstrap`, construye un intervalo percentil para el\n"
            "coeficiente de correlación de Pearson remuestreando **pares** (xᵢ, yᵢ).\n"
            "\n"
            "Escribe `ic_correlacion(x, y, B, nivel, semilla)` que:\n"
            "\n"
            "1. genere los índices con `np.random.default_rng(semilla).integers(0, n, size=(B, n))`;\n"
            "2. calcule la correlación de cada réplica (`np.corrcoef` de la fila de x y la\n"
            "   de y con esos índices);\n"
            "3. devuelva `(r, bajo, alto)`: la correlación de los datos originales y los\n"
            "   cuantiles (1 − nivel)/2 y 1 − (1 − nivel)/2 de las réplicas, con\n"
            "   `np.quantile`.\n"
            "\n"
            "Remuestrear x e y por separado rompería los pares y daría correlaciones\n"
            "cercanas a 0.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def ic_correlacion(x, y, B, nivel, semilla):\n"
            "    x, y = np.asarray(x, float), np.asarray(y, float)\n"
            "    n = x.size\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    ix = rng.integers(0, n, size=(B, n))\n"
            "    iy = rng.integers(0, n, size=(B, n))     # TODO: ¿índices distintos para x e y?\n"
            "    reps = [np.corrcoef(x[a], y[b])[0, 1] for a, b in zip(ix, iy)]\n"
            "    a = (1 - nivel) / 2\n"
            "    bajo, alto = np.quantile(reps, [a, 1 - a])\n"
            "    return float(np.corrcoef(x, y)[0, 1]), float(bajo), float(alto)\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def ic_correlacion(x, y, B, nivel, semilla):\n"
            "    x, y = np.asarray(x, float), np.asarray(y, float)\n"
            "    n = x.size\n"
            "    idx = np.random.default_rng(semilla).integers(0, n, size=(B, n))\n"
            "    reps = np.array([np.corrcoef(x[i], y[i])[0, 1] for i in idx])\n"
            "    a = (1 - nivel) / 2\n"
            "    bajo, alto = np.quantile(reps, [a, 1 - a])\n"
            "    return float(np.corrcoef(x, y)[0, 1]), float(bajo), float(alto)\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce la receta",
                "code": (
                    "import numpy as np\n"
                    "rng = np.random.default_rng(3)\n"
                    "x = rng.normal(size=40)\n"
                    "y = 0.6 * x + rng.normal(size=40)\n"
                    "r, b, a = ic_correlacion(x, y, 2000, 0.9, 7)\n"
                    "idx = np.random.default_rng(7).integers(0, 40, size=(2000, 40))\n"
                    "reps = [np.corrcoef(x[i], y[i])[0, 1] for i in idx]\n"
                    "assert abs(b - np.quantile(reps, 0.05)) < 1e-12 and abs(a - np.quantile(reps, 0.95)) < 1e-12\n"
                    "assert b < r < a\n"
                ),
            },
            {
                "name": "contiene una correlación fuerte",
                "code": (
                    "import numpy as np\n"
                    "rng = np.random.default_rng(4)\n"
                    "x = rng.normal(size=60)\n"
                    "y = x + 0.5 * rng.normal(size=60)\n"
                    "r, b, a = ic_correlacion(x, y, 2000, 0.95, 1)\n"
                    "assert b > 0.6\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-permutacion-dos-medias",
        "title": "Prueba de permutación para dos medias",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Escribe `p_permutacion(x, y, B, semilla)` para H₀: x e y vienen de la misma\n"
            "distribución, con estadístico T = x̄ − ȳ y alternativa bilateral:\n"
            "\n"
            "1. junta los datos y genera B permutaciones con\n"
            "   `rng.permutation(n)` en un ciclo, con `rng = np.random.default_rng(semilla)`;\n"
            "2. en cada una, los primeros len(x) datos permutados forman el grupo x;\n"
            "3. cuenta c = número de permutaciones con |T*| ≥ |T_obs| − 10⁻¹²;\n"
            "4. devuelve (c + 1)/(B + 1).\n"
            "\n"
            "El +1 cuenta el reparto observado y evita valores p iguales a 0.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def p_permutacion(x, y, B, semilla):\n"
            "    x, y = np.asarray(x, float), np.asarray(y, float)\n"
            "    todos = np.concatenate([x, y])\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    t_obs = x.mean() - y.mean()\n"
            "    c = 0\n"
            "    for _ in range(B):\n"
            "        perm = todos[rng.permutation(todos.size)]\n"
            "        t = perm[:x.size].mean() - perm[x.size:].mean()\n"
            "        c += abs(t) >= abs(t_obs) - 1e-12\n"
            "    return c / B                    # TODO\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def p_permutacion(x, y, B, semilla):\n"
            "    x, y = np.asarray(x, float), np.asarray(y, float)\n"
            "    todos = np.concatenate([x, y])\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    t_obs = x.mean() - y.mean()\n"
            "    c = 0\n"
            "    for _ in range(B):\n"
            "        perm = todos[rng.permutation(todos.size)]\n"
            "        t = perm[:x.size].mean() - perm[x.size:].mean()\n"
            "        c += abs(t) >= abs(t_obs) - 1e-12\n"
            "    return (c + 1) / (B + 1)\n"
        ),
        "hidden_tests": [
            {
                "name": "nunca 0",
                "code": (
                    "x = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19.0]\n"
                    "y = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9.0]\n"
                    "assert p_permutacion(x, y, 9, 1) == 0.1\n"
                ),
            },
            {
                "name": "cerca del valor exacto",
                "code": (
                    "from itertools import combinations\n"
                    "import numpy as np\n"
                    "x, y = [18.2, 21.5, 19.9, 22.8, 20.1], [15.1, 17.3, 16.8, 18.0, 19.5]\n"
                    "todos = np.array(x + y)\n"
                    "t_obs = np.mean(x) - np.mean(y)\n"
                    "cuenta = 0\n"
                    "for g in combinations(range(10), 5):\n"
                    "    m = np.zeros(10, bool); m[list(g)] = True\n"
                    "    cuenta += abs(todos[m].mean() - todos[~m].mean()) >= abs(t_obs) - 1e-12\n"
                    "exacto = cuenta / 252\n"
                    "p = p_permutacion(x, y, 20000, 2)\n"
                    "assert abs(p - exacto) < 0.01\n"
                    "assert p_permutacion(x, y, 1, 3) >= 0.5      # con B = 1, (c + 1)/2\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-minimos-cuadrados-lstsq",
        "title": "Regresión múltiple con álgebra lineal",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Para el modelo y = Xβ + ε con X de n × p (incluida la columna de unos):\n"
            "\n"
            "    β̂ = solución de mínimos cuadrados (usa `np.linalg.lstsq`),\n"
            "    σ̂² = ‖y − Xβ̂‖²/(n − p),\n"
            "    ee(β̂) = √diag(σ̂²·(XᵀX)⁻¹),\n"
            "    R² = 1 − SSE/SST.\n"
            "\n"
            "Escribe `ols(X, y)` que devuelva el diccionario\n"
            '`{"beta": array, "ee": array, "sigma2": float, "r2": float}`. Debe coincidir\n'
            "con `statsmodels.api.OLS(y, X).fit()`.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def ols(X, y):\n"
            "    X, y = np.asarray(X, float), np.asarray(y, float)\n"
            "    beta = np.linalg.lstsq(X, y, rcond=None)[0]\n"
            "    e = y - X @ beta\n"
            "    sigma2 = e @ e / X.shape[0]          # TODO: grados de libertad\n"
            '    return {"beta": beta, "sigma2": float(sigma2)}\n'
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def ols(X, y):\n"
            "    X, y = np.asarray(X, float), np.asarray(y, float)\n"
            "    n, p = X.shape\n"
            "    beta = np.linalg.lstsq(X, y, rcond=None)[0]\n"
            "    e = y - X @ beta\n"
            "    sigma2 = float(e @ e / (n - p))\n"
            "    ee = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))\n"
            "    r2 = 1 - (e @ e) / np.sum((y - y.mean()) ** 2)\n"
            '    return {"beta": beta, "ee": ee, "sigma2": sigma2, "r2": float(r2)}\n'
        ),
        "hidden_tests": [
            {
                "name": "coincide con statsmodels",
                "code": (
                    "import numpy as np\n"
                    "import statsmodels.api as sm\n"
                    "rng = np.random.default_rng(5)\n"
                    "X = sm.add_constant(rng.normal(size=(50, 3)))\n"
                    "y = X @ np.array([1.0, 2.0, -0.5, 0.0]) + rng.normal(size=50)\n"
                    "r = ols(X, y)\n"
                    "s = sm.OLS(y, X).fit()\n"
                    'assert np.allclose(r["beta"], s.params) and np.allclose(r["ee"], s.bse)\n'
                    'assert abs(r["sigma2"] - s.scale) < 1e-10 and abs(r["r2"] - s.rsquared) < 1e-10\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-inferencia-vif-desde-cero",
        "title": "Factor de inflación de la varianza desde cero",
        "source_path": "estadistica/curso3_inferencia/retos_curso3.py",
        "difficulty": "medium",
        "topic": "inferencia",
        "prompt": (
            "Para la matriz de predictores Z (n × k, **sin** la columna de unos), el VIF de\n"
            "la columna j es 1/(1 − R²ⱼ), con R²ⱼ el R² de la regresión de la columna j\n"
            "sobre las demás **con intercepto**.\n"
            "\n"
            "Escribe `vif(Z)` que devuelva un array con los k VIF, usando\n"
            "`np.linalg.lstsq`. Debe coincidir con\n"
            "`variance_inflation_factor(sm.add_constant(Z), j + 1)` de statsmodels.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def vif(Z):\n"
            "    Z = np.asarray(Z, float)\n"
            "    k = Z.shape[1]\n"
            "    r = np.corrcoef(Z, rowvar=False)\n"
            "    return np.array([1 / (1 - r[j, (j + 1) % k] ** 2) for j in range(k)])   # TODO: una sola correlación no basta\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def vif(Z):\n"
            "    Z = np.asarray(Z, float)\n"
            "    n, k = Z.shape\n"
            "    out = np.empty(k)\n"
            "    for j in range(k):\n"
            "        y = Z[:, j]\n"
            "        X = np.column_stack([np.ones(n), np.delete(Z, j, axis=1)])\n"
            "        b = np.linalg.lstsq(X, y, rcond=None)[0]\n"
            "        e = y - X @ b\n"
            "        r2 = 1 - (e @ e) / np.sum((y - y.mean()) ** 2)\n"
            "        out[j] = 1 / (1 - r2)\n"
            "    return out\n"
        ),
        "hidden_tests": [
            {
                "name": "coincide con statsmodels",
                "code": (
                    "import numpy as np\n"
                    "import statsmodels.api as sm\n"
                    "from statsmodels.stats.outliers_influence import variance_inflation_factor\n"
                    "rng = np.random.default_rng(6)\n"
                    "a = rng.normal(size=100)\n"
                    "b = a + 0.4 * rng.normal(size=100)\n"
                    "c = rng.normal(size=100)\n"
                    "d = a - c + 0.3 * rng.normal(size=100)\n"
                    "Z = np.column_stack([a, b, c, d])\n"
                    "X = sm.add_constant(Z)\n"
                    "esperado = [variance_inflation_factor(X, j + 1) for j in range(4)]\n"
                    "assert np.allclose(vif(Z), esperado)\n"
                ),
            },
        ],
    },
]

BAYESIANA_RETOS: list[dict] = [
    {
        "slug": "pycode-bayesiana-resumen-beta",
        "title": "Resumen completo de una posterior Beta",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "easy",
        "topic": "bayesiana",
        "prompt": (
            "Con previa Beta(a, b) y k éxitos en n ensayos, la posterior es\n"
            "Beta(a' , b') con a' = a + k y b' = b + n − k. Sin usar scipy, escribe\n"
            "`resumen_beta(a, b, k, n)` que devuelva el diccionario\n"
            "\n"
            '    {"a": a\', "b": b\', "media": ..., "moda": ..., "varianza": ...}\n'
            "\n"
            "con media a'/(a' + b'), moda (a' − 1)/(a' + b' − 2) (definida si a', b' > 1;\n"
            "si no, devuelve None en \"moda\") y varianza a'b'/((a' + b')²(a' + b' + 1)).\n"
        ),
        "starter_code": (
            "def resumen_beta(a, b, k, n):\n"
            "    a2, b2 = a + k, b + n\n"
            "    # TODO: media, moda (o None) y varianza\n"
            '    return {"a": a2, "b": b2}\n'
        ),
        "reference_solution": (
            "def resumen_beta(a, b, k, n):\n"
            "    a2, b2 = a + k, b + n - k\n"
            "    s = a2 + b2\n"
            "    moda = (a2 - 1) / (s - 2) if a2 > 1 and b2 > 1 else None\n"
            '    return {"a": a2, "b": b2, "media": a2 / s, "moda": moda,\n'
            '            "varianza": a2 * b2 / (s**2 * (s + 1))}\n'
        ),
        "hidden_tests": [
            {
                "name": "coincide con scipy",
                "code": (
                    "from scipy import stats, optimize\n"
                    "r = resumen_beta(2, 3, 7, 20)\n"
                    "d = stats.beta(9, 16)\n"
                    'assert (r["a"], r["b"]) == (9, 16)\n'
                    'assert abs(r["media"] - d.mean()) < 1e-12 and abs(r["varianza"] - d.var()) < 1e-12\n'
                    'm = optimize.minimize_scalar(lambda t: -d.pdf(t), bounds=(0, 1), method="bounded", options={"xatol": 1e-10}).x\n'
                    'assert abs(r["moda"] - m) < 1e-6\n'
                ),
            },
            {
                "name": "moda no definida",
                "code": (
                    "r = resumen_beta(1, 1, 0, 5)\n"
                    'assert r["moda"] is None and r["a"] == 1 and r["b"] == 6\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-bayesiana-predictiva-poisson-gamma",
        "title": "Predictiva Poisson–Gamma a mano",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "medium",
        "topic": "bayesiana",
        "prompt": (
            "Con previa Gamma(α, β) (β tasa) y conteos Poisson y₁, ..., yₙ, la predictiva\n"
            "posterior de un conteo nuevo es\n"
            "\n"
            "    P(Ỹ = j | y) = Γ(α' + j)/(Γ(α')·j!) · (β'/(β' + 1))^α' · (1/(β' + 1))^j,\n"
            "\n"
            "con α' = α + Σyᵢ y β' = β + n. Escribe `predictiva_pg(alfa, beta, y, j_max)`\n"
            "que devuelva el array de probabilidades para j = 0, ..., j_max calculadas con\n"
            "esta fórmula en escala logarítmica (`math.lgamma`), sin usar scipy.stats.\n"
        ),
        "starter_code": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def predictiva_pg(alfa, beta, y, j_max):\n"
            "    y = np.asarray(y)\n"
            "    lam = (alfa + y.sum()) / (beta + y.size)\n"
            "    # TODO: esto es una Poisson en la media posterior, no la predictiva\n"
            "    return np.array([math.exp(-lam) * lam**j / math.factorial(j) for j in range(j_max + 1)])\n"
        ),
        "reference_solution": (
            "import math\n"
            "import numpy as np\n"
            "\n"
            "def predictiva_pg(alfa, beta, y, j_max):\n"
            "    y = np.asarray(y)\n"
            "    a2, b2 = alfa + y.sum(), beta + y.size\n"
            "    out = []\n"
            "    for j in range(j_max + 1):\n"
            "        lp = (math.lgamma(a2 + j) - math.lgamma(a2) - math.lgamma(j + 1)\n"
            "              + a2 * math.log(b2 / (b2 + 1)) - j * math.log(b2 + 1))\n"
            "        out.append(math.exp(lp))\n"
            "    return np.array(out)\n"
        ),
        "hidden_tests": [
            {
                "name": "coincide con nbinom",
                "code": (
                    "import numpy as np\n"
                    "from scipy import stats\n"
                    "p = predictiva_pg(2.0, 0.5, [4, 6, 3, 5, 7, 2, 5, 4, 6, 3], 30)\n"
                    "a2, b2 = 47, 10.5\n"
                    "assert np.allclose(p, stats.nbinom.pmf(np.arange(31), a2, b2 / (b2 + 1)), atol=1e-12)\n"
                ),
            },
            {
                "name": "coincide con la simulación",
                "code": (
                    "import numpy as np\n"
                    "rng = np.random.default_rng(3)\n"
                    "lam = rng.gamma(1 + 9, 1 / (1 + 4), size=400000)\n"
                    "sim = rng.poisson(lam)\n"
                    "p = predictiva_pg(1, 1, [2, 3, 1, 3], 6)\n"
                    "frec = np.array([np.mean(sim == j) for j in range(7)])\n"
                    "assert np.max(np.abs(p - frec)) < 0.004\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-bayesiana-hpd-beta-exacto",
        "title": "Intervalo HPD exacto de una Beta",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "hard",
        "topic": "bayesiana",
        "prompt": (
            "Para una Beta(a, b) unimodal (a, b > 1), el intervalo HPD de nivel γ es el más\n"
            "corto entre los intervalos [l, u] con F(u) − F(l) = γ. Si se fija la\n"
            "probabilidad que queda a la izquierda, c = F(l) ∈ [0, 1 − γ], entonces\n"
            "l = F⁻¹(c) y u = F⁻¹(c + γ). Escribe `hpd_beta(a, b, nivel=0.95)` que encuentre\n"
            "el c que minimiza el ancho u − l con\n"
            '`scipy.optimize.minimize_scalar(..., bounds=(0, 1 - nivel), method="bounded",\n'
            'options={"xatol": 1e-12})` y devuelva la tupla `(l, u)`.\n'
        ),
        "starter_code": (
            "from scipy import stats, optimize\n"
            "\n"
            "def hpd_beta(a, b, nivel=0.95):\n"
            "    d = stats.beta(a, b)\n"
            "    # TODO: este es el intervalo de colas iguales, no el más corto\n"
            "    return d.ppf((1 - nivel) / 2), d.ppf((1 + nivel) / 2)\n"
        ),
        "reference_solution": (
            "from scipy import stats, optimize\n"
            "\n"
            "def hpd_beta(a, b, nivel=0.95):\n"
            "    d = stats.beta(a, b)\n"
            "    ancho = lambda c: d.ppf(c + nivel) - d.ppf(c)\n"
            '    c = optimize.minimize_scalar(ancho, bounds=(0, 1 - nivel), method="bounded",\n'
            '                                 options={"xatol": 1e-12}).x\n'
            "    return d.ppf(c), d.ppf(c + nivel)\n"
        ),
        "hidden_tests": [
            {
                "name": "probabilidad y densidades iguales en los extremos",
                "code": (
                    "from scipy import stats\n"
                    "l, u = hpd_beta(3, 19)\n"
                    "d = stats.beta(3, 19)\n"
                    "assert abs(d.cdf(u) - d.cdf(l) - 0.95) < 1e-9\n"
                    "assert abs(d.pdf(l) - d.pdf(u)) < 1e-4 * d.pdf(l)\n"
                ),
            },
            {
                "name": "más corto que colas iguales",
                "code": (
                    "from scipy import stats\n"
                    "l, u = hpd_beta(2, 9, 0.9)\n"
                    "lc, uc = stats.beta(2, 9).ppf([0.05, 0.95])\n"
                    "assert u - l < uc - lc - 1e-3\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-bayesiana-gibbs-normal",
        "title": "Gibbs para el modelo normal semiconjugado",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "hard",
        "topic": "bayesiana",
        "prompt": (
            "Modelo: yᵢ | θ, σ² ~ N(θ, σ²), con θ ~ N(μ₀, τ₀²) y 1/σ² ~ Gamma(ν₀/2, ν₀σ₀²/2)\n"
            "independientes. Escribe `gibbs_normal(y, mu0, t20, nu0, s20, S, semilla)` que\n"
            "empiece en θ = ȳ, σ² = varianza muestral (ddof=1) y repita S veces, con\n"
            "`rng = np.random.default_rng(semilla)`:\n"
            "\n"
            "1. θ ~ N(μₙ, τₙ²) con 1/τₙ² = 1/τ₀² + n/σ² y μₙ = (μ₀/τ₀² + nȳ/σ²)·τₙ²;\n"
            "2. 1/σ² ~ Gamma((ν₀ + n)/2, tasa (ν₀σ₀² + Σ(yᵢ − θ)²)/2).\n"
            "\n"
            "Devuelve un array S × 2 con (θ, σ²) en cada fila. Recuerda que\n"
            "`rng.gamma(forma, escala)` recibe la escala = 1/tasa.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def gibbs_normal(y, mu0, t20, nu0, s20, S, semilla):\n"
            "    y = np.asarray(y, float)\n"
            "    n, ybar = y.size, y.mean()\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    theta, sig2 = ybar, y.var(ddof=1)\n"
            "    out = np.empty((S, 2))\n"
            "    for s in range(S):\n"
            "        # TODO: muestrear theta y sigma2 de sus condicionales\n"
            "        out[s] = theta, sig2\n"
            "    return out\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def gibbs_normal(y, mu0, t20, nu0, s20, S, semilla):\n"
            "    y = np.asarray(y, float)\n"
            "    n, ybar = y.size, y.mean()\n"
            "    rng = np.random.default_rng(semilla)\n"
            "    theta, sig2 = ybar, y.var(ddof=1)\n"
            "    out = np.empty((S, 2))\n"
            "    for s in range(S):\n"
            "        prec = 1 / t20 + n / sig2\n"
            "        theta = rng.normal((mu0 / t20 + n * ybar / sig2) / prec, np.sqrt(1 / prec))\n"
            "        tasa = (nu0 * s20 + np.sum((y - theta) ** 2)) / 2\n"
            "        sig2 = 1 / rng.gamma((nu0 + n) / 2, 1 / tasa)\n"
            "        out[s] = theta, sig2\n"
            "    return out\n"
        ),
        "hidden_tests": [
            {
                "name": "media de theta igual a la de una malla 2D",
                "code": (
                    "import numpy as np\n"
                    "from scipy import stats\n"
                    "y = np.array([312, 287, 341, 298, 305, 330, 276, 319, 301, 295, 324, 310], float)\n"
                    "mu0, t20, nu0, s20 = 280.0, 225.0, 2.0, 400.0\n"
                    "m = gibbs_normal(y, mu0, t20, nu0, s20, 20000, 5)[1000:]\n"
                    "th = np.linspace(250, 360, 600)\n"
                    "pr = np.linspace(1e-4, 0.02, 600)\n"
                    'T, R = np.meshgrid(th, pr, indexing="ij")\n'
                    "lp = (stats.norm.logpdf(T, mu0, np.sqrt(t20)) + stats.gamma.logpdf(R, nu0 / 2, scale=2 / (nu0 * s20))\n"
                    "      + np.sum(stats.norm.logpdf(y[None, None, :], T[..., None], 1 / np.sqrt(R[..., None])), axis=2))\n"
                    "w = np.exp(lp - lp.max())\n"
                    "media_malla = np.sum(w * T) / w.sum()\n"
                    "ee = m[:, 0].std() / np.sqrt(m.shape[0]) * 3\n"
                    "assert abs(m[:, 0].mean() - media_malla) < 4 * ee\n"
                ),
            },
            {
                "name": "cadena que se mueve y varianza positiva",
                "code": (
                    "import numpy as np\n"
                    "m = gibbs_normal([1.0, 2.0, 3.0, 4.0], 0.0, 100.0, 1.0, 1.0, 500, 2)\n"
                    "assert m.shape == (500, 2) and np.all(m[:, 1] > 0) and np.unique(m[:, 0]).size > 400\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-bayesiana-contraccion-jerarquica",
        "title": "Contracción con hiperparámetros estimados",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "medium",
        "topic": "bayesiana",
        "prompt": (
            "Varios grupos tienen promedios ȳⱼ con tamaños nⱼ y una varianza σ² conocida\n"
            "dentro de los grupos. Un enfoque de **Bayes empírico** estima los\n"
            "hiperparámetros con los propios datos:\n"
            "\n"
            "    μ̂ = promedio simple de los ȳⱼ,\n"
            "    τ̂² = max(0, varianza muestral (ddof=1) de los ȳⱼ − promedio de σ²/nⱼ),\n"
            "\n"
            "y después contrae: θ̂ⱼ = (nⱼȳⱼ/σ² + μ̂/τ̂²)/(nⱼ/σ² + 1/τ̂²). Si τ̂² = 0, todos\n"
            "los θ̂ⱼ son μ̂. Escribe `contraer(ybar, nj, sigma2)` que devuelva la tupla\n"
            "`(theta, mu, tau2)` con el array de medias contraídas.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def contraer(ybar, nj, sigma2):\n"
            "    ybar, nj = np.asarray(ybar, float), np.asarray(nj, float)\n"
            "    mu = ybar.mean()\n"
            "    tau2 = ybar.var(ddof=1)\n"
            "    # TODO: restar el ruido de muestreo, truncar en 0 y contraer\n"
            "    return ybar, mu, tau2\n"
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def contraer(ybar, nj, sigma2):\n"
            "    ybar, nj = np.asarray(ybar, float), np.asarray(nj, float)\n"
            "    mu = ybar.mean()\n"
            "    tau2 = max(0.0, ybar.var(ddof=1) - np.mean(sigma2 / nj))\n"
            "    if tau2 == 0:\n"
            "        return np.full(ybar.size, mu), mu, 0.0\n"
            "    theta = (nj * ybar / sigma2 + mu / tau2) / (nj / sigma2 + 1 / tau2)\n"
            "    return theta, mu, tau2\n"
        ),
        "hidden_tests": [
            {
                "name": "valores",
                "code": (
                    "import numpy as np\n"
                    "yb = np.array([62.0, 48.0, 55.0, 71.0, 50.0])\n"
                    "nj = np.array([40, 3, 25, 4, 60])\n"
                    "th, mu, t2 = contraer(yb, nj, 100.0)\n"
                    "t2e = np.var(yb, ddof=1) - np.mean(100 / nj)\n"
                    "assert abs(mu - 57.2) < 1e-12 and abs(t2 - t2e) < 1e-10\n"
                    "w = (nj / 100) / (nj / 100 + 1 / t2e)\n"
                    "assert np.allclose(th, w * yb + (1 - w) * 57.2)\n"
                ),
            },
            {
                "name": "sin variación entre grupos",
                "code": (
                    "import numpy as np\n"
                    "th, mu, t2 = contraer([10.0, 11.0, 9.0], [2, 2, 2], 50.0)\n"
                    "assert t2 == 0.0 and np.allclose(th, 10.0)\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-bayesiana-bic-regresion",
        "title": "Log-verosimilitud, AIC y BIC de una regresión",
        "source_path": "estadistica/curso4_bayesiana/retos_curso4.py",
        "difficulty": "medium",
        "topic": "bayesiana",
        "prompt": (
            "En la regresión normal y = Xβ + ε, el máximo de la log-verosimilitud se\n"
            "alcanza en β̂ de mínimos cuadrados y σ̂² = SSR/n (no SSR/(n − p)), y vale\n"
            "\n"
            "    ℓ̂ = −(n/2)·(log(2π σ̂²) + 1).\n"
            "\n"
            "Escribe `criterios_regresion(X, y)` que devuelva el diccionario\n"
            '`{"llf": ℓ̂, "aic": ..., "bic": ...}` contando k = p + 1 parámetros (los p\n'
            "coeficientes y σ²). Ojo: `statsmodels` usa k = p, así que sus AIC y BIC son\n"
            "2 y log n menores que los tuyos.\n"
        ),
        "starter_code": (
            "import numpy as np\n"
            "\n"
            "def criterios_regresion(X, y):\n"
            "    X, y = np.asarray(X, float), np.asarray(y, float)\n"
            "    n, p = X.shape\n"
            "    b = np.linalg.lstsq(X, y, rcond=None)[0]\n"
            "    s2 = np.sum((y - X @ b) ** 2) / (n - p)     # TODO: ¿es el estimador de máxima verosimilitud?\n"
            "    llf = -n / 2 * (np.log(2 * np.pi * s2) + 1)\n"
            '    return {"llf": llf}\n'
        ),
        "reference_solution": (
            "import numpy as np\n"
            "\n"
            "def criterios_regresion(X, y):\n"
            "    X, y = np.asarray(X, float), np.asarray(y, float)\n"
            "    n, p = X.shape\n"
            "    b = np.linalg.lstsq(X, y, rcond=None)[0]\n"
            "    s2 = np.sum((y - X @ b) ** 2) / n\n"
            "    llf = -n / 2 * (np.log(2 * np.pi * s2) + 1)\n"
            "    k = p + 1\n"
            '    return {"llf": llf, "aic": -2 * llf + 2 * k, "bic": -2 * llf + k * np.log(n)}\n'
        ),
        "hidden_tests": [
            {
                "name": "coincide con statsmodels",
                "code": (
                    "import numpy as np\n"
                    "import statsmodels.api as sm\n"
                    "rng = np.random.default_rng(4)\n"
                    "x = rng.uniform(0, 5, 40)\n"
                    "y = 2 + 0.7 * x + rng.normal(0, 1, 40)\n"
                    "X = sm.add_constant(x)\n"
                    "r = sm.OLS(y, X).fit()\n"
                    "c = criterios_regresion(X, y)\n"
                    'assert abs(c["llf"] - r.llf) < 1e-9\n'
                    'assert abs(c["aic"] - (r.aic + 2)) < 1e-9 and abs(c["bic"] - (r.bic + np.log(40))) < 1e-9\n'
                ),
            },
        ],
    },
]


async def seed_estadistica_retos(db: AsyncSession) -> int:
    """Sincroniza los retos de estadistica (idempotente por slug)."""
    nuevos = 0
    for retos, source in (
        (ESTADISTICA_RETOS, ESTADISTICA_SOURCE),
        (PROBABILIDAD_RETOS, PROBABILIDAD_SOURCE),
        (INFERENCIA_RETOS, INFERENCIA_SOURCE),
        (BAYESIANA_RETOS, BAYESIANA_SOURCE),
    ):
        nuevos += await sincronizar_retos(db, retos, source)
    return nuevos
