"""
Comparación de respuestas de puzzles.

Si la salida esperada y la respuesta son literales de Python (dict, list,
tuple, set, str, números) se comparan por valor: comillas simples o dobles y
espacios dan igual. Se exige el mismo tipo y el mismo orden, así que `5` no
vale por `5.0` ni `1` por `True`. Nunca se usa `eval`.
"""

import ast

MAX_LITERAL = 2000
_NO_LITERAL = object()


def _literal(texto: str):
    if len(texto) > MAX_LITERAL:
        return _NO_LITERAL
    try:
        return ast.literal_eval(texto)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return _NO_LITERAL


def _forma(valor):
    """Representación que distingue tipos y conserva el orden."""
    if isinstance(valor, dict):
        return ("dict", [(_forma(k), _forma(v)) for k, v in valor.items()])
    if isinstance(valor, (list, tuple)):
        return (type(valor).__name__, [_forma(v) for v in valor])
    if isinstance(valor, (set, frozenset)):
        return ("set", sorted((_forma(v) for v in valor), key=repr))
    return (type(valor).__name__, valor)


def _par_literal(respuesta: str, esperada: str):
    """(valor_respuesta, valor_esperado) o None si no procede comparar por valor."""
    a, b = _literal(respuesta), _literal(esperada)
    if a is _NO_LITERAL or b is _NO_LITERAL:
        return None
    # "1, 2" es un literal (tupla), pero no es la salida "(1, 2)".
    abre_a, abre_b = respuesta[:1] in "[{(", esperada[:1] in "[{("
    if abre_a != abre_b:
        return None
    return a, b


def _linea_coincide(respuesta: str, esperada: str) -> bool:
    respuesta, esperada = respuesta.strip(), esperada.strip()
    if respuesta == esperada:
        return True
    par = _par_literal(respuesta, esperada)
    return par is not None and _forma(par[0]) == _forma(par[1])


def _lineas(texto: str) -> list[str]:
    return texto.replace("\r\n", "\n").strip().split("\n")


def respuesta_correcta(respuesta: str, esperada: str) -> bool:
    respuesta, esperada = respuesta.strip(), esperada.strip()
    if _linea_coincide(respuesta, esperada):
        return True
    dadas, buenas = _lineas(respuesta), _lineas(esperada)
    return len(dadas) == len(buenas) and all(map(_linea_coincide, dadas, buenas))


def _fallo_en_dict(dado: dict, bueno: dict) -> str:
    """Nombra la clave que falla, sin mostrar ningun valor."""
    dadas = {repr(_forma(k)): (k, v) for k, v in dado.items()}
    buenas = {repr(_forma(k)): (k, v) for k, v in bueno.items()}
    # Primero la que sobra: la escribio el alumno y no revela nada.
    for marca, (clave, _) in dadas.items():
        if marca not in buenas:
            return f"Sobra la clave {clave!r}."
    for marca, (clave, _) in buenas.items():
        if marca not in dadas:
            return f"Falta la clave {clave!r}."
    for marca, (clave, valor) in buenas.items():
        if _forma(dadas[marca][1]) != _forma(valor):
            return f"El valor de {clave!r} no coincide."
    return "El orden de las claves no coincide."


def describir_fallo(respuesta: str, esperada: str) -> str:
    """Dice dónde está la diferencia sin mostrar el valor esperado."""
    dadas, buenas = _lineas(respuesta), _lineas(esperada)
    if len(buenas) > 1 or len(dadas) > 1:
        for n, (dada, buena) in enumerate(zip(dadas, buenas), start=1):
            if not _linea_coincide(dada, buena):
                return f"La línea {n} de tu salida no coincide."
        return "El número de líneas de tu salida no coincide."

    par = _par_literal(respuesta.strip(), esperada.strip())
    if par is None:
        if esperada.strip()[:1] in "[{(":
            return (
                "Revisa la escritura: corchetes o llaves, comas, comillas y dos puntos."
            )
        return "Tu salida no coincide."

    dada, buena = par
    if type(dada) is not type(buena):
        return "El tipo de dato de tu salida no coincide."
    if isinstance(buena, dict):
        return _fallo_en_dict(dada, buena)
    if isinstance(buena, (list, tuple)):
        for n, (a, b) in enumerate(zip(dada, buena), start=1):
            if _forma(a) != _forma(b):
                return f"El elemento {n} no coincide."
        return "El número de elementos no coincide."
    return "Tu salida no coincide."
