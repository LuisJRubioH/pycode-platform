"""Cada puzzle sembrado tiene dos pistas que no dicen la respuesta."""

from app.services.generated_bank import _PUZZLE_CATALOG, CURATED_SOURCE
from app.services.puzzle_hints import PUZZLE_HINTS
from app.services.puzzle_seed import CORE_PUZZLES, INTERVIEW_PUZZLES


def _puzzles() -> dict[str, str]:
    salidas = {p["slug"]: p["correct_output"] for p in CORE_PUZZLES + INTERVIEW_PUZZLES}
    for category, puzzles in _PUZZLE_CATALOG:
        for p in puzzles:
            salidas[f"{CURATED_SOURCE}-{category}-{p.slug_suffix}"] = p.correct_output
    return salidas


def test_todos_tienen_dos_pistas():
    faltan = [slug for slug in _puzzles() if len(PUZZLE_HINTS.get(slug, ())) != 2]
    assert not faltan
    assert all(pista.strip() for par in PUZZLE_HINTS.values() for pista in par)


def test_las_pistas_no_contienen_la_salida():
    fugas = [
        slug
        for slug, salida in _puzzles().items()
        if len(salida.strip()) >= 4
        and any(salida.strip() in pista for pista in PUZZLE_HINTS.get(slug, ()))
    ]
    assert not fugas
