"""
Referencia de Python: un JSON por tema en `app/data/referencia/`, sin tablas.

Se carga una vez y se valida al arrancar: un enlace o un grupo roto detiene el
arranque en vez de llegar al alumno.
"""

import json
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
    "iteradores",
    "errores",
    "clases",
    "biblioteca-estandar",
)


class ReferenciaInvalida(ValueError):
    """Un archivo de la referencia esta mal armado."""


def validar_tema(nombre: str, datos: dict) -> None:
    """Comprueba slugs, `ver_tambien` y grupos de un tema."""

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


@lru_cache
def obtener_referencia() -> dict[str, dict]:
    """Temas validados, por slug. Se leen del disco solo la primera vez."""
    referencia = {}
    for nombre in TEMAS:
        datos = json.loads((CARPETA / f"{nombre}.json").read_text(encoding="utf-8"))
        validar_tema(nombre, datos)
        referencia[nombre] = datos
    return referencia
