"""Lecciones, retos y proyectos de la ruta Estadistica (tareas E1 a E3).

Que la solucion apruebe y el starter no lo comprueba
`scripts/check_hidden_tests_triviales.py`.
"""

import pytest
from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.challenge import CodingChallenge
from app.services.capstone_seed import CAPSTONES
from app.services.estadistica_retos import (
    ESTADISTICA_RETOS,
    ESTADISTICA_SOURCE,
    INFERENCIA_RETOS,
    INFERENCIA_SOURCE,
    PROBABILIDAD_RETOS,
    PROBABILIDAD_SOURCE,
    seed_estadistica_retos,
)
from app.services.lesson_seed import LESSON_TEMPLATES

RETOS = [*ESTADISTICA_RETOS, *PROBABILIDAD_RETOS, *INFERENCIA_RETOS]
PROYECTO = "estadistica-descriptiva-proyecto-rendimiento-portugues"


async def _sembrar() -> int:
    async with async_session_maker() as session:
        return await seed_estadistica_retos(session)


async def _filas() -> dict[str, CodingChallenge]:
    async with async_session_maker() as session:
        filas = await session.execute(
            select(CodingChallenge).where(
                CodingChallenge.source.in_(
                    [ESTADISTICA_SOURCE, PROBABILIDAD_SOURCE, INFERENCIA_SOURCE]
                )
            )
        )
        return {f.slug: f for f in filas.scalars().all()}


def test_los_cursos_tienen_sus_lecciones_encadenadas_y_en_orden():
    cursos = [
        ("track-7", "Descriptiva", 10, 43),
        ("track-8", "Probabilidad", 11, 51),
        ("track-9", "Inferencia", 16, 66),
    ]
    anterior = "Comprensiones y Manejo de Errores"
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
            assert t.prerequisites_titles == [anterior]
            assert t.order > orden
            anterior, orden = t.title, t.order


@pytest.mark.asyncio
async def test_seed_idempotente_y_conserva_el_id():
    await _sembrar()
    antes = await _filas()
    assert set(antes) == {r["slug"] for r in RETOS}
    assert len(antes) == 26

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


def test_el_proyecto_de_inferencia_lleva_sus_datos_y_la_atribucion():
    proyecto = next(
        c
        for c in CAPSTONES
        if c["slug"] == "inferencia-proyecto-rendimiento-matematicas"
    )
    assert proyecto["track"] == "track-9"
    archivos = {f["path"]: f for f in proyecto["starter_files"]}
    assert {ruta for ruta, f in archivos.items() if f["editable"]} == {
        "analisis.py",
        "conclusiones.md",
    }
    # 395 estudiantes y el encabezado.
    assert archivos["estudiantes_matematicas.csv"]["content"].count("\n") == 396
    assert "CC BY 4.0" in archivos["LEEME_datos.md"]["content"]
    assert len(proyecto["hidden_tests"]) == 12
