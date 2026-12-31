"""
Retos de la ruta Estadistica con Python: 8 del curso 1, estadistica descriptiva
(tarea E1), y 8 del curso 2, probabilidad (tarea E2).

Como los curados, se completan pasando sus tests ocultos en el editor, y la
`reference_solution` no sale nunca por la API.
"""

# flake8: noqa: E501 -- contenido curado: enunciados largos en español.

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.logica_retos import sincronizar_retos

ESTADISTICA_SOURCE = "pycode-estadistica-descriptiva"
PROBABILIDAD_SOURCE = "pycode-probabilidad"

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


async def seed_estadistica_retos(db: AsyncSession) -> int:
    """Sincroniza los retos de estadistica (idempotente por slug)."""
    nuevos = await sincronizar_retos(db, ESTADISTICA_RETOS, ESTADISTICA_SOURCE)
    return nuevos + await sincronizar_retos(db, PROBABILIDAD_RETOS, PROBABILIDAD_SOURCE)
