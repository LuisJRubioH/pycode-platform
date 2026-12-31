"""
Retos de logica (tarea RL1): 38 retos originales que cubren temas que no habia
en el banco (teoria de numeros, codificaciones, matrices, fechas, simulaciones).
Algunos temas se inspiran en retosdeprogramacion.com de MoureDev; enunciados,
datos, pruebas y soluciones son propios.

Como los curados, se completan pasando sus tests ocultos en el editor, y la
`reference_solution` no sale nunca por la API.
"""

# flake8: noqa: E501 -- contenido curado: enunciados largos en español.

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import CodingChallenge

LOGICA_SOURCE = "pycode-retos-logica"

# Cada entrada lleva los campos de `coding_challenges` menos `source`.
LOGICA_RETOS: list[dict] = [
    {
        "slug": "pycode-retos-logica-numero-armstrong",
        "title": "Números de Armstrong",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "numeros",
        "prompt": (
            "Un entero `n ≥ 0` con `k` dígitos es **de Armstrong** (o narcisista) si es igual a\n"
            "la suma de sus dígitos elevados a la potencia `k`. Por ejemplo, 153 tiene 3\n"
            "dígitos y 1³ + 5³ + 3³ = 1 + 125 + 27 = 153.\n"
            "\n"
            "Escribe `is_armstrong(n)` que devuelva `True` si `n` es de Armstrong y `False` si\n"
            "no. Saca los dígitos con `//` y `%`, sin convertir el número a texto. Todo número\n"
            "de un dígito es de Armstrong (d¹ = d). Si `n` es negativo o no es entero, lanza\n"
            "`ValueError`.\n"
            "\n"
            "Ejemplos: `is_armstrong(153)` → `True`, `is_armstrong(154)` → `False`.\n"
        ),
        "starter_code": (
            "def is_armstrong(n):\n"
            "    # TODO: cuenta los dígitos de n y suma cada dígito elevado a esa cantidad\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def is_armstrong(n):\n"
            "    if not isinstance(n, int) or isinstance(n, bool) or n < 0:\n"
            '        raise ValueError("n debe ser un entero no negativo")\n'
            "    digitos = []\n"
            "    m = n\n"
            "    while True:\n"
            "        digitos.append(m % 10)\n"
            "        m //= 10\n"
            "        if m == 0:\n"
            "            break\n"
            "    k = len(digitos)\n"
            "    return sum(d ** k for d in digitos) == n\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    "assert is_armstrong(153) is True\n"
                    "assert is_armstrong(154) is False\n"
                ),
            },
            {
                "name": "encuentra todos los de Armstrong menores que 10 000",
                "code": (
                    "_ref_encontrados = [n for n in range(10000) if is_armstrong(n)]\n"
                    "_ref_esperados = [n for n in range(10000) if sum(int(d) ** len(str(n)) for d in str(n)) == n]\n"
                    "assert _ref_encontrados == _ref_esperados, _ref_encontrados\n"
                ),
            },
            {
                "name": "los de un dígito son de Armstrong y 10 no",
                "code": (
                    "assert all(is_armstrong(d) for d in range(10))\n"
                    "assert is_armstrong(10) is False\n"
                ),
            },
            {
                "name": "valida el argumento",
                "code": (
                    "for f in [lambda: is_armstrong(-153), lambda: is_armstrong(15.3)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-mcd-mcm-euclides",
        "title": "MCD y mcm con el algoritmo de Euclides",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "numeros",
        "prompt": (
            "Escribe `gcd_lcm(a, b)` que reciba dos enteros positivos y devuelva la tupla\n"
            "`(mcd, mcm)`: su máximo común divisor y su mínimo común múltiplo.\n"
            "\n"
            "Calcula el MCD con el **algoritmo de Euclides**: mientras `b ≠ 0`, reemplaza\n"
            "`(a, b)` por `(b, a % b)`; al final, `a` es el MCD. Luego usa que\n"
            "`mcd(a, b) · mcm(a, b) = a · b` para enteros positivos. No uses `math.gcd` ni\n"
            "`math.lcm`. Si algún argumento no es un entero positivo, lanza `ValueError`.\n"
            "\n"
            "Ejemplo: `gcd_lcm(12, 18)` → `(6, 36)`.\n"
        ),
        "starter_code": (
            "def gcd_lcm(a, b):\n"
            "    # TODO: aplica Euclides para el MCD y luego despeja el mcm\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def gcd_lcm(a, b):\n"
            "    for x in (a, b):\n"
            "        if not isinstance(x, int) or isinstance(x, bool) or x <= 0:\n"
            '            raise ValueError("a y b deben ser enteros positivos")\n'
            "    x, y = a, b\n"
            "    while y != 0:\n"
            "        x, y = y, x % y\n"
            "    return x, a * b // x\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert gcd_lcm(12, 18) == (6, 36)\n",
            },
            {
                "name": "coincide con math.gcd y math.lcm",
                "code": (
                    "import math, random\n"
                    "random.seed(1)\n"
                    "for _ in range(500):\n"
                    "    a, b = random.randint(1, 10**6), random.randint(1, 10**6)\n"
                    "    assert gcd_lcm(a, b) == (math.gcd(a, b), math.lcm(a, b)), (a, b)\n"
                ),
            },
            {
                "name": "casos borde: iguales, coprimos y uno divide al otro",
                "code": (
                    "assert gcd_lcm(7, 7) == (7, 7)\n"
                    "assert gcd_lcm(8, 15) == (1, 120)\n"
                    "assert gcd_lcm(6, 42) == (6, 42)\n"
                    "assert gcd_lcm(1, 1) == (1, 1)\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    "for f in [lambda: gcd_lcm(0, 5), lambda: gcd_lcm(4, -2), lambda: gcd_lcm(2.0, 4)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-criba-eratostenes",
        "title": "La criba de Eratóstenes",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "numeros",
        "prompt": (
            "Escribe `primes_up_to(n)` que devuelva la lista, en orden creciente, de todos los\n"
            "primos `p ≤ n`. Si `n < 2`, devuelve `[]`.\n"
            "\n"
            "Usa la **criba de Eratóstenes**: una lista de booleanos de tamaño `n + 1`, todos\n"
            "`True` salvo 0 y 1; para cada `i` desde 2 mientras `i * i ≤ n`, si `i` sigue\n"
            "marcado, desmarca sus múltiplos desde `i * i`. Basta llegar a `√n` porque todo\n"
            "compuesto `m ≤ n` tiene un factor primo `≤ √m`.\n"
            "\n"
            "Ejemplo: `primes_up_to(30)` → `[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]`.\n"
        ),
        "starter_code": (
            "def primes_up_to(n):\n"
            "    # TODO: marca los compuestos en una lista de booleanos\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def primes_up_to(n):\n"
            "    if n < 2:\n"
            "        return []\n"
            "    es_primo = [True] * (n + 1)\n"
            "    es_primo[0] = es_primo[1] = False\n"
            "    i = 2\n"
            "    while i * i <= n:\n"
            "        if es_primo[i]:\n"
            "            for j in range(i * i, n + 1, i):\n"
            "                es_primo[j] = False\n"
            "        i += 1\n"
            "    return [k for k, v in enumerate(es_primo) if v]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert primes_up_to(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]\n",
            },
            {
                "name": "coincide con división por tentativa hasta 2000",
                "code": (
                    "def _ref_es_primo(m):\n"
                    "    return m >= 2 and all(m % d for d in range(2, int(m ** 0.5) + 1))\n"
                    "assert primes_up_to(2000) == [m for m in range(2001) if _ref_es_primo(m)]\n"
                ),
            },
            {
                "name": "hay 9592 primos menores que 100 000",
                "code": "assert len(primes_up_to(10**5)) == 9592\n",
            },
            {
                "name": "casos borde",
                "code": (
                    "assert primes_up_to(1) == []\n"
                    "assert primes_up_to(0) == []\n"
                    "assert primes_up_to(-5) == []\n"
                    "assert primes_up_to(2) == [2]\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-primos-gemelos",
        "title": "Primos gemelos",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "numeros",
        "prompt": (
            "Dos primos son **gemelos** si se diferencian en 2, como 11 y 13. Escribe\n"
            "`twin_primes(n)` que devuelva la lista de tuplas `(p, p + 2)` con `p` y `p + 2`\n"
            "primos y `p + 2 ≤ n`, ordenadas por `p`.\n"
            "\n"
            "Reutiliza una criba (puedes escribir tu propia `primes_up_to` dentro del reto) en\n"
            "lugar de probar cada número por separado.\n"
            "\n"
            "Ejemplo: `twin_primes(20)` → `[(3, 5), (5, 7), (11, 13), (17, 19)]`.\n"
        ),
        "starter_code": (
            "def twin_primes(n):\n"
            "    # TODO: obtén los primos hasta n y busca los que se diferencian en 2\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def twin_primes(n):\n"
            "    if n < 5:\n"
            "        return []\n"
            "    es_primo = [True] * (n + 1)\n"
            "    es_primo[0] = es_primo[1] = False\n"
            "    i = 2\n"
            "    while i * i <= n:\n"
            "        if es_primo[i]:\n"
            "            for j in range(i * i, n + 1, i):\n"
            "                es_primo[j] = False\n"
            "        i += 1\n"
            "    return [(p, p + 2) for p in range(2, n - 1) if es_primo[p] and es_primo[p + 2]]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert twin_primes(20) == [(3, 5), (5, 7), (11, 13), (17, 19)]\n",
            },
            {
                "name": "coincide con fuerza bruta hasta 3000",
                "code": (
                    "def _ref_es_primo(m):\n"
                    "    return m >= 2 and all(m % d for d in range(2, int(m ** 0.5) + 1))\n"
                    "_ref_esperado = [(p, p + 2) for p in range(2, 2999) if _ref_es_primo(p) and _ref_es_primo(p + 2)]\n"
                    "assert twin_primes(3000) == _ref_esperado\n"
                ),
            },
            {
                "name": "p + 2 debe quedar dentro del límite",
                "code": (
                    "assert twin_primes(12) == [(3, 5), (5, 7)]\n"
                    "assert twin_primes(13) == [(3, 5), (5, 7), (11, 13)]\n"
                ),
            },
            {
                "name": "casos borde",
                "code": (
                    "assert twin_primes(4) == []\n"
                    "assert twin_primes(5) == [(3, 5)]\n"
                    "assert twin_primes(0) == []\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-cambio-de-base",
        "title": "Cambio de base de 2 a 16",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "numeros",
        "prompt": (
            "Escribe dos funciones con los dígitos `0123456789ABCDEF`:\n"
            "\n"
            "- `to_base(n, b)`: el entero `n ≥ 0` escrito en base `b` (2 ≤ `b` ≤ 16), en\n"
            "  mayúsculas. Usa **divisiones sucesivas**: los restos de dividir entre `b`, leídos\n"
            '  al revés. `to_base(0, b)` es `"0"`.\n'
            "- `from_base(s, b)`: el entero que representa el texto `s` en base `b`. Acepta\n"
            "  mayúsculas y minúsculas. Usa el **esquema de Horner**: `valor = valor * b + dígito`.\n"
            "\n"
            "No uses `bin`, `oct`, `hex`, `format` ni `int(s, b)`. Lanza `ValueError` si la base\n"
            "no está entre 2 y 16, si `n` es negativo, si `s` está vacío o si un dígito no vale\n"
            "en esa base.\n"
            "\n"
            'Ejemplos: `to_base(255, 16)` → `"FF"`, `to_base(10, 2)` → `"1010"`,\n'
            '`from_base("ff", 16)` → `255`.\n'
        ),
        "starter_code": (
            'DIGITOS = "0123456789ABCDEF"\n'
            "\n"
            "\n"
            "def to_base(n, b):\n"
            "    # TODO: divisiones sucesivas entre b\n"
            "    pass\n"
            "\n"
            "\n"
            "def from_base(s, b):\n"
            "    # TODO: esquema de Horner\n"
            "    pass\n"
        ),
        "reference_solution": (
            'DIGITOS = "0123456789ABCDEF"\n'
            "\n"
            "\n"
            "def _validar_base(b):\n"
            "    if not isinstance(b, int) or isinstance(b, bool) or not 2 <= b <= 16:\n"
            '        raise ValueError("la base debe estar entre 2 y 16")\n'
            "\n"
            "\n"
            "def to_base(n, b):\n"
            "    _validar_base(b)\n"
            "    if not isinstance(n, int) or isinstance(n, bool) or n < 0:\n"
            '        raise ValueError("n debe ser un entero no negativo")\n'
            "    if n == 0:\n"
            '        return "0"\n'
            "    restos = []\n"
            "    while n > 0:\n"
            "        n, r = divmod(n, b)\n"
            "        restos.append(DIGITOS[r])\n"
            '    return "".join(reversed(restos))\n'
            "\n"
            "\n"
            "def from_base(s, b):\n"
            "    _validar_base(b)\n"
            "    if not s:\n"
            '        raise ValueError("el texto no puede estar vacío")\n'
            "    valor = 0\n"
            "    for c in s.upper():\n"
            "        d = DIGITOS.find(c)\n"
            "        if d < 0 or d >= b:\n"
            '            raise ValueError(f"el dígito {c!r} no vale en base {b}")\n'
            "        valor = valor * b + d\n"
            "    return valor\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    'assert to_base(255, 16) == "FF"\n'
                    'assert to_base(10, 2) == "1010"\n'
                    'assert from_base("ff", 16) == 255\n'
                ),
            },
            {
                "name": "coincide con format en bases 2, 8 y 16",
                "code": (
                    "for n in list(range(300)) + [2**40 + 12345, 10**18]:\n"
                    '    assert to_base(n, 2) == format(n, "b"), n\n'
                    '    assert to_base(n, 8) == format(n, "o"), n\n'
                    '    assert to_base(n, 16) == format(n, "X"), n\n'
                ),
            },
            {
                "name": "ida y vuelta en todas las bases y contra int(s, b)",
                "code": (
                    "import random\n"
                    "random.seed(7)\n"
                    "for b in range(2, 17):\n"
                    "    for _ in range(40):\n"
                    "        n = random.randint(0, 10**12)\n"
                    "        s = to_base(n, b)\n"
                    "        assert from_base(s, b) == n == int(s, b), (n, b)\n"
                    "        assert from_base(s.lower(), b) == n\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    'for f in [lambda: to_base(5, 1), lambda: to_base(5, 17), lambda: to_base(-1, 2), lambda: from_base("12", 2), lambda: from_base("", 10), lambda: from_base("G", 16)]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-columna-de-excel",
        "title": "Columnas de una hoja de cálculo",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "numeros",
        "prompt": (
            "En una hoja de cálculo las columnas se llaman A, B, …, Z, AA, AB, …, AZ, BA, …,\n"
            "ZZ, AAA, … Es una base 26 **sin cero**: A vale 1 y Z vale 26, así que\n"
            "`AA = 1·26 + 1 = 27` y `ZZ = 26·26 + 26 = 702`.\n"
            "\n"
            "Escribe:\n"
            "\n"
            "- `excel_column(n)`: el nombre de la columna número `n ≥ 1`.\n"
            "- `column_number(s)`: el número de la columna `s` (solo letras A–Z, mayúsculas o\n"
            "  minúsculas).\n"
            "\n"
            "Pista para `excel_column`: como no hay cero, en cada paso resta 1 antes de\n"
            "dividir: `n - 1 = 26·q + r`, la letra es la de `r` (0 → A) y sigue con `q`.\n"
            "\n"
            "Lanza `ValueError` si `n < 1`, si `s` está vacío o si tiene algo que no sea una\n"
            "letra A–Z.\n"
            "\n"
            'Ejemplos: `excel_column(28)` → `"AB"`, `column_number("AZ")` → `52`.\n'
        ),
        "starter_code": (
            "def excel_column(n):\n"
            "    # TODO\n"
            "    pass\n"
            "\n"
            "\n"
            "def column_number(s):\n"
            "    # TODO\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def excel_column(n):\n"
            "    if not isinstance(n, int) or isinstance(n, bool) or n < 1:\n"
            '        raise ValueError("n debe ser un entero mayor o igual que 1")\n'
            "    letras = []\n"
            "    while n > 0:\n"
            "        n, r = divmod(n - 1, 26)\n"
            '        letras.append(chr(ord("A") + r))\n'
            '    return "".join(reversed(letras))\n'
            "\n"
            "\n"
            "def column_number(s):\n"
            "    if not s:\n"
            '        raise ValueError("el nombre no puede estar vacío")\n'
            "    valor = 0\n"
            "    for c in s.upper():\n"
            '        if not "A" <= c <= "Z":\n'
            '            raise ValueError(f"{c!r} no es una letra de A a Z")\n'
            '        valor = valor * 26 + (ord(c) - ord("A") + 1)\n'
            "    return valor\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    'assert excel_column(28) == "AB"\n'
                    'assert column_number("AZ") == 52\n'
                ),
            },
            {
                "name": "los cambios de longitud",
                "code": (
                    '_ref_pares = {1: "A", 26: "Z", 27: "AA", 52: "AZ", 53: "BA", 702: "ZZ", 703: "AAA", 18278: "ZZZ", 18279: "AAAA"}\n'
                    "for n, s in _ref_pares.items():\n"
                    "    assert excel_column(n) == s, (n, excel_column(n))\n"
                    "    assert column_number(s) == n, s\n"
                ),
            },
            {
                "name": "ida y vuelta y orden de las columnas",
                "code": (
                    '_ref_anterior = ""\n'
                    "for n in range(1, 20000):\n"
                    "    s = excel_column(n)\n"
                    "    assert column_number(s) == n\n"
                    "    assert (len(s), s) > (len(_ref_anterior), _ref_anterior)\n"
                    "    _ref_anterior = s\n"
                    'assert column_number("xfd") == 16384\n'
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    'for f in [lambda: excel_column(0), lambda: excel_column(-3), lambda: column_number(""), lambda: column_number("A1"), lambda: column_number("Ñ")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-fila-triangulo-pascal",
        "title": "Una fila del triángulo de Pascal",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "numeros",
        "prompt": (
            "La fila `n` del triángulo de Pascal tiene los coeficientes binomiales\n"
            "`C(n, 0), C(n, 1), …, C(n, n)`. Escribe `pascal_row(n)` que la devuelva como\n"
            "lista de enteros, **sin factoriales y sin construir las filas anteriores**, con la\n"
            "relación\n"
            "\n"
            "`C(n, k) = C(n, k − 1) · (n − k + 1) / k`,  con `C(n, 0) = 1`.\n"
            "\n"
            "Multiplica primero y divide después con `//`: el producto\n"
            "`C(n, k − 1) · (n − k + 1)` siempre es múltiplo de `k`, así que el resultado es\n"
            "exacto. Si `n` es negativo o no es entero, lanza `ValueError`.\n"
            "\n"
            "Ejemplo: `pascal_row(4)` → `[1, 4, 6, 4, 1]`.\n"
        ),
        "starter_code": (
            "def pascal_row(n):\n"
            "    # TODO: empieza en 1 y aplica la relación para k = 1, …, n\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def pascal_row(n):\n"
            "    if not isinstance(n, int) or isinstance(n, bool) or n < 0:\n"
            '        raise ValueError("n debe ser un entero no negativo")\n'
            "    fila = [1]\n"
            "    for k in range(1, n + 1):\n"
            "        fila.append(fila[-1] * (n - k + 1) // k)\n"
            "    return fila\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "assert pascal_row(4) == [1, 4, 6, 4, 1]\n"
                    "assert pascal_row(0) == [1]\n"
                ),
            },
            {
                "name": "coincide con math.comb, también en filas grandes",
                "code": (
                    "import math\n"
                    "for n in list(range(40)) + [100, 500]:\n"
                    "    assert pascal_row(n) == [math.comb(n, k) for k in range(n + 1)], n\n"
                ),
            },
            {
                "name": "la fila n suma 2 elevado a n y es simétrica",
                "code": (
                    "for n in range(60):\n"
                    "    f = pascal_row(n)\n"
                    "    assert sum(f) == 2 ** n and f == f[::-1], n\n"
                    "    assert all(isinstance(x, int) for x in f)\n"
                ),
            },
            {
                "name": "valida el argumento",
                "code": (
                    "for f in [lambda: pascal_row(-1), lambda: pascal_row(3.0)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-triples-pitagoricos-primitivos",
        "title": "Triples pitagóricos primitivos",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "numeros",
        "prompt": (
            "Un **triple pitagórico** es una terna de enteros positivos `(a, b, c)` con\n"
            "`a² + b² = c²`; es **primitivo** si `mcd(a, b, c) = 1`. La **fórmula de Euclides**\n"
            "los genera todos: para enteros `m > n > 0` coprimos y de distinta paridad,\n"
            "\n"
            "`a = m² − n²`,  `b = 2mn`,  `c = m² + n²`\n"
            "\n"
            "da un triple primitivo, y cada triple primitivo sale exactamente de un par\n"
            "`(m, n)` (con `a` y `b` posiblemente intercambiados).\n"
            "\n"
            "Escribe `primitive_triples(limit)` que devuelva todos los triples primitivos con\n"
            "`c ≤ limit`, cada uno como `(a, b, c)` con `a < b`, ordenados por `c` y, a igual\n"
            "`c`, por `a`. Usa la fórmula, no una búsqueda en tres bucles. Como `c > m²`, basta\n"
            "con `m² < limit`.\n"
            "\n"
            "Ejemplo: `primitive_triples(30)` →\n"
            "`[(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)]`.\n"
        ),
        "starter_code": (
            "def primitive_triples(limit):\n"
            "    # TODO: recorre los pares (m, n) válidos y aplica la fórmula de Euclides\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def primitive_triples(limit):\n"
            "    def mcd(x, y):\n"
            "        while y:\n"
            "            x, y = y, x % y\n"
            "        return x\n"
            "    triples = []\n"
            "    m = 2\n"
            "    while m * m < limit:\n"
            "        for n in range(1, m):\n"
            "            if (m - n) % 2 == 1 and mcd(m, n) == 1:\n"
            "                c = m * m + n * n\n"
            "                if c <= limit:\n"
            "                    a, b = m * m - n * n, 2 * m * n\n"
            "                    triples.append((min(a, b), max(a, b), c))\n"
            "        m += 1\n"
            "    triples.sort(key=lambda t: (t[2], t[0]))\n"
            "    return triples\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert primitive_triples(30) == [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)]\n",
            },
            {
                "name": "coincide con una búsqueda exhaustiva hasta c = 300",
                "code": (
                    "import math\n"
                    "_ref_esperado = []\n"
                    "for c in range(1, 301):\n"
                    "    for a in range(1, c):\n"
                    "        b2 = c * c - a * a\n"
                    "        b = math.isqrt(b2)\n"
                    "        if a < b and b * b == b2 and math.gcd(math.gcd(a, b), c) == 1:\n"
                    "            _ref_esperado.append((a, b, c))\n"
                    "assert primitive_triples(300) == _ref_esperado\n"
                ),
            },
            {
                "name": "cada triple es pitagórico y primitivo",
                "code": (
                    "import math\n"
                    "for a, b, c in primitive_triples(5000):\n"
                    "    assert a < b < c and a * a + b * b == c * c and math.gcd(a, b) == 1\n"
                ),
            },
            {
                "name": "casos borde",
                "code": (
                    "assert primitive_triples(4) == []\n"
                    "assert primitive_triples(5) == [(3, 4, 5)]\n"
                    "assert primitive_triples(0) == []\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-codigo-morse",
        "title": "Código Morse de ida y vuelta",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "cadenas",
        "prompt": (
            "El código inicial trae el diccionario `MORSE` del código Morse internacional para\n"
            "las letras A–Z y los dígitos 0–9. Escribe:\n"
            "\n"
            "- `morse_encode(text)`: separa las palabras de `text` por espacios (uno o más) y\n"
            '  devuelve cada letra en Morse, con **un espacio entre letras** y `" / "` entre\n'
            "  palabras. No distingue mayúsculas de minúsculas. Si hay un carácter que no está\n"
            "  en la tabla (por ejemplo `Ñ`, una tilde o un signo), lanza `ValueError`.\n"
            "- `morse_decode(code)`: lo inverso; devuelve el texto en mayúsculas con un espacio\n"
            "  entre palabras. Construye el diccionario inverso a partir de `MORSE`. Si un\n"
            "  símbolo no existe, lanza `ValueError`.\n"
            "\n"
            'Ejemplos: `morse_encode("sos")` → `"... --- ..."`,\n'
            '`morse_decode(".... --- .-.. .- / -- ..- -. -.. ---")` → `"HOLA MUNDO"`.\n'
        ),
        "starter_code": (
            "MORSE = {\n"
            '    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",\n'
            '    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",\n'
            '    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",\n'
            '    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",\n'
            '    "Y": "-.--", "Z": "--..",\n'
            '    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",\n'
            '    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",\n'
            "}\n"
            "\n"
            "\n"
            "def morse_encode(text):\n"
            "    # TODO\n"
            "    pass\n"
            "\n"
            "\n"
            "def morse_decode(code):\n"
            "    # TODO: invierte el diccionario MORSE\n"
            "    pass\n"
        ),
        "reference_solution": (
            "MORSE = {\n"
            '    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",\n'
            '    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",\n'
            '    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",\n'
            '    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",\n'
            '    "Y": "-.--", "Z": "--..",\n'
            '    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",\n'
            '    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",\n'
            "}\n"
            "\n"
            "INVERSO = {v: k for k, v in MORSE.items()}\n"
            "\n"
            "\n"
            "def morse_encode(text):\n"
            "    palabras = []\n"
            "    for palabra in text.upper().split():\n"
            "        simbolos = []\n"
            "        for c in palabra:\n"
            "            if c not in MORSE:\n"
            '                raise ValueError(f"{c!r} no está en la tabla Morse")\n'
            "            simbolos.append(MORSE[c])\n"
            '        palabras.append(" ".join(simbolos))\n'
            '    return " / ".join(palabras)\n'
            "\n"
            "\n"
            "def morse_decode(code):\n"
            "    palabras = []\n"
            '    for palabra in code.split(" / "):\n'
            "        letras = []\n"
            "        for s in palabra.split():\n"
            "            if s not in INVERSO:\n"
            '                raise ValueError(f"{s!r} no es un símbolo Morse de la tabla")\n'
            "            letras.append(INVERSO[s])\n"
            '        palabras.append("".join(letras))\n'
            '    return " ".join(palabras)\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    'assert morse_encode("sos") == "... --- ..."\n'
                    'assert morse_decode(".... --- .-.. .- / -- ..- -. -.. ---") == "HOLA MUNDO"\n'
                ),
            },
            {
                "name": "codifica varias palabras y espacios repetidos",
                "code": 'assert morse_encode("Hola   mundo 2027") == ".... --- .-.. .- / -- ..- -. -.. --- / ..--- ----- ..--- --..."\n',
            },
            {
                "name": "ida y vuelta con todo el alfabeto",
                "code": (
                    't = "THE QUICK BROWN FOX JUMPS OVER 13 LAZY DOGS 0123456789"\n'
                    "assert morse_decode(morse_encode(t)) == t\n"
                    "assert len(set(MORSE.values())) == 36\n"
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    'for f in [lambda: morse_encode("niño"), lambda: morse_encode("hola!"), lambda: morse_decode("...---...")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-teclado-t9",
        "title": "Mensajes del teclado de un celular antiguo",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "cadenas",
        "prompt": (
            "En los celulares antiguos cada tecla tenía varias letras: para escribir una letra\n"
            "se pulsaba la tecla tantas veces como su posición (en la tecla 7, `P` es `7`,\n"
            "`Q` es `77`, `R` es `777` y `S` es `7777`). La tecla `0` era el espacio. El código\n"
            "inicial trae el diccionario `TECLAS`.\n"
            "\n"
            "Escribe `t9_decode(keys)`. `keys` es un texto con grupos separados por `-`; cada\n"
            "grupo repite una sola tecla. Devuelve el mensaje en mayúsculas.\n"
            "\n"
            "Lanza `ValueError` si un grupo está vacío, mezcla teclas distintas, usa una tecla\n"
            "que no está en `TECLAS` o tiene más pulsaciones que letras en esa tecla.\n"
            "\n"
            'Ejemplo: `t9_decode("44-666-555-2")` → `"HOLA"`.\n'
        ),
        "starter_code": (
            'TECLAS = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL",\n'
            '          "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ", "0": " "}\n'
            "\n"
            "\n"
            "def t9_decode(keys):\n"
            "    # TODO: para cada grupo, la tecla dice las letras y la longitud, la posición\n"
            "    pass\n"
        ),
        "reference_solution": (
            'TECLAS = {"2": "ABC", "3": "DEF", "4": "GHI", "5": "JKL",\n'
            '          "6": "MNO", "7": "PQRS", "8": "TUV", "9": "WXYZ", "0": " "}\n'
            "\n"
            "\n"
            "def t9_decode(keys):\n"
            "    mensaje = []\n"
            '    for grupo in keys.split("-"):\n'
            "        if not grupo:\n"
            '            raise ValueError("hay un grupo vacío")\n'
            "        tecla = grupo[0]\n"
            "        if tecla not in TECLAS:\n"
            '            raise ValueError(f"la tecla {tecla!r} no tiene letras")\n'
            "        if grupo != tecla * len(grupo):\n"
            '            raise ValueError(f"el grupo {grupo!r} mezcla teclas")\n'
            "        letras = TECLAS[tecla]\n"
            "        if len(grupo) > len(letras):\n"
            '            raise ValueError(f"demasiadas pulsaciones en {grupo!r}")\n'
            "        mensaje.append(letras[len(grupo) - 1])\n"
            '    return "".join(mensaje)\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert t9_decode("44-666-555-2") == "HOLA"\n',
            },
            {
                "name": "espacios y teclas de cuatro letras",
                "code": (
                    'assert t9_decode("44-666-555-2-0-6-88-66-3-666") == "HOLA MUNDO"\n'
                    'assert t9_decode("7777-9999-7-77-777") == "SZPQR"\n'
                ),
            },
            {
                "name": "todas las letras tienen su código",
                "code": (
                    "for _ref_tecla, _ref_letras in TECLAS.items():\n"
                    "    for i, _ref_letra in enumerate(_ref_letras, start=1):\n"
                    "        assert t9_decode(_ref_tecla * i) == _ref_letra\n"
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    'for f in [lambda: t9_decode("44-"), lambda: t9_decode("45"), lambda: t9_decode("1"), lambda: t9_decode("2222"), lambda: t9_decode("0-00")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-isograma-pangrama-heterograma",
        "title": "Isogramas, pangramas y heterogramas",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "cadenas",
        "prompt": (
            "Escribe `classify_word(s)` que devuelva un diccionario con tres claves booleanas\n"
            "sobre las **letras** de `s`:\n"
            "\n"
            '- `"heterograma"`: ninguna letra se repite.\n'
            '- `"isograma"`: todas las letras que aparecen lo hacen el mismo número de veces\n'
            "  (todo heterograma es isograma, con frecuencia 1).\n"
            '- `"pangrama"`: aparecen las 27 letras del alfabeto español (A–Z y Ñ).\n'
            "\n"
            "Antes de contar: pasa a minúsculas, quita tildes y diéresis (`á` → `a`, `ü` → `u`),\n"
            "conserva la `ñ` como letra propia e ignora todo lo que no sea letra. Si no queda\n"
            "ninguna letra, lanza `ValueError`.\n"
            "\n"
            'Pista: `unicodedata.normalize("NFD", c)[0]` da la letra sin tilde, pero también\n'
            "convierte `ñ` en `n`: trata la `ñ` aparte.\n"
            "\n"
            'Ejemplo: `classify_word("papá")` →\n'
            '`{"heterograma": False, "isograma": True, "pangrama": False}`.\n'
        ),
        "starter_code": (
            "def classify_word(s):\n"
            "    # TODO: normaliza, cuenta las letras y decide cada propiedad\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import unicodedata\n"
            "\n"
            'ALFABETO = set("abcdefghijklmnñopqrstuvwxyz")\n'
            "\n"
            "\n"
            "def classify_word(s):\n"
            "    conteo = {}\n"
            "    for c in s.lower():\n"
            '        if c != "ñ":\n'
            '            c = unicodedata.normalize("NFD", c)[0]\n'
            "        if c in ALFABETO:\n"
            "            conteo[c] = conteo.get(c, 0) + 1\n"
            "    if not conteo:\n"
            '        raise ValueError("el texto no tiene letras")\n'
            "    return {\n"
            '        "heterograma": max(conteo.values()) == 1,\n'
            '        "isograma": len(set(conteo.values())) == 1,\n'
            '        "pangrama": set(conteo) == ALFABETO,\n'
            "    }\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert classify_word("papá") == {"heterograma": False, "isograma": True, "pangrama": False}\n',
            },
            {
                "name": "heterogramas y palabras que no son isogramas",
                "code": (
                    'assert classify_word("Murciélago") == {"heterograma": True, "isograma": True, "pangrama": False}\n'
                    'assert classify_word("casa") == {"heterograma": False, "isograma": False, "pangrama": False}\n'
                    'assert classify_word("año, ano")["isograma"] is False\n'
                ),
            },
            {
                "name": "la ñ cuenta y las tildes no",
                "code": (
                    '_ref_frase = "El veloz murciélago hindú comía feliz cardillo y kiwi. La cigüeña tocaba el saxofón detrás del palenque de paja."\n'
                    'assert classify_word(_ref_frase)["pangrama"] is True\n'
                    'assert classify_word(_ref_frase.replace("ñ", "n"))["pangrama"] is False\n'
                    'assert classify_word("Ññ")["isograma"] is True and classify_word("Ññ")["heterograma"] is False\n'
                ),
            },
            {
                "name": "sin letras lanza ValueError",
                "code": (
                    'for f in [lambda: classify_word("123 ¿?"), lambda: classify_word("")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-cifrado-cesar",
        "title": "Cifrado César",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "cadenas",
        "prompt": (
            "El **cifrado César** desplaza cada letra `k` posiciones en el alfabeto inglés de 26\n"
            "letras, dando la vuelta al final: con `k = 3`, `A → D`, `X → A`.\n"
            "\n"
            "Escribe `caesar(text, k)` que cifre `text`: desplaza las letras `A–Z` y `a–z`\n"
            "conservando mayúsculas y minúsculas, y deja igual todo lo demás (espacios, signos,\n"
            "dígitos, `ñ` y letras con tilde). `k` es cualquier entero, también negativo o mayor\n"
            "que 26: usa aritmética modular, `(posición + k) % 26`. Con `-k` se descifra.\n"
            "\n"
            'Ejemplo: `caesar("Hola, Mundo", 3)` → `"Krod, Pxqgr"`.\n'
        ),
        "starter_code": ("def caesar(text, k):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def caesar(text, k):\n"
            "    salida = []\n"
            "    for c in text:\n"
            '        if "a" <= c <= "z":\n'
            '            salida.append(chr((ord(c) - ord("a") + k) % 26 + ord("a")))\n'
            '        elif "A" <= c <= "Z":\n'
            '            salida.append(chr((ord(c) - ord("A") + k) % 26 + ord("A")))\n'
            "        else:\n"
            "            salida.append(c)\n"
            '    return "".join(salida)\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert caesar("Hola, Mundo", 3) == "Krod, Pxqgr"\n',
            },
            {
                "name": "da la vuelta al final del alfabeto",
                "code": (
                    'assert caesar("xyz XYZ", 3) == "abc ABC"\n'
                    'assert caesar("abc", -1) == "zab"\n'
                    'assert caesar("abc", 29) == "def"\n'
                ),
            },
            {
                "name": "descifrar con -k devuelve el texto original",
                "code": (
                    't = "Año 2027: ¡la cigüeña VOLÓ 3 km!"\n'
                    "for k in range(-30, 31):\n"
                    "    assert caesar(caesar(t, k), -k) == t\n"
                ),
            },
            {
                "name": "solo cambian las letras A-Z",
                "code": 'assert caesar("ñ á 9 ?", 5) == "ñ á 9 ?"\n',
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-romper-cesar",
        "title": "Romper el cifrado César por frecuencias",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "cadenas",
        "prompt": (
            "Recibes un texto en español cifrado con César (alfabeto A–Z, ver el reto\n"
            "«Cifrado César») y no sabes `k`. Escribe `crack_caesar(text)` que devuelva el\n"
            "desplazamiento `k` entre 0 y 25 con que se cifró.\n"
            "\n"
            "Método: para cada `k`, descifra con `-k` y calcula la **puntuación**\n"
            "\n"
            "`puntuación(k) = Σ cuenta(L) · FRECUENCIAS[L]`,\n"
            "\n"
            "sumando sobre las 26 letras `L`, donde `cuenta(L)` es cuántas veces aparece `L`\n"
            "(sin distinguir mayúsculas) en el texto descifrado. Devuelve el `k` de mayor\n"
            "puntuación; si hay empate, el menor `k`. Las letras comunes del español (E, A, O,\n"
            "S…) pesan más, así que el `k` correcto suele ganar en textos de unas pocas\n"
            "oraciones. Si el texto no tiene letras A–Z, lanza `ValueError`.\n"
            "\n"
            "El código inicial trae `FRECUENCIAS` y una función `caesar` lista.\n"
            "\n"
            'Ejemplo: `crack_caesar(caesar("el que lee mucho y anda mucho, ve mucho y sabe mucho", 7))` → `7`.\n'
        ),
        "starter_code": (
            "# Frecuencias aproximadas (en %) de las letras en textos en español que usa\n"
            "# este reto. K y W se ponen en 0.01 para no anular ninguna letra.\n"
            "FRECUENCIAS = {\n"
            '    "E": 13.7, "A": 12.5, "O": 8.7, "S": 8.0, "R": 6.9, "N": 6.7, "I": 6.3,\n'
            '    "D": 5.9, "L": 5.0, "C": 4.7, "T": 4.6, "U": 3.9, "M": 3.2, "P": 2.5,\n'
            '    "B": 1.4, "G": 1.0, "V": 0.9, "Y": 0.9, "Q": 0.9, "H": 0.7, "F": 0.7,\n'
            '    "Z": 0.5, "J": 0.4, "X": 0.2, "K": 0.01, "W": 0.01,\n'
            "}\n"
            "\n"
            "def caesar(text, k):\n"
            "    salida = []\n"
            "    for c in text:\n"
            '        if "a" <= c <= "z":\n'
            '            salida.append(chr((ord(c) - ord("a") + k) % 26 + ord("a")))\n'
            '        elif "A" <= c <= "Z":\n'
            '            salida.append(chr((ord(c) - ord("A") + k) % 26 + ord("A")))\n'
            "        else:\n"
            "            salida.append(c)\n"
            '    return "".join(salida)\n'
            "\n"
            "\n"
            "def crack_caesar(text):\n"
            "    # TODO: prueba los 26 desplazamientos y quédate con el de mayor puntuación\n"
            "    pass\n"
        ),
        "reference_solution": (
            "# Frecuencias aproximadas (en %) de las letras en textos en español que usa\n"
            "# este reto. K y W se ponen en 0.01 para no anular ninguna letra.\n"
            "FRECUENCIAS = {\n"
            '    "E": 13.7, "A": 12.5, "O": 8.7, "S": 8.0, "R": 6.9, "N": 6.7, "I": 6.3,\n'
            '    "D": 5.9, "L": 5.0, "C": 4.7, "T": 4.6, "U": 3.9, "M": 3.2, "P": 2.5,\n'
            '    "B": 1.4, "G": 1.0, "V": 0.9, "Y": 0.9, "Q": 0.9, "H": 0.7, "F": 0.7,\n'
            '    "Z": 0.5, "J": 0.4, "X": 0.2, "K": 0.01, "W": 0.01,\n'
            "}\n"
            "\n"
            "def caesar(text, k):\n"
            "    salida = []\n"
            "    for c in text:\n"
            '        if "a" <= c <= "z":\n'
            '            salida.append(chr((ord(c) - ord("a") + k) % 26 + ord("a")))\n'
            '        elif "A" <= c <= "Z":\n'
            '            salida.append(chr((ord(c) - ord("A") + k) % 26 + ord("A")))\n'
            "        else:\n"
            "            salida.append(c)\n"
            '    return "".join(salida)\n'
            "\n"
            "\n"
            "def crack_caesar(text):\n"
            '    if not any("a" <= c <= "z" for c in text.lower()):\n'
            '        raise ValueError("el texto no tiene letras A-Z")\n'
            "    mejor_k, mejor = None, None\n"
            "    for k in range(26):\n"
            "        claro = caesar(text, -k).upper()\n"
            "        puntos = sum(claro.count(L) * f for L, f in FRECUENCIAS.items())\n"
            "        if mejor is None or puntos > mejor:\n"
            "            mejor_k, mejor = k, puntos\n"
            "    return mejor_k\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert crack_caesar(caesar("el que lee mucho y anda mucho, ve mucho y sabe mucho", 7)) == 7\n',
            },
            {
                "name": "recupera los 26 desplazamientos en un párrafo",
                "code": (
                    't = ("Python es un lenguaje de programación que se usa en ciencia de datos, "\n'
                    '     "en la enseñanza y en la industria. Su sintaxis es clara y sus bibliotecas "\n'
                    '     "permiten analizar datos con pocas líneas de código.")\n'
                    "for k in range(26):\n"
                    "    assert crack_caesar(caesar(t, k)) == k, k\n"
                ),
            },
            {
                "name": "conserva mayúsculas y otros signos sin que importen",
                "code": (
                    't = "¡MAÑANA NOS VEMOS EN LA BIBLIOTECA A LAS OCHO, SIN FALTA!"\n'
                    "assert crack_caesar(caesar(t, 19)) == 19\n"
                    "assert crack_caesar(t) == 0\n"
                ),
            },
            {
                "name": "sin letras lanza ValueError",
                "code": (
                    'for f in [lambda: crack_caesar("123 ñ ¿?")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-caracter-anadido",
        "title": "El carácter añadido",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "cadenas",
        "prompt": (
            "El texto `b` tiene exactamente los mismos caracteres que `a` (en cualquier orden)\n"
            "más **uno**. Escribe `extra_char(a, b)` que devuelva ese carácter. Distingue\n"
            "mayúsculas, minúsculas y espacios.\n"
            "\n"
            "Piensa en multiconjuntos: cuenta los caracteres de cada texto (con un diccionario o\n"
            "con `collections.Counter`) y compara. Ojo: el carácter añadido puede ser uno que\n"
            "ya estaba en `a`. Si `b` no es `a` más un carácter, lanza `ValueError`.\n"
            "\n"
            'Ejemplos: `extra_char("abcd", "abecd")` → `"e"`, `extra_char("aab", "abaa")` → `"a"`.\n'
        ),
        "starter_code": ("def extra_char(a, b):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "from collections import Counter\n"
            "\n"
            "\n"
            "def extra_char(a, b):\n"
            "    sobra = Counter(b)\n"
            "    sobra.subtract(Counter(a))\n"
            "    if any(v < 0 for v in sobra.values()) or sum(sobra.values()) != 1:\n"
            '        raise ValueError("b debe ser a con exactamente un carácter más")\n'
            "    return next(c for c, v in sobra.items() if v == 1)\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    'assert extra_char("abcd", "abecd") == "e"\n'
                    'assert extra_char("aab", "abaa") == "a"\n'
                ),
            },
            {
                "name": "distingue mayúsculas y espacios",
                "code": (
                    'assert extra_char("Hola", "Hol a") == " "\n'
                    'assert extra_char("hola", "hoLla") == "L"\n'
                    'assert extra_char("", "ñ") == "ñ"\n'
                ),
            },
            {
                "name": "encuentra el carácter en textos mezclados",
                "code": (
                    "import random\n"
                    "random.seed(3)\n"
                    "for _ in range(200):\n"
                    '    a = [random.choice("aabbcñ ,") for _ in range(random.randint(0, 30))]\n'
                    '    x = random.choice("abcñz ,")\n'
                    "    b = a + [x]\n"
                    "    random.shuffle(b)\n"
                    '    assert extra_char("".join(a), "".join(b)) == x\n'
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    'for f in [lambda: extra_char("abc", "abc"), lambda: extra_char("abc", "abxy"), lambda: extra_char("abc", "abdd")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-escalera-ascii",
        "title": "Una escalera de texto",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "matrices",
        "prompt": (
            "Escribe `staircase(n)` que devuelva (no que imprima) una escalera de `n` escalones\n"
            "hecha con `#`, alineada a la derecha: la línea `i` (de 1 a `n`) tiene `n − i`\n"
            'espacios y luego `i` símbolos `#`. Une las líneas con `"\\n"`, sin salto de línea\n'
            'al final. `staircase(0)` es `""`. Si `n` es negativo o no es entero, lanza\n'
            "`ValueError`.\n"
            "\n"
            "Ejemplo: `print(staircase(3))` muestra\n"
            "\n"
            "```\n"
            "  #\n"
            " ##\n"
            "###\n"
            "```\n"
        ),
        "starter_code": (
            "def staircase(n):\n"
            '    # TODO: arma cada línea y únelas con "\\n".join\n'
            "    pass\n"
        ),
        "reference_solution": (
            "def staircase(n):\n"
            "    if not isinstance(n, int) or isinstance(n, bool) or n < 0:\n"
            '        raise ValueError("n debe ser un entero no negativo")\n'
            '    return "\\n".join(" " * (n - i) + "#" * i for i in range(1, n + 1))\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert staircase(3) == "  #\\n ##\\n###"\n',
            },
            {
                "name": "cada línea mide n y tiene i símbolos",
                "code": (
                    "for n in range(1, 30):\n"
                    '    _ref_lineas = staircase(n).split("\\n")\n'
                    "    assert len(_ref_lineas) == n\n"
                    "    for i, l in enumerate(_ref_lineas, start=1):\n"
                    '        assert l == " " * (n - i) + "#" * i\n'
                ),
            },
            {
                "name": "casos borde",
                "code": ('assert staircase(0) == ""\n' 'assert staircase(1) == "#"\n'),
            },
            {
                "name": "valida el argumento",
                "code": (
                    "for f in [lambda: staircase(-2), lambda: staircase(2.5)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-recorrido-espiral",
        "title": "Recorrido en espiral",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "matrices",
        "prompt": (
            "Escribe `spiral_order(m)` que reciba una matriz (lista de filas, todas del mismo\n"
            "largo) y devuelva sus elementos en espiral: la primera fila de izquierda a derecha,\n"
            "luego la última columna hacia abajo, la última fila de derecha a izquierda, la\n"
            "primera columna hacia arriba, y así hacia adentro.\n"
            "\n"
            "Lleva cuatro bordes, `arriba`, `abajo`, `izquierda` y `derecha`, y ciérralos tras\n"
            "recorrer cada lado. Cuidado con las matrices de una sola fila o columna: no repitas\n"
            "elementos. Una matriz vacía (`[]` o `[[]]`) da `[]`. Si las filas no tienen el mismo\n"
            "largo, lanza `ValueError`. No modifiques la matriz.\n"
            "\n"
            "Ejemplo: `spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]])` →\n"
            "`[1, 2, 3, 6, 9, 8, 7, 4, 5]`.\n"
        ),
        "starter_code": ("def spiral_order(m):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def spiral_order(m):\n"
            "    if not m or not m[0]:\n"
            "        if any(m):\n"
            '            raise ValueError("las filas deben tener el mismo largo")\n'
            "        return []\n"
            "    ancho = len(m[0])\n"
            "    if any(len(f) != ancho for f in m):\n"
            '        raise ValueError("las filas deben tener el mismo largo")\n'
            "    arriba, abajo, izquierda, derecha = 0, len(m) - 1, 0, ancho - 1\n"
            "    salida = []\n"
            "    while arriba <= abajo and izquierda <= derecha:\n"
            "        for j in range(izquierda, derecha + 1):\n"
            "            salida.append(m[arriba][j])\n"
            "        arriba += 1\n"
            "        for i in range(arriba, abajo + 1):\n"
            "            salida.append(m[i][derecha])\n"
            "        derecha -= 1\n"
            "        if arriba <= abajo:\n"
            "            for j in range(derecha, izquierda - 1, -1):\n"
            "                salida.append(m[abajo][j])\n"
            "            abajo -= 1\n"
            "        if izquierda <= derecha:\n"
            "            for i in range(abajo, arriba - 1, -1):\n"
            "                salida.append(m[i][izquierda])\n"
            "            izquierda += 1\n"
            "    return salida\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5]\n",
            },
            {
                "name": "matrices rectangulares, de una fila y de una columna",
                "code": (
                    "assert spiral_order([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]) == [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]\n"
                    "assert spiral_order([[1, 2, 3]]) == [1, 2, 3]\n"
                    "assert spiral_order([[1], [2], [3]]) == [1, 2, 3]\n"
                    "assert spiral_order([]) == [] and spiral_order([[]]) == []\n"
                ),
            },
            {
                "name": "coincide con el método de quitar la primera fila y rotar",
                "code": (
                    "import random\n"
                    "def _ref_espiral_rotando(m):\n"
                    "    m = [list(f) for f in m]\n"
                    "    salida = []\n"
                    "    while m:\n"
                    "        salida += m.pop(0)\n"
                    "        m = [list(f) for f in zip(*m)][::-1]\n"
                    "    return salida\n"
                    "random.seed(11)\n"
                    "for _ in range(200):\n"
                    "    f, c = random.randint(1, 8), random.randint(1, 8)\n"
                    "    m = [[random.randint(0, 99) for _ in range(c)] for _ in range(f)]\n"
                    "    _ref_copia = [list(x) for x in m]\n"
                    "    assert spiral_order(m) == _ref_espiral_rotando(m), m\n"
                    "    assert m == _ref_copia\n"
                ),
            },
            {
                "name": "filas de distinto largo lanzan ValueError",
                "code": (
                    "for f in [lambda: spiral_order([[1, 2], [3]])]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-posicion-del-robot",
        "title": "¿Dónde quedó el robot?",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "matrices",
        "prompt": (
            "Un robot empieza en `(0, 0)` mirando al **norte** (hacia `y` creciente) y recibe\n"
            "órdenes en un texto:\n"
            "\n"
            '- `"A"`: avanza una casilla hacia donde mira.\n'
            '- `"I"`: gira 90° a la izquierda, sin moverse.\n'
            '- `"D"`: gira 90° a la derecha, sin moverse.\n'
            "\n"
            "Escribe `robot_position(moves)` que devuelva `(x, y, direccion)`, con `direccion`\n"
            'en `"N"`, `"E"`, `"S"` u `"O"`. Guarda la dirección como un vector `(dx, dy)` o\n'
            'como un índice en la lista `["N", "E", "S", "O"]`: girar a la derecha suma 1 y a\n'
            "la izquierda resta 1, módulo 4. Cualquier otra letra lanza `ValueError`.\n"
            "\n"
            'Ejemplo: `robot_position("AADA")` → `(1, 2, "E")`.\n'
        ),
        "starter_code": ("def robot_position(moves):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def robot_position(moves):\n"
            '    rumbos = ["N", "E", "S", "O"]\n'
            '    pasos = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "O": (-1, 0)}\n'
            "    x = y = 0\n"
            "    d = 0\n"
            "    for orden in moves:\n"
            '        if orden == "A":\n'
            "            dx, dy = pasos[rumbos[d]]\n"
            "            x, y = x + dx, y + dy\n"
            '        elif orden == "D":\n'
            "            d = (d + 1) % 4\n"
            '        elif orden == "I":\n'
            "            d = (d - 1) % 4\n"
            "        else:\n"
            '            raise ValueError(f"orden desconocida: {orden!r}")\n'
            "    return x, y, rumbos[d]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert robot_position("AADA") == (1, 2, "E")\n',
            },
            {
                "name": "sin órdenes y con giros completos",
                "code": (
                    'assert robot_position("") == (0, 0, "N")\n'
                    'assert robot_position("DDDD") == (0, 0, "N")\n'
                    'assert robot_position("IIII") == (0, 0, "N")\n'
                    'assert robot_position("I") == (0, 0, "O")\n'
                ),
            },
            {
                "name": "recorre un cuadrado y vuelve al inicio",
                "code": (
                    'assert robot_position("AAADAAADAAADAAAD") == (0, 0, "N")\n'
                    'assert robot_position("AIAIAIAI") == (0, 0, "N")\n'
                    'assert robot_position("DDAAA") == (0, -3, "S")\n'
                ),
            },
            {
                "name": "letras desconocidas lanzan ValueError",
                "code": (
                    'for f in [lambda: robot_position("AAX"), lambda: robot_position("a")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-tres-en-raya",
        "title": "Tres en raya: ¿quién ganó?",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "matrices",
        "prompt": (
            'Un tablero de tres en raya es una lista de 3 textos de largo 3 con `"X"`, `"O"` o\n'
            '`"."` (casilla vacía). Empieza `X` y los jugadores se turnan. Escribe\n'
            "`tic_tac_toe(board)` que devuelva:\n"
            "\n"
            '- `"X"` u `"O"` si ese jugador tiene tres en línea (fila, columna o diagonal);\n'
            '- `"empate"` si el tablero está lleno y nadie ganó;\n'
            '- `"en curso"` si quedan casillas y nadie ganó;\n'
            '- `"imposible"` si el tablero no se puede alcanzar en una partida legal.\n'
            "\n"
            "Un tablero es imposible si el número de `X` no es igual al de `O` ni uno más; si\n"
            "ganan los dos; si gana `X` sin tener una ficha más que `O` (O jugó después de\n"
            "perder); o si gana `O` sin tener las mismas fichas que `X`. Que `X` tenga dos\n"
            "líneas a la vez sí es posible (su última jugada puede cerrar dos líneas).\n"
            "\n"
            "Si el tablero no tiene 3 filas de 3 caracteres válidos, lanza `ValueError`.\n"
            "\n"
            'Ejemplo: `tic_tac_toe(["XXX", "OO.", "..."])` → `"X"`.\n'
        ),
        "starter_code": (
            "def tic_tac_toe(board):\n"
            "    # TODO: valida, cuenta fichas, busca líneas y aplica las reglas\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def tic_tac_toe(board):\n"
            '    if len(board) != 3 or any(len(f) != 3 or set(f) - set("XO.") for f in board):\n'
            '        raise ValueError("el tablero debe tener 3 filas de 3 caracteres X, O o .")\n'
            "    lineas = [list(f) for f in board]\n"
            "    lineas += [[board[i][j] for i in range(3)] for j in range(3)]\n"
            "    lineas += [[board[i][i] for i in range(3)], [board[i][2 - i] for i in range(3)]]\n"
            '    gana = {p: any(l == [p, p, p] for l in lineas) for p in "XO"}\n'
            '    x = sum(f.count("X") for f in board)\n'
            '    o = sum(f.count("O") for f in board)\n'
            "    if x not in (o, o + 1):\n"
            '        return "imposible"\n'
            '    if gana["X"] and gana["O"]:\n'
            '        return "imposible"\n'
            '    if gana["X"]:\n'
            '        return "X" if x == o + 1 else "imposible"\n'
            '    if gana["O"]:\n'
            '        return "O" if x == o else "imposible"\n'
            '    return "empate" if x + o == 9 else "en curso"\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert tic_tac_toe(["XXX", "OO.", "..."]) == "X"\n',
            },
            {
                "name": "victorias, empate y partida en curso",
                "code": (
                    'assert tic_tac_toe(["XXO", "XO.", "O.."]) == "O"\n'
                    'assert tic_tac_toe(["XOX", "XOO", "OXX"]) == "empate"\n'
                    'assert tic_tac_toe(["...", "...", "..."]) == "en curso"\n'
                    'assert tic_tac_toe(["X..", ".O.", "..X"]) == "en curso"\n'
                    'assert tic_tac_toe(["XXX", "XOO", "XOO"]) == "X"\n'
                ),
            },
            {
                "name": "detecta tableros imposibles",
                "code": (
                    'assert tic_tac_toe(["XXX", "OOO", "..."]) == "imposible"\n'
                    'assert tic_tac_toe(["XX.", "...", "..."]) == "imposible"\n'
                    'assert tic_tac_toe(["O..", "...", "..."]) == "imposible"\n'
                    'assert tic_tac_toe(["XXX", "OO.", "O.."]) == "imposible"\n'
                    'assert tic_tac_toe(["OOO", "XX.", "XX."]) == "imposible"\n'
                ),
            },
            {
                "name": "coincide con todos los tableros alcanzables jugando",
                "code": (
                    "def _ref_ganador(t):\n"
                    "    L = [t[0:3], t[3:6], t[6:9], t[0::3], t[1::3], t[2::3], t[0::4], t[2:7:2]]\n"
                    '    for p in "XO":\n'
                    "        if p * 3 in L:\n"
                    "            return p\n"
                    "    return None\n"
                    "_ref_alcanzables = {}\n"
                    "def _ref_jugar(t, turno):\n"
                    '    _ref_tablero = ["".join(t[0:3]), "".join(t[3:6]), "".join(t[6:9])]\n'
                    '    g = _ref_ganador("".join(t))\n'
                    '    _ref_alcanzables[tuple(_ref_tablero)] = g or ("empate" if "." not in t else "en curso")\n'
                    "    if g:\n"
                    "        return\n"
                    "    for i in range(9):\n"
                    '        if t[i] == ".":\n'
                    "            t[i] = turno\n"
                    '            _ref_jugar(t, "O" if turno == "X" else "X")\n'
                    '            t[i] = "."\n'
                    '_ref_jugar(list("........."), "X")\n'
                    "assert len(_ref_alcanzables) == 5478\n"
                    "for _ref_tablero, _ref_esperado in _ref_alcanzables.items():\n"
                    "    assert tic_tac_toe(list(_ref_tablero)) == _ref_esperado, _ref_tablero\n"
                    "import itertools\n"
                    'for _ref_celdas in itertools.product("XO.", repeat=9):\n'
                    '    t = ("".join(_ref_celdas[0:3]), "".join(_ref_celdas[3:6]), "".join(_ref_celdas[6:9]))\n'
                    "    if t not in _ref_alcanzables:\n"
                    '        assert tic_tac_toe(list(t)) == "imposible", t\n'
                ),
            },
            {
                "name": "valida el tablero",
                "code": (
                    'for f in [lambda: tic_tac_toe(["XX", "OO.", "..."]), lambda: tic_tac_toe(["XXA", "OO.", "..."]), lambda: tic_tac_toe(["...", "..."])]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-borrar-filas-llenas",
        "title": "Borrar filas llenas",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "matrices",
        "prompt": (
            "En un juego de bloques que caen, el tablero es una lista de textos del mismo ancho\n"
            'con `"#"` (bloque) y `"."` (vacío); la fila 0 es la de arriba. Cuando una fila\n'
            "está llena de `#`, desaparece y todas las filas de arriba bajan una posición\n"
            "(bajan enteras, sin que los bloques caigan por separado).\n"
            "\n"
            "Escribe `clear_rows(grid)` que devuelva la tupla `(nuevo_tablero, borradas)`:\n"
            "el tablero resultante, con la misma altura (agrega filas vacías arriba) y el número\n"
            "de filas borradas. No modifiques `grid`. Si las filas no tienen el mismo ancho o\n"
            "tienen otros caracteres, lanza `ValueError`.\n"
            "\n"
            'Ejemplo: `clear_rows(["..#", "###", "#.#", "###"])` →\n'
            '`(["...", "...", "..#", "#.#"], 2)`.\n'
        ),
        "starter_code": (
            "def clear_rows(grid):\n"
            "    # TODO: filtra las filas llenas y completa con filas vacías arriba\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def clear_rows(grid):\n"
            "    if grid:\n"
            "        ancho = len(grid[0])\n"
            '        if any(len(f) != ancho or set(f) - set("#.") for f in grid):\n'
            '            raise ValueError("filas del mismo ancho con # y . solamente")\n'
            "    else:\n"
            "        return [], 0\n"
            '    quedan = [f for f in grid if f != "#" * ancho]\n'
            "    borradas = len(grid) - len(quedan)\n"
            '    return ["." * ancho] * borradas + quedan, borradas\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert clear_rows(["..#", "###", "#.#", "###"]) == (["...", "...", "..#", "#.#"], 2)\n',
            },
            {
                "name": "sin filas llenas no cambia nada y todo lleno queda vacío",
                "code": (
                    'g = ["#.#", ".#."]\n'
                    'assert clear_rows(g) == (["#.#", ".#."], 0)\n'
                    'assert clear_rows(["##", "##"]) == (["..", ".."], 2)\n'
                    "assert clear_rows([]) == ([], 0)\n"
                ),
            },
            {
                "name": "conserva la altura, el orden y no modifica la entrada",
                "code": (
                    "import random\n"
                    "random.seed(5)\n"
                    "for _ in range(300):\n"
                    "    w, h = random.randint(1, 6), random.randint(1, 10)\n"
                    '    g = ["".join(random.choice("##.") for _ in range(w)) for _ in range(h)]\n'
                    "    _ref_copia = list(g)\n"
                    "    _ref_nuevo, b = clear_rows(g)\n"
                    "    assert g == _ref_copia\n"
                    '    assert len(_ref_nuevo) == h and b == g.count("#" * w)\n'
                    '    assert _ref_nuevo[b:] == [f for f in g if f != "#" * w]\n'
                    '    assert all(f == "." * w for f in _ref_nuevo[:b])\n'
                ),
            },
            {
                "name": "valida el tablero",
                "code": (
                    'for f in [lambda: clear_rows(["##", "#"]), lambda: clear_rows(["#x"])]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-anio-bisiesto",
        "title": "Años bisiestos",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "fechas",
        "prompt": (
            "En el calendario gregoriano un año es **bisiesto** si es divisible entre 4, salvo\n"
            "los divisibles entre 100, que solo lo son si además son divisibles entre 400. Así,\n"
            "2024 y 2000 son bisiestos, y 1900 y 2100 no.\n"
            "\n"
            "Escribe `is_leap(year)` con una sola condición compuesta (`and`, `or`, `not`).\n"
            "Si `year` no es un entero positivo, lanza `ValueError`.\n"
            "\n"
            "Ejemplos: `is_leap(2024)` → `True`, `is_leap(1900)` → `False`.\n"
        ),
        "starter_code": ("def is_leap(year):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def is_leap(year):\n"
            "    if not isinstance(year, int) or isinstance(year, bool) or year < 1:\n"
            '        raise ValueError("year debe ser un entero positivo")\n'
            "    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    "assert is_leap(2024) is True\n" "assert is_leap(1900) is False\n"
                ),
            },
            {
                "name": "los casos de siglo",
                "code": (
                    "assert is_leap(2000) is True and is_leap(1600) is True\n"
                    "assert is_leap(2100) is False and is_leap(1800) is False\n"
                    "assert is_leap(2027) is False\n"
                ),
            },
            {
                "name": "coincide con calendar.isleap",
                "code": (
                    "import calendar\n"
                    "for y in range(1, 4001):\n"
                    "    assert is_leap(y) == calendar.isleap(y), y\n"
                ),
            },
            {
                "name": "valida el argumento",
                "code": (
                    "for f in [lambda: is_leap(0), lambda: is_leap(-4), lambda: is_leap(2024.0)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-dias-entre-fechas",
        "title": "Días entre dos fechas",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "fechas",
        "prompt": (
            "Escribe `days_between(a, b)` que reciba dos fechas como texto con el formato\n"
            'exacto `"dd/mm/aaaa"` (dos dígitos, dos dígitos, cuatro dígitos) y devuelva cuántos\n'
            "días hay entre ellas, siempre como número no negativo.\n"
            "\n"
            'Usa `datetime.datetime.strptime(texto, "%d/%m/%Y")` y resta las fechas: el\n'
            "resultado es un `timedelta` con el atributo `.days`. `strptime` ya lanza\n"
            '`ValueError` con fechas que no existen (como `"30/02/2025"`), pero acepta también\n'
            '`"1/2/2025"`: revisa antes el formato exacto (por ejemplo con\n'
            '`re.fullmatch(r"\\d{2}/\\d{2}/\\d{4}", texto)`) y lanza `ValueError` si no se cumple.\n'
            "\n"
            'Ejemplo: `days_between("01/01/2024", "01/03/2024")` → `60` (enero tiene 31 días y\n'
            "febrero de 2024, 29).\n"
        ),
        "starter_code": ("def days_between(a, b):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "import re\n"
            "from datetime import datetime\n"
            "\n"
            "\n"
            "def days_between(a, b):\n"
            "    fechas = []\n"
            "    for texto in (a, b):\n"
            '        if not isinstance(texto, str) or not re.fullmatch(r"\\d{2}/\\d{2}/\\d{4}", texto):\n'
            '            raise ValueError(f"formato inválido: {texto!r}")\n'
            '        fechas.append(datetime.strptime(texto, "%d/%m/%Y"))\n'
            "    return abs((fechas[1] - fechas[0]).days)\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert days_between("01/01/2024", "01/03/2024") == 60\n',
            },
            {
                "name": "no depende del orden y la misma fecha da cero",
                "code": (
                    'assert days_between("01/03/2024", "01/01/2024") == 60\n'
                    'assert days_between("15/08/2026", "15/08/2026") == 0\n'
                    'assert days_between("31/12/2026", "01/01/2027") == 1\n'
                    'assert days_between("01/03/2025", "01/03/2026") == 365\n'
                ),
            },
            {
                "name": "coincide con date.toordinal",
                "code": (
                    "import random\n"
                    "from datetime import date\n"
                    "random.seed(2)\n"
                    "for _ in range(300):\n"
                    "    d1 = date.fromordinal(random.randint(700000, 800000))\n"
                    "    d2 = date.fromordinal(random.randint(700000, 800000))\n"
                    '    t1, t2 = d1.strftime("%d/%m/") + f"{d1.year:04d}", d2.strftime("%d/%m/") + f"{d2.year:04d}"\n'
                    "    assert days_between(t1, t2) == abs(d1.toordinal() - d2.toordinal()), (t1, t2)\n"
                ),
            },
            {
                "name": "valida las fechas",
                "code": (
                    'for f in [lambda: days_between("30/02/2025", "01/01/2025"), lambda: days_between("1/2/2025", "01/01/2025"), lambda: days_between("2025-01-01", "01/01/2025"), lambda: days_between("01/13/2025", "01/01/2025")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-viernes-13",
        "title": "Todos los viernes 13 de un año",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "fechas",
        "prompt": (
            "Escribe `fridays_13(year)` que devuelva la lista, en orden, de los objetos\n"
            "`datetime.date` que caen viernes 13 en ese año. Recorre los 12 meses y revisa el\n"
            "día 13 con `date.weekday()`, que devuelve 0 para el lunes y 4 para el viernes.\n"
            "\n"
            "Todo año tiene al menos un viernes 13 y como mucho tres. Si `year` no es un entero\n"
            "o no está entre 1 y 9999 (el rango de `datetime.date`), lanza `ValueError`.\n"
            "\n"
            "Ejemplo: `fridays_13(2026)` →\n"
            "`[date(2026, 2, 13), date(2026, 3, 13), date(2026, 11, 13)]`.\n"
        ),
        "starter_code": ("def fridays_13(year):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "from datetime import date\n"
            "\n"
            "\n"
            "def fridays_13(year):\n"
            "    if not isinstance(year, int) or isinstance(year, bool) or not 1 <= year <= 9999:\n"
            '        raise ValueError("year debe estar entre 1 y 9999")\n'
            "    return [date(year, m, 13) for m in range(1, 13) if date(year, m, 13).weekday() == 4]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "from datetime import date\n"
                    "assert fridays_13(2026) == [date(2026, 2, 13), date(2026, 3, 13), date(2026, 11, 13)]\n"
                ),
            },
            {
                "name": "coincide con revisar todos los días del año",
                "code": (
                    "from datetime import date, timedelta\n"
                    "for y in range(1990, 2061):\n"
                    "    d, _ref_esperado = date(y, 1, 1), []\n"
                    "    while d.year == y:\n"
                    "        if d.day == 13 and d.weekday() == 4:\n"
                    "            _ref_esperado.append(d)\n"
                    "        d += timedelta(days=1)\n"
                    "    assert fridays_13(y) == _ref_esperado, y\n"
                ),
            },
            {
                "name": "siempre hay entre uno y tres",
                "code": (
                    "for y in range(1, 2801):\n"
                    "    assert 1 <= len(fridays_13(y)) <= 3, y\n"
                ),
            },
            {
                "name": "valida el argumento",
                "code": (
                    "for f in [lambda: fridays_13(0), lambda: fridays_13(10000), lambda: fridays_13('2026')]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-segundo-mayor",
        "title": "El segundo mayor",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "arreglos",
        "prompt": (
            "Escribe `second_largest(nums)` que devuelva el segundo mayor valor **distinto** de\n"
            "la lista. Hazlo en **una sola pasada**, con dos variables (`primero` y `segundo`),\n"
            "sin ordenar la lista ni usar `sorted`, `max` o `set`. Si la lista tiene menos de\n"
            "dos valores distintos, lanza `ValueError`.\n"
            "\n"
            "Ejemplos: `second_largest([4, 9, 2, 9, 7])` → `7`, `second_largest([-1, -5])` → `-5`.\n"
        ),
        "starter_code": ("def second_largest(nums):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def second_largest(nums):\n"
            "    primero = segundo = None\n"
            "    for x in nums:\n"
            "        if primero is None or x > primero:\n"
            "            primero, segundo = x, primero\n"
            "        elif x != primero and (segundo is None or x > segundo):\n"
            "            segundo = x\n"
            "    if segundo is None:\n"
            '        raise ValueError("hacen falta al menos dos valores distintos")\n'
            "    return segundo\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    "assert second_largest([4, 9, 2, 9, 7]) == 7\n"
                    "assert second_largest([-1, -5]) == -5\n"
                ),
            },
            {
                "name": "repetidos del máximo no cuentan",
                "code": (
                    "assert second_largest([5, 5, 5, 3]) == 3\n"
                    "assert second_largest([3, 5, 5, 5]) == 3\n"
                    "assert second_largest([1.5, 2.5]) == 1.5\n"
                ),
            },
            {
                "name": "coincide con ordenar los distintos",
                "code": (
                    "import random\n"
                    "random.seed(4)\n"
                    "for _ in range(500):\n"
                    "    xs = [random.randint(-20, 20) for _ in range(random.randint(2, 15))]\n"
                    "    if len(set(xs)) >= 2:\n"
                    "        assert second_largest(xs) == sorted(set(xs))[-2], xs\n"
                ),
            },
            {
                "name": "menos de dos distintos lanza ValueError",
                "code": (
                    "for f in [lambda: second_largest([]), lambda: second_largest([3]), lambda: second_largest([2, 2, 2])]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-numeros-que-faltan",
        "title": "Los números que faltan",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "arreglos",
        "prompt": (
            "Escribe `missing_numbers(nums)` que reciba una lista de enteros (desordenada y quizá\n"
            "con repetidos) y devuelva, en orden creciente, los enteros que faltan entre el\n"
            "mínimo y el máximo de la lista. Convierte la lista en un `set` para preguntar\n"
            '"¿está?" en tiempo constante y recorre el rango con `range`. Una lista vacía da `[]`.\n'
            "\n"
            "Ejemplo: `missing_numbers([5, 1, 3, 3])` → `[2, 4]`.\n"
        ),
        "starter_code": ("def missing_numbers(nums):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def missing_numbers(nums):\n"
            "    if not nums:\n"
            "        return []\n"
            "    presentes = set(nums)\n"
            "    return [k for k in range(min(presentes), max(presentes) + 1) if k not in presentes]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert missing_numbers([5, 1, 3, 3]) == [2, 4]\n",
            },
            {
                "name": "casos borde",
                "code": (
                    "assert missing_numbers([]) == []\n"
                    "assert missing_numbers([7]) == []\n"
                    "assert missing_numbers([3, 4, 5]) == []\n"
                    "assert missing_numbers([-2, 2]) == [-1, 0, 1]\n"
                ),
            },
            {
                "name": "coincide con la definición",
                "code": (
                    "import random\n"
                    "random.seed(8)\n"
                    "for _ in range(300):\n"
                    "    xs = [random.randint(-50, 50) for _ in range(random.randint(1, 40))]\n"
                    "    _ref_esperado = [k for k in range(min(xs), max(xs) + 1) if k not in xs]\n"
                    "    assert missing_numbers(xs) == _ref_esperado\n"
                ),
            },
            {
                "name": "es rápido con rangos grandes",
                "code": (
                    "xs = list(range(0, 200000, 2))\n"
                    "m = missing_numbers(xs)\n"
                    "assert len(m) == 99999 and m[0] == 1 and m[-1] == 199997\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-contar-bumeranes",
        "title": "Contar bumeranes",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "arreglos",
        "prompt": (
            "En una lista, un **bumerán** es un trío de elementos consecutivos `x, y, x` con\n"
            "`y ≠ x`: sale de `x`, pasa por `y` y vuelve a `x`. Escribe `count_boomerangs(nums)`\n"
            "que cuente cuántos hay. Los tríos pueden solaparse: en `[1, 2, 1, 2, 1]` hay tres.\n"
            "\n"
            "Recorre los índices `i` de 0 a `len(nums) − 3` y mira la ventana\n"
            "`nums[i], nums[i + 1], nums[i + 2]`.\n"
            "\n"
            "Ejemplo: `count_boomerangs([4, 7, 4, 4, 9, 4, 1])` → `2`.\n"
        ),
        "starter_code": ("def count_boomerangs(nums):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def count_boomerangs(nums):\n"
            "    return sum(1 for i in range(len(nums) - 2)\n"
            "               if nums[i] == nums[i + 2] and nums[i + 1] != nums[i])\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert count_boomerangs([4, 7, 4, 4, 9, 4, 1]) == 2\n",
            },
            {
                "name": "los tríos se solapan y x, x, x no cuenta",
                "code": (
                    "assert count_boomerangs([1, 2, 1, 2, 1]) == 3\n"
                    "assert count_boomerangs([5, 5, 5, 5]) == 0\n"
                ),
            },
            {
                "name": "listas cortas",
                "code": (
                    "assert count_boomerangs([]) == 0\n"
                    "assert count_boomerangs([1, 2]) == 0\n"
                    "assert count_boomerangs([0, -1, 0]) == 1\n"
                ),
            },
            {
                "name": "coincide con contar cada trío",
                "code": (
                    "import random\n"
                    "random.seed(6)\n"
                    "for _ in range(300):\n"
                    "    xs = [random.randint(0, 3) for _ in range(random.randint(0, 25))]\n"
                    "    _ref_esperado = len([t for t in zip(xs, xs[1:], xs[2:]) if t[0] == t[2] != t[1]])\n"
                    "    assert count_boomerangs(xs) == _ref_esperado\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-ordenar-por-mezcla",
        "title": "Ordenar por mezcla (merge sort)",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "arreglos",
        "prompt": (
            "Escribe `merge_sort(items, key=None)` que devuelva una lista **nueva** ordenada de\n"
            "menor a mayor, sin usar `sorted` ni `list.sort`:\n"
            "\n"
            "1. Si la lista tiene 0 o 1 elementos, ya está ordenada.\n"
            "2. Si no, pártela por la mitad, ordena cada mitad con `merge_sort` (recursión) y\n"
            "   **mezcla** las dos mitades ordenadas recorriéndolas con dos índices.\n"
            "\n"
            "`key` funciona como en `sorted`: si no es `None`, se compara `key(x)` en lugar de\n"
            "`x`. El orden debe ser **estable**: si dos elementos tienen la misma clave, quedan\n"
            "en el orden en que venían (al mezclar, ante un empate toma primero el de la mitad\n"
            "izquierda). No modifiques `items`.\n"
            "\n"
            "Ejemplo: `merge_sort([5, 2, 4, 1])` → `[1, 2, 4, 5]`.\n"
        ),
        "starter_code": (
            "def merge_sort(items, key=None):\n" "    # TODO\n" "    pass\n"
        ),
        "reference_solution": (
            "def merge_sort(items, key=None):\n"
            "    if key is None:\n"
            "        key = lambda x: x\n"
            "    items = list(items)\n"
            "    if len(items) <= 1:\n"
            "        return items\n"
            "    mitad = len(items) // 2\n"
            "    izq = merge_sort(items[:mitad], key)\n"
            "    der = merge_sort(items[mitad:], key)\n"
            "    salida, i, j = [], 0, 0\n"
            "    while i < len(izq) and j < len(der):\n"
            "        if key(der[j]) < key(izq[i]):\n"
            "            salida.append(der[j])\n"
            "            j += 1\n"
            "        else:\n"
            "            salida.append(izq[i])\n"
            "            i += 1\n"
            "    salida.extend(izq[i:])\n"
            "    salida.extend(der[j:])\n"
            "    return salida\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "assert merge_sort([5, 2, 4, 1]) == [1, 2, 4, 5]\n"
                    "assert merge_sort([]) == [] and merge_sort([3]) == [3]\n"
                ),
            },
            {
                "name": "coincide con sorted sin usarlo y no modifica la entrada",
                "code": (
                    "import random\n"
                    "random.seed(9)\n"
                    "_ref_casos = [[random.randint(-100, 100) for _ in range(random.randint(0, 60))] for _ in range(200)]\n"
                    "_ref_esperados = [sorted(c) for c in _ref_casos]\n"
                    "_ref_copias = [list(c) for c in _ref_casos]\n"
                    "def _ref_prohibido(*a, **k):\n"
                    '    raise AssertionError("no uses sorted")\n'
                    "sorted = _ref_prohibido\n"
                    "try:\n"
                    "    for c, e, cp in zip(_ref_casos, _ref_esperados, _ref_copias):\n"
                    "        assert merge_sort(c) == e\n"
                    "        assert c == cp\n"
                    "finally:\n"
                    "    del sorted\n"
                ),
            },
            {
                "name": "es estable con key",
                "code": (
                    '_ref_datos = [("Ana", 3), ("Luis", 1), ("Eva", 3), ("Teo", 2), ("Ida", 1), ("Bo", 3)]\n'
                    'assert merge_sort(_ref_datos, key=lambda t: t[1]) == [("Luis", 1), ("Ida", 1), ("Teo", 2), ("Ana", 3), ("Eva", 3), ("Bo", 3)]\n'
                    'assert merge_sort(["bb", "a", "ccc", "d"], key=len) == ["a", "d", "bb", "ccc"]\n'
                ),
            },
            {
                "name": "ordena textos y listas largas",
                "code": (
                    "import random\n"
                    "random.seed(10)\n"
                    "xs = [random.random() for _ in range(5000)]\n"
                    "r = merge_sort(xs)\n"
                    "assert all(r[k] <= r[k + 1] for k in range(len(r) - 1)) and len(r) == 5000\n"
                    'assert merge_sort(list("python")) == list("hnopty")\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-permutaciones-unicas",
        "title": "Permutaciones sin repetir",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "arreglos",
        "prompt": (
            "Escribe `unique_permutations(s)` que devuelva la lista de todas las permutaciones\n"
            "**distintas** del texto `s`, en orden alfabético (el orden de `<` entre textos), sin\n"
            "usar `itertools`.\n"
            "\n"
            "Usa **vuelta atrás** (backtracking): cuenta cuántas veces está cada carácter, y en\n"
            "cada paso elige, en orden, un carácter que aún quede, lo agrega, sigue y luego lo\n"
            "devuelve. Elegir los caracteres en orden da las permutaciones ya ordenadas, y\n"
            'contar en vez de usar posiciones evita repetidos. `unique_permutations("")` es\n'
            '`[""]`.\n'
            "\n"
            'Ejemplo: `unique_permutations("aba")` → `["aab", "aba", "baa"]`.\n'
        ),
        "starter_code": ("def unique_permutations(s):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def unique_permutations(s):\n"
            "    cuenta = {}\n"
            "    for c in s:\n"
            "        cuenta[c] = cuenta.get(c, 0) + 1\n"
            "    letras = sorted(cuenta)\n"
            "    salida, actual = [], []\n"
            "\n"
            "    def avanzar():\n"
            "        if len(actual) == len(s):\n"
            '            salida.append("".join(actual))\n'
            "            return\n"
            "        for c in letras:\n"
            "            if cuenta[c] > 0:\n"
            "                cuenta[c] -= 1\n"
            "                actual.append(c)\n"
            "                avanzar()\n"
            "                actual.pop()\n"
            "                cuenta[c] += 1\n"
            "\n"
            "    avanzar()\n"
            "    return salida\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert unique_permutations("aba") == ["aab", "aba", "baa"]\n',
            },
            {
                "name": "casos borde",
                "code": (
                    'assert unique_permutations("") == [""]\n'
                    'assert unique_permutations("z") == ["z"]\n'
                    'assert unique_permutations("aaa") == ["aaa"]\n'
                ),
            },
            {
                "name": "coincide con itertools",
                "code": (
                    "import itertools\n"
                    'for s in ["abc", "aabb", "mississ", "1223", "baca"]:\n'
                    '    assert unique_permutations(s) == sorted(set("".join(p) for p in itertools.permutations(s))), s\n'
                ),
            },
            {
                "name": "cuenta correcta: multinomial",
                "code": (
                    "import math\n"
                    's = "aaabbcde"\n'
                    "n = math.factorial(8) // (math.factorial(3) * math.factorial(2))\n"
                    "r = unique_permutations(s)\n"
                    "assert len(r) == n == len(set(r))\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-subconjuntos-con-suma",
        "title": "Subconjuntos que suman un valor",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "arreglos",
        "prompt": (
            "Escribe `subsets_with_sum(nums, target)` que reciba una lista de enteros positivos\n"
            "**distintos** y devuelva todos los subconjuntos cuya suma es `target`. Cada\n"
            "subconjunto va como lista en orden creciente, y la lista de subconjuntos va en orden\n"
            "lexicográfico (el orden de `<` entre listas).\n"
            "\n"
            "Usa vuelta atrás sobre la lista ordenada: en cada paso decides si tomas el número\n"
            "siguiente. **Poda**: como los números son positivos y están ordenados, si la suma\n"
            "parcial más el número siguiente ya pasa de `target`, ningún número posterior sirve\n"
            "y puedes cortar esa rama. Si hay números repetidos o no positivos, lanza\n"
            "`ValueError`. Si nada suma `target`, devuelve `[]`.\n"
            "\n"
            "Ejemplo: `subsets_with_sum([5, 1, 4, 2, 3], 6)` → `[[1, 2, 3], [1, 5], [2, 4]]`.\n"
        ),
        "starter_code": (
            "def subsets_with_sum(nums, target):\n" "    # TODO\n" "    pass\n"
        ),
        "reference_solution": (
            "def subsets_with_sum(nums, target):\n"
            "    if len(set(nums)) != len(nums) or any(x <= 0 for x in nums):\n"
            '        raise ValueError("los números deben ser positivos y distintos")\n'
            "    xs = sorted(nums)\n"
            "    salida, actual = [], []\n"
            "\n"
            "    def explorar(i, suma):\n"
            "        if suma == target:\n"
            "            salida.append(list(actual))\n"
            "        for j in range(i, len(xs)):\n"
            "            if suma + xs[j] > target:\n"
            "                break\n"
            "            actual.append(xs[j])\n"
            "            explorar(j + 1, suma + xs[j])\n"
            "            actual.pop()\n"
            "\n"
            "    explorar(0, 0)\n"
            "    return salida if target > 0 else []\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert subsets_with_sum([5, 1, 4, 2, 3], 6) == [[1, 2, 3], [1, 5], [2, 4]]\n",
            },
            {
                "name": "sin soluciones y casos borde",
                "code": (
                    "assert subsets_with_sum([2, 4, 6], 5) == []\n"
                    "assert subsets_with_sum([], 3) == []\n"
                    "assert subsets_with_sum([7], 7) == [[7]]\n"
                ),
            },
            {
                "name": "coincide con revisar todos los subconjuntos",
                "code": (
                    "import itertools, random\n"
                    "random.seed(12)\n"
                    "for _ in range(60):\n"
                    "    xs = random.sample(range(1, 40), random.randint(1, 12))\n"
                    "    t = random.randint(1, 80)\n"
                    "    _ref_esperado = sorted(sorted(c) for r in range(1, len(xs) + 1) for c in itertools.combinations(xs, r) if sum(c) == t)\n"
                    "    assert subsets_with_sum(xs, t) == _ref_esperado, (xs, t)\n"
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    "for f in [lambda: subsets_with_sum([1, 2, 2], 3), lambda: subsets_with_sum([0, 1], 1), lambda: subsets_with_sum([-1, 3], 2)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-agua-atrapada",
        "title": "El agua atrapada",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "arreglos",
        "prompt": (
            "Una lista de enteros no negativos describe barras de ancho 1 y esas alturas. Al\n"
            "llover, el agua queda atrapada entre barras. Sobre la barra `i` el agua llega hasta\n"
            "`min(máx. a su izquierda, máx. a su derecha)` (contando la barra `i`), así que\n"
            "retiene esa altura menos `heights[i]`.\n"
            "\n"
            "Escribe `trapped_water(heights)` que devuelva el total de agua en tiempo **O(n)** y\n"
            "memoria O(1), con **dos punteros**: uno desde cada extremo y el máximo visto por\n"
            "cada lado. Mueve siempre el puntero del lado con el máximo menor: ese lado ya sabe\n"
            "cuál es su límite. Si hay alturas negativas, lanza `ValueError`.\n"
            "\n"
            "Ejemplo: `trapped_water([3, 0, 2, 0, 4])` → `7` (3 + 1 + 3).\n"
        ),
        "starter_code": ("def trapped_water(heights):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def trapped_water(heights):\n"
            "    if any(h < 0 for h in heights):\n"
            '        raise ValueError("las alturas no pueden ser negativas")\n'
            "    i, j = 0, len(heights) - 1\n"
            "    max_izq = max_der = 0\n"
            "    agua = 0\n"
            "    while i <= j:\n"
            "        if max_izq <= max_der:\n"
            "            max_izq = max(max_izq, heights[i])\n"
            "            agua += max_izq - heights[i]\n"
            "            i += 1\n"
            "        else:\n"
            "            max_der = max(max_der, heights[j])\n"
            "            agua += max_der - heights[j]\n"
            "            j -= 1\n"
            "    return agua\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert trapped_water([3, 0, 2, 0, 4]) == 7\n",
            },
            {
                "name": "casos borde",
                "code": (
                    "assert trapped_water([]) == 0\n"
                    "assert trapped_water([5]) == 0\n"
                    "assert trapped_water([1, 2, 3, 4]) == 0\n"
                    "assert trapped_water([4, 1, 4]) == 3\n"
                    "assert trapped_water([2, 0, 2, 0, 2]) == 4\n"
                ),
            },
            {
                "name": "coincide con la definición barra por barra",
                "code": (
                    "import random\n"
                    "random.seed(13)\n"
                    "for _ in range(400):\n"
                    "    h = [random.randint(0, 9) for _ in range(random.randint(0, 30))]\n"
                    "    _ref_esperado = sum(min(max(h[:k + 1]), max(h[k:])) - h[k] for k in range(len(h)))\n"
                    "    assert trapped_water(h) == _ref_esperado, h\n"
                ),
            },
            {
                "name": "las alturas negativas lanzan ValueError",
                "code": (
                    "for f in [lambda: trapped_water([1, -1, 2])]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-piedra-papel-tijera-lagarto-spock",
        "title": "Piedra, papel, tijera, lagarto, Spock",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "simulacion",
        "prompt": (
            "En esta variante cada jugada vence a otras dos:\n"
            "\n"
            "- piedra vence a tijera y a lagarto;\n"
            "- papel vence a piedra y a spock;\n"
            "- tijera vence a papel y a lagarto;\n"
            "- lagarto vence a spock y a papel;\n"
            "- spock vence a tijera y a piedra.\n"
            "\n"
            "Escribe `rpsls_winner(games)` que reciba una lista de rondas `(jugada1, jugada2)`\n"
            '(en minúsculas) y devuelva `"Jugador 1"`, `"Jugador 2"` o `"Empate"` según quién\n'
            "ganó más rondas (las rondas con la misma jugada no suman). Guarda las reglas en un\n"
            "**diccionario** `jugada → conjunto de jugadas que vence`, no en una cadena de `if`.\n"
            "Una jugada desconocida lanza `ValueError`.\n"
            "\n"
            'Ejemplo: `rpsls_winner([("piedra", "tijera"), ("spock", "lagarto"), ("papel", "piedra")])`\n'
            '→ `"Jugador 1"`.\n'
        ),
        "starter_code": ("def rpsls_winner(games):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "VENCE = {\n"
            '    "piedra": {"tijera", "lagarto"},\n'
            '    "papel": {"piedra", "spock"},\n'
            '    "tijera": {"papel", "lagarto"},\n'
            '    "lagarto": {"spock", "papel"},\n'
            '    "spock": {"tijera", "piedra"},\n'
            "}\n"
            "\n"
            "\n"
            "def rpsls_winner(games):\n"
            "    g1 = g2 = 0\n"
            "    for a, b in games:\n"
            "        if a not in VENCE or b not in VENCE:\n"
            '            raise ValueError(f"jugada desconocida en {(a, b)!r}")\n'
            "        if b in VENCE[a]:\n"
            "            g1 += 1\n"
            "        elif a in VENCE[b]:\n"
            "            g2 += 1\n"
            "    if g1 > g2:\n"
            '        return "Jugador 1"\n'
            "    if g2 > g1:\n"
            '        return "Jugador 2"\n'
            '    return "Empate"\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert rpsls_winner([("piedra", "tijera"), ("spock", "lagarto"), ("papel", "piedra")]) == "Jugador 1"\n',
            },
            {
                "name": "las 10 reglas en los dos sentidos",
                "code": (
                    '_ref_reglas = [("piedra", "tijera"), ("piedra", "lagarto"), ("papel", "piedra"), ("papel", "spock"),\n'
                    '          ("tijera", "papel"), ("tijera", "lagarto"), ("lagarto", "spock"), ("lagarto", "papel"),\n'
                    '          ("spock", "tijera"), ("spock", "piedra")]\n'
                    "for a, b in _ref_reglas:\n"
                    '    assert rpsls_winner([(a, b)]) == "Jugador 1", (a, b)\n'
                    '    assert rpsls_winner([(b, a)]) == "Jugador 2", (b, a)\n'
                    'for a in ["piedra", "papel", "tijera", "lagarto", "spock"]:\n'
                    '    assert rpsls_winner([(a, a)]) == "Empate"\n'
                ),
            },
            {
                "name": "empates en el total",
                "code": (
                    'assert rpsls_winner([]) == "Empate"\n'
                    'assert rpsls_winner([("papel", "spock"), ("piedra", "papel")]) == "Empate"\n'
                ),
            },
            {
                "name": "jugadas desconocidas",
                "code": (
                    'for f in [lambda: rpsls_winner([("piedra", "pozo")]), lambda: rpsls_winner([("Piedra", "papel")])]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-marcador-de-tenis",
        "title": "El marcador de un juego de tenis",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "simulacion",
        "prompt": (
            "En un juego de tenis los puntos se cantan 0, 15, 30, 40. Gana el juego quien llega\n"
            "a 4 puntos o más con 2 de ventaja. Si los dos llegan a 3 (40-40) se dice\n"
            "**iguales**; a partir de ahí, quien gana el punto siguiente tiene **ventaja**, y si\n"
            "lo pierde se vuelve a iguales.\n"
            "\n"
            "Escribe `tennis_scores(points)` que reciba la lista de quién ganó cada punto (`1` o\n"
            "`2`) y devuelva la lista de marcadores tras cada punto:\n"
            "\n"
            '- `"15-0"`, `"30-15"`, `"40-30"`, … mientras no tengan los dos 3 puntos o más,\n'
            '  y también `"15-15"` y `"30-30"`;\n'
            '- `"Iguales"`, `"Ventaja J1"` o `"Ventaja J2"` cuando los dos tienen 3 o más;\n'
            '- `"Juego J1"` o `"Juego J2"` cuando alguien gana.\n'
            "\n"
            "Es una **máquina de estados**: guarda los puntos de cada uno y decide el texto. Si\n"
            "llega un punto después de terminar el juego, o un valor distinto de 1 y 2, lanza\n"
            "`ValueError`.\n"
            "\n"
            "Ejemplo: `tennis_scores([1, 1, 2, 1, 1])` →\n"
            '`["15-0", "30-0", "30-15", "40-15", "Juego J1"]`.\n'
        ),
        "starter_code": ("def tennis_scores(points):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "def tennis_scores(points):\n"
            '    nombres = ["0", "15", "30", "40"]\n'
            "    p = {1: 0, 2: 0}\n"
            "    salida = []\n"
            "    terminado = False\n"
            "    for ganador in points:\n"
            "        if ganador not in (1, 2) or isinstance(ganador, bool):\n"
            '            raise ValueError(f"punto inválido: {ganador!r}")\n'
            "        if terminado:\n"
            '            raise ValueError("el juego ya terminó")\n'
            "        p[ganador] += 1\n"
            "        a, b = p[1], p[2]\n"
            "        if max(a, b) >= 4 and abs(a - b) >= 2:\n"
            '            salida.append("Juego J1" if a > b else "Juego J2")\n'
            "            terminado = True\n"
            "        elif a >= 3 and b >= 3:\n"
            "            if a == b:\n"
            '                salida.append("Iguales")\n'
            "            else:\n"
            '                salida.append("Ventaja J1" if a > b else "Ventaja J2")\n'
            "        else:\n"
            '            salida.append(f"{nombres[a]}-{nombres[b]}")\n'
            "    return salida\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert tennis_scores([1, 1, 2, 1, 1]) == ["15-0", "30-0", "30-15", "40-15", "Juego J1"]\n',
            },
            {
                "name": "iguales y ventajas",
                "code": 'assert tennis_scores([1, 2, 1, 2, 1, 2, 1, 2, 2, 2]) == ["15-0", "15-15", "30-15", "30-30", "40-30", "Iguales", "Ventaja J1", "Iguales", "Ventaja J2", "Juego J2"]\n',
            },
            {
                "name": "juego en blanco y juego sin terminar",
                "code": (
                    'assert tennis_scores([2, 2, 2, 2]) == ["0-15", "0-30", "0-40", "Juego J2"]\n'
                    "assert tennis_scores([]) == []\n"
                    'assert tennis_scores([1, 1, 1, 2, 2, 2]) == ["15-0", "30-0", "40-0", "40-15", "40-30", "Iguales"]\n'
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    "for f in [lambda: tennis_scores([1, 1, 1, 1, 2]), lambda: tennis_scores([1, 3]), lambda: tennis_scores([0])]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-cambio-con-monedas",
        "title": "El cambio con monedas de pesos",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "simulacion",
        "prompt": (
            "Una máquina expendedora da el cambio con monedas colombianas de 1000, 500, 200,\n"
            "100 y 50 pesos, y tiene todas las que necesite. Escribe `make_change(price, paid)`\n"
            "que devuelva un diccionario `{moneda: cantidad}` con el cambio de `paid − price`,\n"
            "usando el **método voraz**: toma tantas monedas como quepan de la más grande, luego\n"
            "de la siguiente, y así. Incluye solo las monedas con cantidad mayor que cero.\n"
            "\n"
            "Con estas monedas el voraz siempre usa el **menor número de monedas posible** (el\n"
            "tercer test lo comprueba contra una solución por programación dinámica). Eso no\n"
            "pasa con cualquier sistema: con monedas de 1, 3 y 4, para 6 el voraz da 4 + 1 + 1 y\n"
            "lo mejor es 3 + 3.\n"
            "\n"
            "Lanza `ValueError` si `paid < price` o si algún valor no es entero no negativo\n"
            "múltiplo de 50.\n"
            "\n"
            "Ejemplo: `make_change(1350, 5000)` → `{1000: 3, 500: 1, 100: 1, 50: 1}`.\n"
        ),
        "starter_code": (
            "MONEDAS = (1000, 500, 200, 100, 50)\n"
            "\n"
            "\n"
            "def make_change(price, paid):\n"
            "    # TODO\n"
            "    pass\n"
        ),
        "reference_solution": (
            "MONEDAS = (1000, 500, 200, 100, 50)\n"
            "\n"
            "\n"
            "def make_change(price, paid):\n"
            "    for v in (price, paid):\n"
            "        if not isinstance(v, int) or isinstance(v, bool) or v < 0 or v % 50:\n"
            '            raise ValueError("los valores deben ser enteros no negativos múltiplos de 50")\n'
            "    if paid < price:\n"
            '        raise ValueError("lo pagado no alcanza")\n'
            "    resto = paid - price\n"
            "    cambio = {}\n"
            "    for m in MONEDAS:\n"
            "        n, resto = divmod(resto, m)\n"
            "        if n:\n"
            "            cambio[m] = n\n"
            "    return cambio\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert make_change(1350, 5000) == {1000: 3, 500: 1, 100: 1, 50: 1}\n",
            },
            {
                "name": "pago exacto y cambios pequeños",
                "code": (
                    "assert make_change(2000, 2000) == {}\n"
                    "assert make_change(0, 50) == {50: 1}\n"
                    "assert make_change(100, 500) == {200: 2}\n"
                ),
            },
            {
                "name": "el cambio suma lo debido y usa el mínimo de monedas",
                "code": (
                    '_ref_INF = float("inf")\n'
                    "_ref_monedas = (1000, 500, 200, 100, 50)\n"
                    "_ref_tope = 20000\n"
                    "_ref_minimo = [0] + [_ref_INF] * (_ref_tope // 50)\n"
                    "for v in range(1, _ref_tope // 50 + 1):\n"
                    "    for m in _ref_monedas:\n"
                    "        if m // 50 <= v:\n"
                    "            _ref_minimo[v] = min(_ref_minimo[v], _ref_minimo[v - m // 50] + 1)\n"
                    "for _ref_debido in range(0, _ref_tope + 1, 50):\n"
                    "    c = make_change(0, _ref_debido)\n"
                    "    assert sum(m * n for m, n in c.items()) == _ref_debido\n"
                    "    assert sum(c.values()) == _ref_minimo[_ref_debido // 50], _ref_debido\n"
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    "for f in [lambda: make_change(1000, 500), lambda: make_change(120, 500), lambda: make_change(100, 500.0), lambda: make_change(-50, 100)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-hex-y-rgb",
        "title": "Colores: hexadecimal y RGB",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "simulacion",
        "prompt": (
            "Un color en la web se escribe como `#RRGGBB`: tres bytes en hexadecimal (00 a FF)\n"
            "para rojo, verde y azul. También existe la forma corta `#RGB`, que duplica cada\n"
            "dígito (`#1AF` es `#11AAFF`). Escribe:\n"
            "\n"
            "- `hex_to_rgb(s)`: devuelve la tupla `(r, g, b)` de enteros entre 0 y 255. Acepta\n"
            "  mayúsculas o minúsculas y las dos formas.\n"
            '- `rgb_to_hex(r, g, b)`: devuelve `"#RRGGBB"` en mayúsculas, siempre con 6 dígitos\n'
            '  (usa `f"{x:02X}"`).\n'
            "\n"
            "Lanza `ValueError` si el texto no empieza con `#`, no tiene 3 o 6 dígitos\n"
            "hexadecimales, o si `r`, `g`, `b` no son enteros entre 0 y 255.\n"
            "\n"
            'Ejemplos: `hex_to_rgb("#1a2b3c")` → `(26, 43, 60)`, `rgb_to_hex(255, 0, 128)` → `"#FF0080"`.\n'
        ),
        "starter_code": (
            "def hex_to_rgb(s):\n"
            "    # TODO\n"
            "    pass\n"
            "\n"
            "\n"
            "def rgb_to_hex(r, g, b):\n"
            "    # TODO\n"
            "    pass\n"
        ),
        "reference_solution": (
            'HEX = "0123456789abcdefABCDEF"\n'
            "\n"
            "\n"
            "def hex_to_rgb(s):\n"
            '    if not isinstance(s, str) or not s.startswith("#"):\n'
            '        raise ValueError("el color debe empezar con #")\n'
            "    d = s[1:]\n"
            "    if len(d) not in (3, 6) or any(c not in HEX for c in d):\n"
            '        raise ValueError("hacen falta 3 o 6 dígitos hexadecimales")\n'
            "    if len(d) == 3:\n"
            '        d = "".join(c * 2 for c in d)\n'
            "    return tuple(int(d[k:k + 2], 16) for k in (0, 2, 4))\n"
            "\n"
            "\n"
            "def rgb_to_hex(r, g, b):\n"
            "    for x in (r, g, b):\n"
            "        if not isinstance(x, int) or isinstance(x, bool) or not 0 <= x <= 255:\n"
            '            raise ValueError("cada componente debe ser un entero entre 0 y 255")\n'
            '    return f"#{r:02X}{g:02X}{b:02X}"\n'
        ),
        "hidden_tests": [
            {
                "name": "reproduce los ejemplos",
                "code": (
                    'assert hex_to_rgb("#1a2b3c") == (26, 43, 60)\n'
                    'assert rgb_to_hex(255, 0, 128) == "#FF0080"\n'
                ),
            },
            {
                "name": "forma corta y extremos",
                "code": (
                    'assert hex_to_rgb("#1AF") == (17, 170, 255)\n'
                    'assert hex_to_rgb("#000") == (0, 0, 0)\n'
                    'assert hex_to_rgb("#FFFFFF") == (255, 255, 255)\n'
                    'assert rgb_to_hex(0, 0, 0) == "#000000"\n'
                ),
            },
            {
                "name": "ida y vuelta",
                "code": (
                    "import random\n"
                    "random.seed(14)\n"
                    "for _ in range(500):\n"
                    "    c = tuple(random.randint(0, 255) for _ in range(3))\n"
                    "    h = rgb_to_hex(*c)\n"
                    "    assert len(h) == 7 and h == h.upper() and hex_to_rgb(h) == c and hex_to_rgb(h.lower()) == c\n"
                ),
            },
            {
                "name": "valida la entrada",
                "code": (
                    'for f in [lambda: hex_to_rgb("1A2B3C"), lambda: hex_to_rgb("#1A2B"), lambda: hex_to_rgb("#GG0000"), lambda: hex_to_rgb("# 12345"), lambda: rgb_to_hex(256, 0, 0), lambda: rgb_to_hex(1.5, 0, 0)]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-evaluar-expresiones",
        "title": "Evaluar expresiones sin eval",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "hard",
        "topic": "simulacion",
        "prompt": (
            "Escribe `evaluate(expr)` que calcule una expresión aritmética escrita como texto,\n"
            "**sin usar `eval` ni `exec`**. La expresión tiene números no negativos (enteros o\n"
            "decimales con punto, como `2.5`), los operadores binarios `+ - * /`, paréntesis y\n"
            "espacios. No hay signos unarios: `-3` o `2 * -1` son errores.\n"
            "\n"
            "Devuelve el resultado **exacto** como `fractions.Fraction` (por eso\n"
            '`evaluate("0.1 + 0.2") == Fraction(3, 10)`, cosa que con `float` no se cumple).\n'
            "`*` y `/` van antes que `+` y `-`, y operadores del mismo nivel se agrupan de\n"
            "izquierda a derecha (`8 - 3 - 2 = 3`).\n"
            "\n"
            "Sugerencia: separa el texto en **tokens** y usa el **algoritmo de patio de\n"
            "maniobras** (shunting-yard) de Dijkstra con dos pilas, una de números y otra de\n"
            "operadores. Lanza `ValueError` si la expresión está mal formada (paréntesis sin\n"
            "pareja, dos operadores seguidos, caracteres raros, expresión vacía…) y deja que la\n"
            "división entre cero lance `ZeroDivisionError`.\n"
            "\n"
            'Ejemplo: `evaluate("2 * (3 + 4) - 10 / 4")` → `Fraction(23, 2)`.\n'
        ),
        "starter_code": (
            "from fractions import Fraction\n"
            "\n"
            "\n"
            "def evaluate(expr):\n"
            "    # TODO: tokens + shunting-yard\n"
            "    pass\n"
        ),
        "reference_solution": (
            "from fractions import Fraction\n"
            "\n"
            'PRECEDENCIA = {"+": 1, "-": 1, "*": 2, "/": 2}\n'
            "\n"
            "\n"
            "def _tokens(expr):\n"
            "    tokens, i = [], 0\n"
            "    while i < len(expr):\n"
            "        c = expr[i]\n"
            "        if c.isspace():\n"
            "            i += 1\n"
            '        elif c in "+-*/()":\n'
            "            tokens.append(c)\n"
            "            i += 1\n"
            '        elif c.isdigit() or c == ".":\n'
            "            j = i\n"
            '            while j < len(expr) and (expr[j].isdigit() or expr[j] == "."):\n'
            "                j += 1\n"
            "            texto = expr[i:j]\n"
            '            if texto.count(".") > 1 or texto in (".",) or texto.startswith(".") or texto.endswith("."):\n'
            '                raise ValueError(f"número mal escrito: {texto!r}")\n'
            "            tokens.append(Fraction(texto))\n"
            "            i = j\n"
            "        else:\n"
            '            raise ValueError(f"carácter no permitido: {c!r}")\n'
            "    return tokens\n"
            "\n"
            "\n"
            "def _aplicar(numeros, op):\n"
            "    if len(numeros) < 2:\n"
            '        raise ValueError("faltan operandos")\n'
            "    b, a = numeros.pop(), numeros.pop()\n"
            '    if op == "+":\n'
            "        numeros.append(a + b)\n"
            '    elif op == "-":\n'
            "        numeros.append(a - b)\n"
            '    elif op == "*":\n'
            "        numeros.append(a * b)\n"
            "    else:\n"
            "        numeros.append(a / b)\n"
            "\n"
            "\n"
            "def evaluate(expr):\n"
            "    tokens = _tokens(expr)\n"
            "    if not tokens:\n"
            '        raise ValueError("expresión vacía")\n'
            "    numeros, ops = [], []\n"
            "    espera_numero = True\n"
            "    for t in tokens:\n"
            "        if isinstance(t, Fraction):\n"
            "            if not espera_numero:\n"
            '                raise ValueError("falta un operador")\n'
            "            numeros.append(t)\n"
            "            espera_numero = False\n"
            '        elif t == "(":\n'
            "            if not espera_numero:\n"
            '                raise ValueError("falta un operador antes de (")\n'
            "            ops.append(t)\n"
            '        elif t == ")":\n'
            "            if espera_numero:\n"
            '                raise ValueError("falta un número antes de )")\n'
            '            while ops and ops[-1] != "(":\n'
            "                _aplicar(numeros, ops.pop())\n"
            "            if not ops:\n"
            '                raise ValueError("paréntesis sin pareja")\n'
            "            ops.pop()\n"
            "        else:\n"
            "            if espera_numero:\n"
            '                raise ValueError("operador sin número a la izquierda")\n'
            '            while ops and ops[-1] != "(" and PRECEDENCIA[ops[-1]] >= PRECEDENCIA[t]:\n'
            "                _aplicar(numeros, ops.pop())\n"
            "            ops.append(t)\n"
            "            espera_numero = True\n"
            "    if espera_numero:\n"
            '        raise ValueError("la expresión termina en un operador")\n'
            "    while ops:\n"
            "        op = ops.pop()\n"
            '        if op == "(":\n'
            '            raise ValueError("paréntesis sin pareja")\n'
            "        _aplicar(numeros, op)\n"
            "    if len(numeros) != 1:\n"
            '        raise ValueError("expresión mal formada")\n'
            "    return numeros[0]\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": (
                    "from fractions import Fraction\n"
                    'assert evaluate("2 * (3 + 4) - 10 / 4") == Fraction(23, 2)\n'
                ),
            },
            {
                "name": "precedencia, asociatividad y exactitud",
                "code": (
                    "from fractions import Fraction\n"
                    'assert evaluate("8 - 3 - 2") == 3\n'
                    'assert evaluate("48 / 4 / 2") == 6\n'
                    'assert evaluate("2 + 3 * 4") == 14 and evaluate("(2 + 3) * 4") == 20\n'
                    'assert evaluate("0.1 + 0.2") == Fraction(3, 10)\n'
                    'assert evaluate(" ((7)) ") == 7\n'
                    'assert isinstance(evaluate("1 / 3"), Fraction) and evaluate("1 / 3") * 3 == 1\n'
                ),
            },
            {
                "name": "coincide con la aritmética de Fraction en expresiones al azar",
                "code": (
                    "import random\n"
                    "from fractions import Fraction\n"
                    "random.seed(15)\n"
                    "def _ref_generar(prof):\n"
                    "    if prof == 0 or random.random() < 0.3:\n"
                    '        n = str(random.randint(0, 20)) if random.random() < 0.8 else f"{random.randint(0, 9)}.{random.randint(0, 99)}"\n'
                    "        return n, f\"Fraction('{n}')\"\n"
                    "    a, fa = _ref_generar(prof - 1)\n"
                    "    b, fb = _ref_generar(prof - 1)\n"
                    '    op = random.choice("+-*/")\n'
                    "    if random.random() < 0.5:\n"
                    '        return f"({a} {op} {b})", f"({fa} {op} {fb})"\n'
                    '    return f"{a} {op} {b}", f"{fa} {op} {fb}"\n'
                    "_ref_probados = 0\n"
                    "while _ref_probados < 300:\n"
                    "    _ref_texto, _ref_con_fraction = _ref_generar(4)\n"
                    "    try:\n"
                    '        _ref_esperado = eval(_ref_con_fraction, {"Fraction": Fraction})\n'
                    "    except ZeroDivisionError:\n"
                    "        try:\n"
                    "            evaluate(_ref_texto)\n"
                    "        except ZeroDivisionError:\n"
                    "            continue\n"
                    '        raise AssertionError("debía lanzar ZeroDivisionError: " + _ref_texto)\n'
                    "    assert evaluate(_ref_texto) == _ref_esperado, _ref_texto\n"
                    "    _ref_probados += 1\n"
                ),
            },
            {
                "name": "expresiones mal formadas",
                "code": (
                    'for _ref_mala in ["", "   ", "2 +", "* 3", "2 ** 3", "(1 + 2", "1 + 2)", "()", "2 (3)", "-3", "2 * -1", "1..2", "3 % 2", "abc", "1 2"]:\n'
                    "    try:\n"
                    "        evaluate(_ref_mala)\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    '        raise AssertionError(f"evaluate({_ref_mala!r}) debía lanzar ValueError")\n'
                    "try:\n"
                    '    evaluate("1 / (2 - 2)")\n'
                    "except ZeroDivisionError:\n"
                    "    pass\n"
                    "else:\n"
                    '    raise AssertionError("dividir entre cero debe lanzar ZeroDivisionError")\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-parametros-de-una-url",
        "title": "Los parámetros de una URL",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "texto-y-web",
        "prompt": (
            "Después del `?` de una URL vienen sus parámetros: `nombre=valor` separados por `&`.\n"
            "Los valores pueden venir codificados (`%C3%A1` es `á`, `+` es un espacio). Escribe\n"
            "`parse_query(url)` que devuelva un diccionario `nombre → valor` ya decodificado:\n"
            "\n"
            "- si un nombre aparece una vez, el valor es un texto;\n"
            "- si aparece varias veces, el valor es la lista de sus textos en orden;\n"
            '- un parámetro sin valor (`?debug=`) se conserva con `""`.\n'
            "\n"
            "Usa la biblioteca estándar: `urllib.parse.urlparse(url).query` y\n"
            "`urllib.parse.parse_qs(..., keep_blank_values=True)`. Una URL sin parámetros da `{}`.\n"
            "No hace falta conexión a internet: solo se analiza el texto.\n"
            "\n"
            'Ejemplo: `parse_query("https://pycode.dev/buscar?q=python+b%C3%A1sico&nivel=1&tag=a&tag=b")`\n'
            '→ `{"q": "python básico", "nivel": "1", "tag": ["a", "b"]}`.\n'
        ),
        "starter_code": ("def parse_query(url):\n" "    # TODO\n" "    pass\n"),
        "reference_solution": (
            "from urllib.parse import urlparse, parse_qs\n"
            "\n"
            "\n"
            "def parse_query(url):\n"
            "    valores = parse_qs(urlparse(url).query, keep_blank_values=True)\n"
            "    return {k: v[0] if len(v) == 1 else v for k, v in valores.items()}\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert parse_query("https://pycode.dev/buscar?q=python+b%C3%A1sico&nivel=1&tag=a&tag=b") == {"q": "python básico", "nivel": "1", "tag": ["a", "b"]}\n',
            },
            {
                "name": "sin parámetros y con valores vacíos",
                "code": (
                    'assert parse_query("https://pycode.dev/") == {}\n'
                    'assert parse_query("https://pycode.dev/x?debug=&n=2") == {"debug": "", "n": "2"}\n'
                ),
            },
            {
                "name": "decodifica y respeta el fragmento",
                "code": (
                    'assert parse_query("http://a.b/c?x=%2B1%20y%26z#parte?no=1") == {"x": "+1 y&z"}\n'
                    'assert parse_query("http://a.b/c?x=1&x=2&x=3") == {"x": ["1", "2", "3"]}\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-enlaces-de-un-html",
        "title": "Los enlaces de una página HTML",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "texto-y-web",
        "prompt": (
            "Recibes el código HTML de una página como texto (sin descargar nada). Escribe\n"
            "`extract_links(html)` que devuelva la lista de los valores `href` de las etiquetas\n"
            "`<a>`, **sin repetir** y en el orden en que aparecen por primera vez. Ignora las\n"
            "`<a>` sin `href` y los `href` vacíos.\n"
            "\n"
            "Usa `html.parser.HTMLParser`: crea una subclase y define\n"
            "`handle_starttag(self, tag, attrs)`; `tag` llega en minúsculas y `attrs` es una\n"
            "lista de pares `(nombre, valor)`. El analizador también decodifica entidades como\n"
            "`&amp;` dentro de los atributos. No uses expresiones regulares para leer HTML.\n"
            "\n"
            'Ejemplo: `extract_links(\'<p><a href="/a">A</a> <A HREF="/b">B</A> <a href="/a">otra</a></p>\')`\n'
            '→ `["/a", "/b"]`.\n'
        ),
        "starter_code": (
            "from html.parser import HTMLParser\n"
            "\n"
            "\n"
            "def extract_links(html):\n"
            "    # TODO: define una subclase de HTMLParser\n"
            "    pass\n"
        ),
        "reference_solution": (
            "from html.parser import HTMLParser\n"
            "\n"
            "\n"
            "class _Enlaces(HTMLParser):\n"
            "    def __init__(self):\n"
            "        super().__init__()\n"
            "        self.enlaces = []\n"
            "\n"
            "    def handle_starttag(self, tag, attrs):\n"
            '        if tag == "a":\n'
            '            href = dict(attrs).get("href")\n'
            "            if href and href not in self.enlaces:\n"
            "                self.enlaces.append(href)\n"
            "\n"
            "\n"
            "def extract_links(html):\n"
            "    p = _Enlaces()\n"
            "    p.feed(html)\n"
            "    p.close()\n"
            "    return p.enlaces\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert extract_links(\'<p><a href="/a">A</a> <A HREF="/b">B</A> <a href="/a">otra</a></p>\') == ["/a", "/b"]\n',
            },
            {
                "name": "ignora anclas sin href y otras etiquetas",
                "code": (
                    '_ref_html = \'<a name="x">x</a><a href="">vacío</a><link href="/estilo.css"><img src="/i.png"><a href="https://pycode.dev/?a=1&amp;b=2">c</a>\'\n'
                    'assert extract_links(_ref_html) == ["https://pycode.dev/?a=1&b=2"]\n'
                ),
            },
            {
                "name": "una página sin enlaces y HTML desordenado",
                "code": (
                    'assert extract_links("<html><body><p>Hola</p></body></html>") == []\n'
                    'assert extract_links("<div><a href=/sin-comillas>x</div><a class=b href=\\"/y\\">") == ["/sin-comillas", "/y"]\n'
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-estadisticas-de-un-texto",
        "title": "Estadísticas de un texto",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "medium",
        "topic": "texto-y-web",
        "prompt": (
            "Escribe `text_stats(text)` que devuelva un diccionario con:\n"
            "\n"
            '- `"palabras"`: cuántas palabras hay. Una palabra es una secuencia máxima de\n'
            '  letras (incluidas las tildes y la ñ): usa `re.findall(r"[^\\W\\d_]+", text)`, que\n'
            "  toma los caracteres de palabra que no son dígitos ni `_`.\n"
            '- `"oraciones"`: cuántos tramos con al menos una palabra quedan al partir el texto\n'
            "  por `.`, `!` o `?` (uno o más seguidos).\n"
            '- `"longitud_media"`: la longitud media de las palabras, redondeada a 2 decimales.\n'
            '- `"mas_larga"`: la palabra más larga tal como aparece; si hay empate, la primera.\n'
            "\n"
            "Si el texto no tiene palabras, lanza `ValueError`.\n"
            "\n"
            'Ejemplo: `text_stats("Hola, mundo. ¿Cómo estás?")` →\n'
            '`{"palabras": 4, "oraciones": 2, "longitud_media": 4.5, "mas_larga": "mundo"}`.\n'
        ),
        "starter_code": (
            "import re\n"
            "\n"
            "\n"
            "def text_stats(text):\n"
            "    # TODO\n"
            "    pass\n"
        ),
        "reference_solution": (
            "import re\n"
            "\n"
            'PALABRA = re.compile(r"[^\\W\\d_]+")\n'
            "\n"
            "\n"
            "def text_stats(text):\n"
            "    palabras = PALABRA.findall(text)\n"
            "    if not palabras:\n"
            '        raise ValueError("el texto no tiene palabras")\n'
            '    oraciones = sum(1 for tramo in re.split(r"[.!?]+", text) if PALABRA.search(tramo))\n'
            "    mas_larga = max(palabras, key=len)\n"
            "    return {\n"
            '        "palabras": len(palabras),\n'
            '        "oraciones": oraciones,\n'
            '        "longitud_media": round(sum(map(len, palabras)) / len(palabras), 2),\n'
            '        "mas_larga": mas_larga,\n'
            "    }\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": 'assert text_stats("Hola, mundo. ¿Cómo estás?") == {"palabras": 4, "oraciones": 2, "longitud_media": 4.5, "mas_larga": "mundo"}\n',
            },
            {
                "name": "números, guiones bajos y signos repetidos",
                "code": (
                    'r = text_stats("En 2027 hay 3 cursos_nuevos!!! ¿Te animas? Sí...")\n'
                    'assert r == {"palabras": 7, "oraciones": 3, "longitud_media": 3.86, "mas_larga": "cursos"}, r\n'
                ),
            },
            {
                "name": "la ñ y las tildes son letras y gana la primera más larga",
                "code": (
                    'r = text_stats("La cigüeña voló sobre el ñandú")\n'
                    'assert r["palabras"] == 6 and r["mas_larga"] == "cigüeña" and r["oraciones"] == 1\n'
                    'assert text_stats("sol mar")["mas_larga"] == "sol"\n'
                ),
            },
            {
                "name": "sin palabras lanza ValueError",
                "code": (
                    'for f in [lambda: text_stats("123 ... ?!"), lambda: text_stats("")]:\n'
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
    {
        "slug": "pycode-retos-logica-generador-congruencial",
        "title": "Un generador de números pseudoaleatorios",
        "source_path": "retos_nuevos/retos_nuevos.py",
        "difficulty": "easy",
        "topic": "simulacion",
        "prompt": (
            'Los números "aleatorios" del computador salen de una fórmula: son\n'
            "**pseudoaleatorios** y, con la misma semilla, se repiten. El más sencillo es el\n"
            "**generador congruencial lineal**:\n"
            "\n"
            "`x₀ = semilla`,  `xₖ₊₁ = (a · xₖ + c) mod m`.\n"
            "\n"
            "Escribe `lcg(seed, n, a=1103515245, c=12345, m=2**31)` que devuelva la lista de los\n"
            "`n` valores siguientes a la semilla: `[x₁, x₂, …, xₙ]`. Lanza `ValueError` si `m`\n"
            "no es positivo, si la semilla no está entre 0 y `m − 1` o si `n` es negativo.\n"
            "\n"
            "Con parámetros pequeños se ve el ciclo: con `a = 5`, `c = 3`, `m = 16` la sucesión\n"
            "pasa por los 16 valores antes de repetirse (el teorema de Hull y Dobell dice cuándo\n"
            "ocurre esto: `c` y `m` coprimos, `a − 1` divisible por todos los primos que dividen\n"
            "a `m`, y por 4 si 4 divide a `m`).\n"
            "\n"
            "Ejemplo: `lcg(1, 4, a=5, c=3, m=16)` → `[8, 11, 10, 5]`.\n"
        ),
        "starter_code": (
            "def lcg(seed, n, a=1103515245, c=12345, m=2**31):\n"
            "    # TODO\n"
            "    pass\n"
        ),
        "reference_solution": (
            "def lcg(seed, n, a=1103515245, c=12345, m=2**31):\n"
            "    if m <= 0:\n"
            '        raise ValueError("m debe ser positivo")\n'
            "    if not 0 <= seed < m:\n"
            '        raise ValueError("la semilla debe estar entre 0 y m - 1")\n'
            "    if n < 0:\n"
            '        raise ValueError("n no puede ser negativo")\n'
            "    salida, x = [], seed\n"
            "    for _ in range(n):\n"
            "        x = (a * x + c) % m\n"
            "        salida.append(x)\n"
            "    return salida\n"
        ),
        "hidden_tests": [
            {
                "name": "reproduce el ejemplo",
                "code": "assert lcg(1, 4, a=5, c=3, m=16) == [8, 11, 10, 5]\n",
            },
            {
                "name": "misma semilla, misma sucesión, con los parámetros por defecto",
                "code": (
                    "assert lcg(0, 3) == [12345, (1103515245 * 12345 + 12345) % 2**31, (1103515245 * ((1103515245 * 12345 + 12345) % 2**31) + 12345) % 2**31]\n"
                    "assert lcg(42, 50) == lcg(42, 50) and lcg(42, 0) == []\n"
                    "assert all(0 <= x < 2**31 for x in lcg(7, 1000))\n"
                ),
            },
            {
                "name": "con a = 5, c = 3, m = 16 recorre los 16 valores",
                "code": (
                    "v = lcg(0, 16, a=5, c=3, m=16)\n"
                    "assert sorted(v) == list(range(16)) and v[-1] == 0\n"
                    "assert lcg(0, 32, a=5, c=3, m=16)[16:] == v\n"
                ),
            },
            {
                "name": "valida los argumentos",
                "code": (
                    "for f in [lambda: lcg(-1, 3), lambda: lcg(16, 3, a=5, c=3, m=16), lambda: lcg(0, -1), lambda: lcg(0, 3, m=0)]:\n"
                    "    try:\n"
                    "        f()\n"
                    "    except ValueError:\n"
                    "        pass\n"
                    "    else:\n"
                    "        raise AssertionError('debía lanzar ValueError')\n"
                ),
            },
        ],
    },
]


async def seed_logica_retos(db: AsyncSession) -> int:
    """Sincroniza los retos de logica (idempotente por slug)."""
    return await sincronizar_retos(db, LOGICA_RETOS, LOGICA_SOURCE)


async def sincronizar_retos(db: AsyncSession, retos: list[dict], source: str) -> int:
    """Sincroniza en la base una lista de retos de una misma fuente.

    Inserta los que falten, al final del orden, y actualiza el contenido de los
    existentes conservando su id y su `order_index`. Devuelve cuantos inserto.
    """
    max_order = await db.execute(select(func.max(CodingChallenge.order_index)))
    order_index = (max_order.scalar_one_or_none() or 0) + 1

    inserted = 0
    cambios = False
    for reto in retos:
        campos = {k: v for k, v in reto.items() if k != "slug"}
        campos["source"] = source
        campos["hidden_tests"] = list(reto["hidden_tests"])
        existing = await db.execute(
            select(CodingChallenge).where(CodingChallenge.slug == reto["slug"])
        )
        challenge = existing.scalar_one_or_none()
        if challenge is None:
            db.add(
                CodingChallenge(slug=reto["slug"], order_index=order_index, **campos)
            )
            order_index += 1
            inserted += 1
            cambios = True
            continue
        for campo, valor in campos.items():
            if getattr(challenge, campo) != valor:
                setattr(challenge, campo, valor)
                cambios = True

    if cambios:
        await db.commit()

    return inserted
