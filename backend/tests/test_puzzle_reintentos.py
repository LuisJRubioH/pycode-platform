"""Puzzles: la solución no sale al fallar, solo puntúa el primer intento."""

import uuid

import pytest
from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.elo_models import EloHistory, Puzzle, PuzzleAttempt
from app.services.puzzle_answer import describir_fallo, respuesta_correcta


@pytest.mark.parametrize(
    "respuesta,esperada",
    [
        ('{"x": 1, "y": 9}', "{'x': 1, 'y': 9}"),
        ("[1,2,3]", "[1, 2, 3]"),
        ('["a"]', "['a']"),
        ("('a',  2)", "('a', 2)"),
        ("[1]\n{'b': 2}", '[1]\n{"b": 2}'),
        ("Hello World!", "Hello World!"),
    ],
)
def test_equivalentes(respuesta, esperada):
    assert respuesta_correcta(respuesta, esperada)


@pytest.mark.parametrize(
    "respuesta,esperada",
    [
        ('{"x" 1}', "{'x': 1}"),
        ("5", "5.0"),
        ("1", "True"),
        ("[1, 2]", "(1, 2)"),
        ("1, 2", "(1, 2)"),
        ("[2, 1]", "[1, 2]"),
        ("{'y': 9, 'x': 1}", "{'x': 1, 'y': 9}"),
        ('"5"', "5"),
        ("'hola'", "hola"),
        ("3 1", "3\n1"),
        ("__import__('os')", "1"),
        ("[" * 5000, "[1]"),
    ],
)
def test_distintas(respuesta, esperada):
    assert not respuesta_correcta(respuesta, esperada)


@pytest.mark.parametrize(
    "respuesta, mensaje",
    [
        ("{'a': 7, 'b': 2}", "El valor de 'a' no coincide."),
        ("{'a': 1}", "Falta la clave 'b'."),
        ("{'a': 1, 'b': 2, 'z': 0}", "Sobra la clave 'z'."),
        ("{'a': 1, 'B': 2}", "Sobra la clave 'B'."),
        ("{'b': 2, 'a': 1}", "El orden de las claves no coincide."),
    ],
)
def test_describir_fallo_en_diccionarios_nombra_la_clave(respuesta, mensaje):
    assert describir_fallo(respuesta, "{'a': 1, 'b': 2}") == mensaje


def test_describir_fallo_no_muestra_la_respuesta():
    assert describir_fallo("3\n2", "3\n1") == "La línea 2 de tu salida no coincide."
    assert describir_fallo("[1, 7]", "[1, 9]") == "El elemento 2 no coincide."
    assert "9" not in describir_fallo("[1]", "[1, 9]")


async def _puzzle(correct_output: str = "[4, 9]") -> int:
    async with async_session_maker() as session:
        puzzle = Puzzle(
            title="P reintentos",
            slug=f"reintentos-{uuid.uuid4().hex[:8]}",
            category="python",
            topic="basics",
            code_snippet="print(1)",
            correct_output=correct_output,
            explanation="explicacion",
            hint="pista unica",
            elo_rating=1000,
            elo_initial=1000,
        )
        session.add(puzzle)
        await session.commit()
        return puzzle.id


async def _intento(client, headers, puzzle_id, respuesta):
    r = await client.post(
        "/api/v1/elo/attempt",
        json={"puzzle_id": puzzle_id, "user_answer": respuesta},
        headers=headers,
    )
    assert r.status_code == 200, r.text
    return r.json()


async def _solucion(client, headers, puzzle_id):
    r = await client.post(f"/api/v1/elo/puzzles/{puzzle_id}/solution", headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


async def _marcas(client, headers, puzzle_id):
    r = await client.get(
        "/api/v1/elo/puzzles?category=python&limit=100", headers=headers
    )
    item = next(p for p in r.json()["items"] if p["id"] == puzzle_id)
    assert "correct_output" not in item and "explanation" not in item
    return item["solved"], item["revealed"]


async def _elo(client, headers):
    r = await client.get("/api/v1/elo/profile", headers=headers)
    perfil = r.json()
    return perfil["elo_rating"], perfil["puzzles_attempted"], perfil["puzzles_correct"]


@pytest.mark.asyncio
async def test_al_fallar_no_viaja_la_solucion(client, auth_headers):
    pid = await _puzzle()
    body = await _intento(client, auth_headers, pid, "[4, 8]")
    assert body["correct_output"] is None and body["explanation"] is None
    assert "[4, 9]" not in str(body)
    assert body["mismatch"] == "El elemento 2 no coincide."
    assert body["hints"] == ["pista unica"]
    assert (body["attempts_left"], body["revealed"], body["counted"]) == (
        2,
        False,
        True,
    )
    assert body["elo_delta_user"] < 0


@pytest.mark.asyncio
async def test_solo_puntua_el_primer_intento(client, auth_headers):
    pid = await _puzzle()
    await _intento(client, auth_headers, pid, "no")
    antes = await _elo(client, auth_headers)

    body = await _intento(client, auth_headers, pid, "[4,9]")
    assert body["correct"] and not body["counted"] and body["elo_delta_user"] == 0
    assert body["correct_output"] == "[4, 9]"
    assert await _elo(client, auth_headers) == antes
    assert await _marcas(client, auth_headers, pid) == (True, False)

    async with async_session_maker() as session:
        historial = await session.execute(
            select(EloHistory).where(EloHistory.puzzle_id == pid)
        )
        assert len(historial.scalars().all()) == 1


@pytest.mark.asyncio
async def test_al_tercer_fallo_se_muestra_y_ya_no_marca_hecho(client, auth_headers):
    pid = await _puzzle()
    await _intento(client, auth_headers, pid, "a")
    assert (await _intento(client, auth_headers, pid, "b"))["correct_output"] is None
    tercero = await _intento(client, auth_headers, pid, "c")
    assert tercero["revealed"] and tercero["correct_output"] == "[4, 9]"
    assert tercero["attempts_left"] == 0

    antes = await _elo(client, auth_headers)
    copiada = await _intento(client, auth_headers, pid, "[4, 9]")
    assert copiada["correct"] and not copiada["counted"]
    assert await _elo(client, auth_headers) == antes
    assert await _marcas(client, auth_headers, pid) == (False, True)


@pytest.mark.asyncio
async def test_ver_solucion_antes_de_intentar_cuenta_como_fallo(client, auth_headers):
    pid = await _puzzle()
    elo_inicial, _, _ = await _elo(client, auth_headers)

    body = await _solucion(client, auth_headers, pid)
    assert body["correct_output"] == "[4, 9]" and body["elo_delta_user"] < 0
    elo, intentados, correctos = await _elo(client, auth_headers)
    assert (elo < elo_inicial, intentados, correctos) == (True, 1, 0)

    # Pedirla otra vez no vuelve a restar.
    assert (await _solucion(client, auth_headers, pid))["elo_delta_user"] == 0
    await _intento(client, auth_headers, pid, "[4, 9]")
    assert await _elo(client, auth_headers) == (elo, 1, 0)
    assert await _marcas(client, auth_headers, pid) == (False, True)


@pytest.mark.asyncio
async def test_ver_solucion_tras_fallar_no_resta_mas(client, auth_headers):
    pid = await _puzzle()
    await _intento(client, auth_headers, pid, "no")
    antes = await _elo(client, auth_headers)
    assert (await _solucion(client, auth_headers, pid))["elo_delta_user"] == 0
    assert await _elo(client, auth_headers) == antes
    assert await _marcas(client, auth_headers, pid) == (False, True)

    async with async_session_maker() as session:
        filas = await session.execute(
            select(PuzzleAttempt.user_answer).where(PuzzleAttempt.puzzle_id == pid)
        )
        assert sorted(filas.scalars().all(), key=str) == [None, "no"]


@pytest.mark.asyncio
async def test_ver_solucion_exige_sesion(client):
    r = await client.post("/api/v1/elo/puzzles/1/solution")
    assert r.status_code in (401, 403)
