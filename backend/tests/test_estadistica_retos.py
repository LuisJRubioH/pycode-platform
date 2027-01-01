"""Lecciones, retos y proyectos de la ruta Estadistica (tareas E1 a E4).

Que la solucion apruebe y el starter no lo comprueba
`scripts/check_hidden_tests_triviales.py`.
"""

import pytest
from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.challenge import CodingChallenge
from app.services.capstone_seed import CAPSTONES
from app.services.estadistica_retos import (
    BAYESIANA_RETOS,
    BAYESIANA_SOURCE,
    ESTADISTICA_RETOS,
    ESTADISTICA_SOURCE,
    INFERENCIA_RETOS,
    INFERENCIA_SOURCE,
    PROBABILIDAD_RETOS,
    PROBABILIDAD_SOURCE,
    seed_estadistica_retos,
)
from app.services.lesson_seed import LESSON_TEMPLATES

RETOS = [*ESTADISTICA_RETOS, *PROBABILIDAD_RETOS, *INFERENCIA_RETOS, *BAYESIANA_RETOS]
PROYECTO = "estadistica-descriptiva-proyecto-rendimiento-portugues"


async def _sembrar() -> int:
    async with async_session_maker() as session:
        return await seed_estadistica_retos(session)


async def _filas() -> dict[str, CodingChallenge]:
    async with async_session_maker() as session:
        filas = await session.execute(
            select(CodingChallenge).where(
                CodingChallenge.source.in_(
                    [
                        ESTADISTICA_SOURCE,
                        PROBABILIDAD_SOURCE,
                        INFERENCIA_SOURCE,
                        BAYESIANA_SOURCE,
                    ]
                )
            )
        )
        return {f.slug: f for f in filas.scalars().all()}


def test_los_cursos_tienen_sus_lecciones_encadenadas_y_en_orden():
    cursos = [
        ("track-7", "Descriptiva", 10, 43),
        ("track-8", "Probabilidad", 11, 51),
        ("track-9", "Inferencia", 16, 66),
        ("track-10", "Bayesiana", 10, 36),
    ]
    previas = [
        "NumPy 2 · Operar con arrays: vectorización, agregaciones y broadcasting",
        "Pandas esencial: Series, DataFrame e indexing",
        "Visualización 1: matplotlib esencial",
    ]
    orden = max(
        t.order for t in LESSON_TEMPLATES if t.track not in {c[0] for c in cursos}
    )
    for track, nombre, n_lecciones, n_ejercicios in cursos:
        lecciones = [t for t in LESSON_TEMPLATES if t.track == track]
        assert [t.title.split(" · ")[0] for t in lecciones] == [
            f"{nombre} {n}" for n in range(1, n_lecciones + 1)
        ]
        ejercicios = [e for t in lecciones for e in t.exercises]
        assert len(ejercicios) == n_ejercicios
        assert all(e.section_anchor and e.hidden_tests for e in ejercicios)
        for t in lecciones:
            if t.title.startswith("Bayesiana 1 "):
                # No hace falta el curso de Inferencia entero.
                previas = [
                    "Probabilidad 11 · Las distribuciones χ², t y F",
                    "Inferencia 6 · Lógica de las pruebas de hipótesis",
                ]
            assert t.prerequisites_titles == previas
            assert t.order > orden
            previas, orden = [t.title], t.order


@pytest.mark.asyncio
async def test_seed_idempotente_y_conserva_el_id():
    await _sembrar()
    antes = await _filas()
    assert set(antes) == {r["slug"] for r in RETOS}
    assert len(antes) == 32

    slug = RETOS[0]["slug"]
    async with async_session_maker() as session:
        (await session.get(CodingChallenge, antes[slug].id)).title = "viejo"
        await session.commit()
    assert await _sembrar() == 0

    despues = await _filas()
    assert {s: f.id for s, f in despues.items()} == {s: f.id for s, f in antes.items()}
    for reto in RETOS:
        for campo, valor in reto.items():
            assert getattr(despues[reto["slug"]], campo) == valor, campo


@pytest.mark.asyncio
async def test_la_api_no_muestra_la_solucion_del_reto(client, auth_headers):
    await _sembrar()
    fila = next(iter((await _filas()).values()))
    r = await client.get(f"/api/v1/challenges/{fila.id}", headers=auth_headers)
    assert r.status_code == 200
    assert "reference_solution" not in r.text
    assert "hidden_tests" not in r.json()


def test_el_proyecto_lleva_sus_datos_y_la_atribucion():
    proyecto = next(c for c in CAPSTONES if c["slug"] == PROYECTO)
    archivos = {f["path"]: f for f in proyecto["starter_files"]}
    assert {ruta for ruta, f in archivos.items() if f["editable"]} == {
        "analisis.py",
        "conclusiones.md",
    }
    # 649 estudiantes y el encabezado.
    assert archivos["estudiantes_portugues.csv"]["content"].count("\n") == 650
    assert "CC BY 4.0" in archivos["LEEME_datos.md"]["content"]
    assert len(proyecto["hidden_tests"]) == 11


def test_el_proyecto_de_probabilidad_se_simula_sin_datos():
    proyecto = next(
        c for c in CAPSTONES if c["slug"] == "probabilidad-proyecto-servicio-tecnico"
    )
    assert proyecto["track"] == "track-8"
    assert [(f["path"], f["editable"]) for f in proyecto["starter_files"]] == [
        ("analisis.py", True),
        ("conclusiones.md", True),
    ]
    assert len(proyecto["requirements"]) == 12
    assert len(proyecto["hidden_tests"]) == 11


@pytest.mark.parametrize(
    "slug, track, n_tests",
    [
        ("inferencia-proyecto-rendimiento-matematicas", "track-9", 12),
        ("bayesiana-proyecto-rendimiento-matematicas", "track-10", 11),
    ],
)
def test_los_proyectos_de_matematicas_llevan_datos_y_atribucion(slug, track, n_tests):
    proyecto = next(c for c in CAPSTONES if c["slug"] == slug)
    assert proyecto["track"] == track
    archivos = {f["path"]: f for f in proyecto["starter_files"]}
    assert {ruta for ruta, f in archivos.items() if f["editable"]} == {
        "analisis.py",
        "conclusiones.md",
    }
    # 395 estudiantes y el encabezado.
    assert archivos["estudiantes_matematicas.csv"]["content"].count("\n") == 396
    assert "CC BY 4.0" in archivos["LEEME_datos.md"]["content"]
    assert len(proyecto["hidden_tests"]) == n_tests
