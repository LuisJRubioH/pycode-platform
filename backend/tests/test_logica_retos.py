"""Tests de los retos de logica (tarea RL1).

Que la solucion de referencia apruebe y el starter no lo comprueba
`scripts/check_hidden_tests_triviales.py` (en la suite via
`test_hidden_tests_no_triviales.py`).
"""

from collections import Counter

import pytest
from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.challenge import CodingChallenge
from app.services.curated_retos import seed_curated_retos
from app.services.logica_retos import LOGICA_RETOS, LOGICA_SOURCE, seed_logica_retos

REPARTO = {"easy": 10, "medium": 21, "hard": 7}


async def _sembrar() -> int:
    async with async_session_maker() as session:
        return await seed_logica_retos(session)


async def _filas(*condiciones) -> list[CodingChallenge]:
    async with async_session_maker() as session:
        rows = await session.execute(select(CodingChallenge).where(*condiciones))
        return list(rows.scalars().all())


async def _filas_logica() -> dict[str, CodingChallenge]:
    filas = await _filas(CodingChallenge.source == LOGICA_SOURCE)
    return {f.slug: f for f in filas}


def test_modulo_tiene_38_con_slugs_unicos_y_reparto():
    slugs = [r["slug"] for r in LOGICA_RETOS]
    assert len(slugs) == len(set(slugs)) == 38
    assert all(s.startswith(f"{LOGICA_SOURCE}-") for s in slugs)
    assert Counter(r["difficulty"] for r in LOGICA_RETOS) == REPARTO


@pytest.mark.asyncio
async def test_seed_deja_38_filas_con_el_reparto():
    await _sembrar()
    filas = await _filas_logica()
    assert len(filas) == 38
    assert Counter(f.difficulty for f in filas.values()) == REPARTO


@pytest.mark.asyncio
async def test_seed_es_idempotente_y_conserva_id_y_orden():
    await _sembrar()
    antes = await _filas_logica()
    slug = LOGICA_RETOS[0]["slug"]
    async with async_session_maker() as session:
        fila = await session.get(CodingChallenge, antes[slug].id)
        fila.title = "desactualizado"
        fila.order_index = 5000
        await session.commit()

    assert await _sembrar() == 0

    despues = await _filas_logica()
    assert {s: f.id for s, f in despues.items()} == {s: f.id for s, f in antes.items()}
    assert despues[slug].title == LOGICA_RETOS[0]["title"]
    assert despues[slug].order_index == 5000

    async with async_session_maker() as session:
        fila = await session.get(CodingChallenge, antes[slug].id)
        fila.order_index = antes[slug].order_index
        await session.commit()


@pytest.mark.asyncio
async def test_seed_igual_al_contenido_del_modulo():
    await _sembrar()
    filas = await _filas_logica()
    for reto in LOGICA_RETOS:
        fila = filas[reto["slug"]]
        for campo, valor in reto.items():
            assert getattr(fila, campo) == valor, (reto["slug"], campo)
        assert fila.is_active


@pytest.mark.asyncio
async def test_seed_no_cambia_retos_de_otras_fuentes():
    async with async_session_maker() as session:
        await seed_curated_retos(session)

    async def foto() -> dict:
        columnas = [c.key for c in CodingChallenge.__table__.columns]
        filas = await _filas(CodingChallenge.source != LOGICA_SOURCE)
        return {f.id: tuple(getattr(f, c) for c in columnas) for f in filas}

    antes = await foto()
    assert antes
    await _sembrar()
    assert await foto() == antes


@pytest.mark.asyncio
async def test_endpoints_publicos_no_filtran_solucion_ni_tests(client, auth_headers):
    await _sembrar()
    filas = await _filas_logica()

    listados = [
        "/api/v1/challenges?limit=100",
        "/api/v1/challenges/recommended?limit=50",
    ]
    for url in listados:
        r = await client.get(url, headers=auth_headers)
        assert r.status_code == 200, r.text
        for item in r.json()["items"]:
            assert "reference_solution" not in item
            assert "hidden_tests" not in item

    for reto in LOGICA_RETOS:
        reto_id = filas[reto["slug"]].id
        r = await client.get(f"/api/v1/challenges/{reto_id}", headers=auth_headers)
        assert r.status_code == 200, r.text
        cuerpo = r.json()
        assert "reference_solution" not in cuerpo
        assert "hidden_tests" not in cuerpo
        # /hidden-tests sirve los tests por diseño (los corre el navegador);
        # la solucion de referencia no puede salir tampoco por ahi.
        t = await client.get(
            f"/api/v1/challenges/{reto_id}/hidden-tests", headers=auth_headers
        )
        assert t.status_code == 200, t.text
        assert set(t.json()) == {"challenge_id", "tests"}
        assert t.json()["tests"] == reto["hidden_tests"]
