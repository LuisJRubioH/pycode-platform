"""La ruta de Lógica en el seed es la que se entregó y se revisó.

Cada lección se escribió y comprobó fuera del repo (`docs/staging`, que no se
versiona) con un generador que ejecuta el pseudocódigo. Aquí se guarda la
huella de cada texto y de cada práctica. Si cambias una lección a propósito,
regenera las huellas desde `backend/`:

    python -m tests.test_ruta_logica
"""

import hashlib
import json
import unicodedata
from pathlib import Path

import pytest

from app.services.lesson_seed import LESSON_TEMPLATES

HUELLAS = Path(__file__).parent / "data" / "ruta_logica_huellas.json"
PAQUETE = Path(__file__).parents[2] / "docs/staging/refuerzo/fundamentos/ampliado"
CAMPOS = ("description", "instructions", "exercise_type", "spec", "answer_key")
# Se aparta del paquete en la ortografía (ver `_sin_tildes`) y en las menciones
# con la numeración vieja.
CORRECCIONES = {
    "de la leccion 9": "de «Algoritmos clásicos»",
    "de la lección 8": "de «Arreglos y recorridos»",
}
LECCIONES = [t for t in LESSON_TEMPLATES if t.track == "track-0"]


def _corregido(valor):
    if not isinstance(valor, str):
        return valor
    for viejo, nuevo in CORRECCIONES.items():
        valor = valor.replace(viejo, nuevo)
    return valor


def _sin_tildes(valor):
    """El paquete es anterior a la corrección ortográfica: aquí no cuentan las
    tildes ni los signos de apertura. El texto exacto lo fijan las huellas."""
    if isinstance(valor, dict):
        return {_sin_tildes(k): _sin_tildes(v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [_sin_tildes(v) for v in valor]
    if not isinstance(valor, str):
        return valor
    letras = unicodedata.normalize("NFD", valor)
    return "".join(c for c in letras if not unicodedata.combining(c) and c not in "¿¡")


def _huella(valor) -> str:
    texto = json.dumps(valor, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:16]


def _huellas() -> dict:
    return {
        t.title: {
            "contenido": _huella(t.content),
            "practicas": {
                e.title: _huella([getattr(e, c) for c in CAMPOS]) for e in t.exercises
            },
        }
        for t in LECCIONES
    }


def test_la_ruta_tiene_37_lecciones_y_252_practicas():
    assert len(LECCIONES) == 37
    assert sum(len(t.exercises) for t in LECCIONES) == 252


def test_cada_leccion_pide_la_anterior():
    anterior: list[str] = []
    for t in sorted(LECCIONES, key=lambda t: t.order):
        assert t.prerequisites_titles == anterior, t.title
        anterior = [t.title]


def test_textos_y_practicas_no_cambian_sin_querer():
    esperado = json.loads(HUELLAS.read_text("utf-8"))
    actual = _huellas()
    assert list(actual) == list(esperado)
    for titulo, leccion in esperado.items():
        assert actual[titulo] == leccion, titulo


@pytest.mark.skipif(not PAQUETE.exists(), reason="el paquete no se versiona")
def test_coincide_campo_por_campo_con_el_paquete():
    integracion = json.loads((PAQUETE / "integracion_logica.json").read_text("utf-8"))
    for t, datos in zip(LECCIONES, integracion["lecciones"], strict=True):
        base = PAQUETE / datos["carpeta"]
        texto = (base / f"{datos['carpeta']}_contenido.md").read_text("utf-8")
        ejercicios = json.loads(
            (base / f"{datos['carpeta']}_ejercicios.json").read_text("utf-8")
        )["ejercicios"]
        assert t.title == datos["titulo_final_propuesto"]
        assert _sin_tildes(t.content) == _sin_tildes(_corregido(texto)), t.title
        assert _sin_tildes([e.title for e in t.exercises]) == _sin_tildes(
            [e["title"] for e in ejercicios]
        )
        for e, dado in zip(t.exercises, ejercicios, strict=True):
            for campo in CAMPOS:
                assert _sin_tildes(getattr(e, campo)) == _sin_tildes(
                    _corregido(dado[campo])
                ), f"{t.title}/{e.title}: {campo}"


if __name__ == "__main__":
    HUELLAS.write_text(
        json.dumps(_huellas(), ensure_ascii=False, indent=1) + "\n", "utf-8"
    )
