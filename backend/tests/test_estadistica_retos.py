"""Retos y proyecto del curso 1 de Estadistica (tarea E1).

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
    seed_estadistica_retos,
)
from app.services.lesson_seed import LESSON_TEMPLATES

PROYECTO = "estadistica-descriptiva-proyecto-rendimiento-portugues"


async def _sembrar() -> int:
    async with async_session_maker() as session:
        return await seed_estadistica_retos(session)


async def _filas() -> dict[str, CodingChallenge]:
    async with async_session_maker() as session:
        filas = await session.execute(
            select(CodingChallenge).where(CodingChallenge.source == ESTADISTICA_SOURCE)
        )
        return {f.slug: f for f in filas.scalars().all()}


def test_el_curso_tiene_sus_lecciones_en_orden():
    lecciones = [t for t in LESSON_TEMPLATES if t.track == "track-7"]
    assert [t.title.split(" · ")[0] for t in lecciones] == [
        f"Descriptiva {n}" for n in range(1, 11)
    ]
    ordenes = [t.order for t in lecciones]
    assert ordenes == list(range(ordenes[0], ordenes[0] + 10))
    assert ordenes[0] > max(t.order for t in LESSON_TEMPLATES if t.track != "track-7")
    ejercicios = [e for t in lecciones for e in t.exercises]
    assert len(ejercicios) == 43
    assert all(e.section_anchor and e.hidden_tests for e in ejercicios)
    anterior = "Comprensiones y Manejo de Errores"
    for t in lecciones:
        assert t.prerequisites_titles == [anterior]
        anterior = t.title


@pytest.mark.asyncio
async def test_seed_idempotente_y_conserva_el_id():
    await _sembrar()
    antes = await _filas()
    assert set(antes) == {r["slug"] for r in ESTADISTICA_RETOS}
    assert len(antes) == 8

    slug = ESTADISTICA_RETOS[0]["slug"]
    async with async_session_maker() as session:
        (await session.get(CodingChallenge, antes[slug].id)).title = "viejo"
        await session.commit()
    assert await _sembrar() == 0

    despues = await _filas()
    assert {s: f.id for s, f in despues.items()} == {s: f.id for s, f in antes.items()}
    for reto in ESTADISTICA_RETOS:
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
