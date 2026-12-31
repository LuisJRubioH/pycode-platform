"""
Referencia de Python: un JSON por tema en `app/data/referencia/`, sin tablas.

Se carga una vez y se valida al arrancar: un enlace o un grupo roto detiene el
arranque en vez de llegar al alumno.
"""

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

CARPETA = Path(__file__).resolve().parents[1] / "data" / "referencia"
# Lista fija, que tambien da el orden del panel: en la carpeta puede haber otros
# JSON que no son temas.
TEMAS = (
    "tipos-y-operadores",
    "cadenas",
    "listas",
    "tuplas",
    "conjuntos",
    "diccionarios",
    "funciones-integradas",
    "control-y-funciones",
    "pythonica",
    "iteradores",
    "errores",
    "clases",
    "biblioteca-estandar",
    "numpy",
)
PYTHON = "Python"
CIENCIA_DE_DATOS = "Python para ciencia de datos"
TEMAS_DE_CIENCIA_DE_DATOS = frozenset({"numpy"})

CAMPOS_EJERCICIO = {"titulo", "enunciado", "inicial", "solucion", "tests"}


class ReferenciaInvalida(ValueError):
    """Un archivo de la referencia esta mal armado."""


def _ejercicios(grupo: dict) -> list:
    """Los ejercicios de un grupo: puede traer uno, una lista o ninguno."""
    ejercicio = grupo.get("ejercicio")
    if ejercicio is None:
        return []
    return ejercicio if isinstance(ejercicio, list) else [ejercicio]


def bloque_de(tema: str) -> str:
    """Bloque del panel en el que va un tema."""
    return CIENCIA_DE_DATOS if tema in TEMAS_DE_CIENCIA_DE_DATOS else PYTHON


def validar_tema(nombre: str, datos: dict) -> None:
    """Comprueba slugs, `ver_tambien`, grupos y ejercicios de un tema."""

    def exigir(condicion: bool, problema: str) -> None:
        if not condicion:
            raise ReferenciaInvalida(f"{nombre}: {problema}")

    exigir(datos["tema"]["slug"] == nombre, "tema.slug no coincide con el archivo")

    slugs = [e["slug"] for e in datos["entradas"]]
    exigir(len(slugs) == len(set(slugs)), "hay slugs repetidos")

    for entrada in datos["entradas"]:
        for destino in entrada["ver_tambien"]:
            exigir(
                destino in slugs,
                f"{entrada['slug']}: ver_tambien '{destino}' no existe",
            )

    agrupadas = [slug for g in datos["grupos"] for slug in g["entradas"]]
    for slug in agrupadas:
        exigir(slug in slugs, f"un grupo nombra '{slug}', que no existe")
    exigir(
        sorted(agrupadas) == sorted(slugs),
        "cada entrada debe estar en exactamente un grupo",
    )

    paquetes = datos.get("paquetes", [])
    exigir(
        isinstance(paquetes, list) and all(isinstance(p, str) for p in paquetes),
        "paquetes debe ser una lista de nombres",
    )
    for grupo in datos["grupos"]:
        for ejercicio in _ejercicios(grupo):
            exigir(
                isinstance(ejercicio, dict)
                and set(ejercicio) == CAMPOS_EJERCICIO
                and all(isinstance(v, str) and v.strip() for v in ejercicio.values()),
                f"un ejercicio de '{grupo['titulo']}' necesita "
                f"{sorted(CAMPOS_EJERCICIO)}",
            )


def _slug_ejercicio(titulo: str) -> str:
    plano = unicodedata.normalize("NFD", titulo).encode("ascii", "ignore").decode()
    return "ejercicio-" + re.sub(r"[^a-z0-9]+", "-", plano.lower()).strip("-")


def preparar_tema(datos: dict) -> tuple[dict, dict[str, str]]:
    """El tema como lo ve el alumno y, aparte, la solucion de cada ejercicio.

    Los ejercicios de un grupo pasan a ser sus ultimas entradas: asi tienen pagina,
    enlace, buscador y Anterior/Siguiente como cualquier otra.
    """
    entradas, grupos, soluciones = list(datos["entradas"]), [], {}
    for grupo in datos["grupos"]:
        slugs = list(grupo["entradas"])
        for ejercicio in _ejercicios(grupo):
            titulo = ejercicio["titulo"]
            slug = _slug_ejercicio(titulo)
            slugs.append(slug)
            soluciones[slug] = ejercicio["solucion"]
            entradas.append(
                {
                    "slug": slug,
                    "tipo": "ejercicio",
                    "titulo": f"Ejercicio: {titulo[0].lower()}{titulo[1:]}",
                    "resumen": ejercicio["enunciado"],
                    "ejercicio": {
                        "inicial": ejercicio["inicial"],
                        "tests": ejercicio["tests"],
                    },
                    "firma": "",
                    "parametros": [],
                    "devuelve": "",
                    "desde": "",
                    "costo": "",
                    "ejemplos": [],
                    "notas": [],
                    "ver_tambien": [],
                    "usado_en": [],
                }
            )
        grupos.append({"titulo": grupo["titulo"], "entradas": slugs})
    visible = {k: v for k, v in datos.items() if k != "cobertura"}
    return visible | {"entradas": entradas, "grupos": grupos}, soluciones


@lru_cache
def _cargar() -> tuple[dict[str, dict], dict[str, dict[str, str]]]:
    referencia, soluciones = {}, {}
    for nombre in TEMAS:
        datos = json.loads((CARPETA / f"{nombre}.json").read_text(encoding="utf-8"))
        validar_tema(nombre, datos)
        referencia[nombre], soluciones[nombre] = preparar_tema(datos)
        # Otra vez, ya con los ejercicios: su slug no puede repetir uno que exista.
        validar_tema(nombre, referencia[nombre])
    return referencia, soluciones


def obtener_referencia() -> dict[str, dict]:
    """Temas validados, por slug. Se leen del disco solo la primera vez."""
    return _cargar()[0]


def obtener_solucion(tema: str, entrada: str) -> str | None:
    """Solucion de un ejercicio, o `None` si no existe."""
    return _cargar()[1].get(tema, {}).get(entrada)
