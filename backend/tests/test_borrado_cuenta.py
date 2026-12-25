"""Borrado de cuenta con historial de ELO y valoraciones del tutor (0021).

SQLite no comprueba las claves foráneas salvo que se le pida, así que sin el
PRAGMA de `fks_activas` estos tests pasarían aunque faltara la cascada.
"""

import uuid

import pytest
import pytest_asyncio
from sqlalchemy import func, select, text

from app.core.database import Base, async_session_maker, engine
from app.models.elo_models import EloHistory, Puzzle, PuzzleAttempt
from app.models.learning import AIFeedback, TutorSession
from app.models.user import User, UserProfile


@pytest_asyncio.fixture
async def fks_activas():
    """Exige las FK en la conexión de los tests (StaticPool: es una sola)."""
    if engine.dialect.name != "sqlite":
        yield
        return
    async with engine.connect() as conn:
        await conn.execute(text("PRAGMA foreign_keys=ON"))
        activas = (await conn.execute(text("PRAGMA foreign_keys"))).scalar()
    assert activas == 1
    yield
    async with engine.connect() as conn:
        await conn.execute(text("PRAGMA foreign_keys=OFF"))


async def _crear_sesion_tutor(user_id: int) -> int:
    async with async_session_maker() as db:
        sesion = TutorSession(user_id=user_id, messages=[])
        db.add(sesion)
        await db.commit()
        return sesion.id


async def _crear_actividad(client, user) -> dict:
    """Intento de puzzle por la API (crea perfil y elo_history) y valoración."""
    async with async_session_maker() as db:
        puzzle = Puzzle(
            title="P-borrado",
            slug=f"borrado-{uuid.uuid4().hex[:8]}",
            category="python",
            topic="python",
            code_snippet="print(1)",
            correct_output="1",
            explanation="exp",
        )
        db.add(puzzle)
        await db.commit()
        puzzle_id = puzzle.id

    r = await client.post(
        "/api/v1/elo/attempt",
        json={"puzzle_id": puzzle_id, "user_answer": "1"},
        headers=user["headers"],
    )
    assert r.status_code == 200, r.text

    sesion_id = await _crear_sesion_tutor(user["id"])
    r = await client.post(
        "/api/v1/tutor/feedback",
        params={"session_id": sesion_id, "message_index": 0, "helpful_rating": 5},
        headers=user["headers"],
    )
    assert r.status_code == 200, r.text

    async with async_session_maker() as db:
        perfil_id = await db.scalar(
            select(UserProfile.id).where(UserProfile.user_id == user["id"])
        )
        intento_id = await db.scalar(
            select(PuzzleAttempt.id).where(PuzzleAttempt.user_id == user["id"])
        )
    ids = {
        "user": user["id"],
        "perfil": perfil_id,
        "intento": intento_id,
        "sesion": sesion_id,
        "puzzle": puzzle_id,
    }
    filas = await _filas(ids)
    for tabla in (
        "users",
        "user_profiles",
        "puzzle_attempts",
        "tutor_sessions",
        "elo_history",
        "ai_feedback",
    ):
        assert filas[tabla] == 1, (tabla, filas)
    return ids


async def _filas(ids: dict) -> dict[str, int]:
    """Filas del usuario en todas las tablas que cuelgan de `users`."""
    filtros = {
        "users": User.id == ids["user"],
        "elo_history": (EloHistory.user_profile_id == ids["perfil"])
        | (EloHistory.attempt_id == ids["intento"]),
        "ai_feedback": AIFeedback.session_id == ids["sesion"],
    }
    for tabla in Base.metadata.sorted_tables:
        for fk in tabla.foreign_keys:
            if fk.column.table.name == "users":
                filtros[tabla.name] = fk.parent == ids["user"]
    async with async_session_maker() as db:
        return {
            nombre: await db.scalar(
                select(func.count())
                .select_from(Base.metadata.tables[nombre])
                .where(filtro)
            )
            for nombre, filtro in filtros.items()
        }


@pytest.mark.asyncio
async def test_borrar_cuenta_no_deja_filas(client, user_a, user_b, fks_activas):
    ids_a = await _crear_actividad(client, user_a)
    ids_b = await _crear_actividad(client, user_b)
    antes_b = await _filas(ids_b)

    r = await client.delete("/api/v1/users/me", headers=user_a["headers"])
    assert r.status_code == 204, r.text

    restos = {t: n for t, n in (await _filas(ids_a)).items() if n}
    assert restos == {}
    # Ni los datos de otro usuario ni el puzzle se tocan.
    assert await _filas(ids_b) == antes_b
    async with async_session_maker() as db:
        assert await db.get(Puzzle, ids_a["puzzle"]) is not None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "padre, clave, hija",
    [
        ("user_profiles", "perfil", "elo_history"),
        ("puzzle_attempts", "intento", "elo_history"),
        ("tutor_sessions", "sesion", "ai_feedback"),
    ],
)
async def test_cascada_en_la_base(client, user_a, fks_activas, padre, clave, hija):
    """Cada clave por separado, con un DELETE directo y sin el endpoint."""
    ids = await _crear_actividad(client, user_a)
    tabla = Base.metadata.tables[padre]
    async with async_session_maker() as db:
        await db.execute(tabla.delete().where(tabla.c.id == ids[clave]))
        await db.commit()
    filas = await _filas(ids)
    assert filas[padre] == 0
    assert filas[hija] == 0


@pytest.mark.asyncio
async def test_feedback_rechaza_sesiones_ajenas_o_inexistentes(client, user_a, user_b):
    sesion_b = await _crear_sesion_tutor(user_b["id"])
    respuestas = []
    for sesion_id in (sesion_b, 2_000_000_000):
        r = await client.post(
            "/api/v1/tutor/feedback",
            params={"session_id": sesion_id, "message_index": 0, "helpful_rating": 1},
            headers=user_a["headers"],
        )
        assert r.status_code == 403
        respuestas.append(r.json())
        async with async_session_maker() as db:
            guardadas = await db.scalar(
                select(func.count())
                .select_from(AIFeedback)
                .where(AIFeedback.session_id == sesion_id)
            )
        assert guardadas == 0
    # Misma respuesta: no se puede averiguar qué sesiones existen.
    assert respuestas[0] == respuestas[1]
