"""Una sola fila de progreso por lección, y pocas consultas por petición."""

import importlib.util
import pathlib

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import NullPool, QueuePool

from app.core import database
from app.core.database import POOL_ARGS, _get_engine_args, async_session_maker, engine
from app.models.learning import CodeSubmission, Exercise, Lesson, UserProgress
from app.services.lesson_seed import seed_lessons_with_exercises
from app.services.progress_service import guardar_progreso, recompute_lesson_progress

MIGRACION = (
    pathlib.Path(__file__).resolve().parents[1]
    / "alembic/versions/0028_user_progress_unico.py"
)


@pytest.fixture
async def leccion():
    async with async_session_maker() as db:
        await seed_lessons_with_exercises(db)
        return await db.scalar(
            select(Exercise.lesson_id).group_by(Exercise.lesson_id).limit(1)
        )


@pytest.fixture
def consultas():
    vistas: list[str] = []

    def anotar(conn, cursor, statement, *resto):
        vistas.append(statement)

    event.listen(engine.sync_engine, "before_cursor_execute", anotar)
    yield vistas
    event.remove(engine.sync_engine, "before_cursor_execute", anotar)


async def _filas(user_id, lesson_id):
    async with async_session_maker() as db:
        return await db.scalar(
            select(func.count(UserProgress.id)).where(
                UserProgress.user_id == user_id, UserProgress.lesson_id == lesson_id
            )
        )


async def test_la_base_rechaza_una_segunda_fila(user_a, leccion):
    async with async_session_maker() as db:
        db.add(UserProgress(user_id=user_a["id"], lesson_id=leccion))
        await db.commit()
        db.add(UserProgress(user_id=user_a["id"], lesson_id=leccion))
        with pytest.raises(IntegrityError):
            await db.commit()


async def test_guardar_dos_veces_conserva_lo_que_no_cambia(user_a, leccion):
    """Lo mismo que hace la segunda ventana: la fila ya existe cuando escribe."""
    async with async_session_maker() as db:
        uno = await recompute_lesson_progress(db, user_a["id"], leccion)
        uno.attempts, uno.time_spent = 3, 40
        inicio = uno.started_at
        await db.commit()
    async with async_session_maker() as db:
        dos = await recompute_lesson_progress(db, user_a["id"], leccion)
        await db.commit()
        assert (dos.attempts, dos.time_spent, dos.started_at) == (3, 40, inicio)
    assert await _filas(user_a["id"], leccion) == 1


async def test_la_fecha_de_completada_es_la_primera(user_a, leccion):
    async with async_session_maker() as db:
        for ex_id in (
            await db.scalars(select(Exercise.id).where(Exercise.lesson_id == leccion))
        ).all():
            db.add(
                CodeSubmission(
                    user_id=user_a["id"], exercise_id=ex_id, code="x", result="success"
                )
            )
        await db.commit()
        uno = await recompute_lesson_progress(db, user_a["id"], leccion)
        primera = uno.completed_at
        assert uno.status == "completed" and primera is not None
        await db.commit()
        dos = await recompute_lesson_progress(db, user_a["id"], leccion)
        assert dos.completed_at == primera


async def test_actualizar_progreso_suma_el_tiempo(client, user_a, leccion):
    cuerpo = {
        "lesson_id": leccion,
        "status": "in_progress",
        "progress": 20,
        "time_spent": 30,
    }
    for esperado in (30, 60):
        r = await client.post(
            "/api/v1/progress/update", json=cuerpo, headers=user_a["headers"]
        )
        assert r.status_code == 200, r.text
        assert r.json()["time_spent"] == esperado
    assert await _filas(user_a["id"], leccion) == 1


async def test_abrir_una_leccion_hace_pocas_consultas(
    client, user_a, leccion, consultas
):
    consultas.clear()
    r = await client.get(f"/api/v1/lessons/{leccion}", headers=user_a["headers"])
    assert r.status_code == 200
    # usuario, lección, sus ejercicios, los hechos y guardar el progreso
    assert len(consultas) == 5, consultas


async def test_el_estado_por_curso_no_consulta_curso_a_curso(
    client, user_a, leccion, consultas
):
    consultas.clear()
    r = await client.get("/api/v1/progress/track-status", headers=user_a["headers"])
    assert r.status_code == 200 and len(r.json()) > 5
    assert len(consultas) <= 7, consultas


async def test_la_lista_de_rutas_no_consulta_ruta_a_ruta(
    client, user_a, leccion, consultas
):
    consultas.clear()
    r = await client.get("/api/v1/routes", headers=user_a["headers"])
    assert r.status_code == 200 and len(r.json()["rutas"]) > 3
    assert len(consultas) == 3, consultas  # usuario, lecciones y avance


@pytest.mark.parametrize(
    "ruta",
    [
        "/lessons",
        "/lessons?route=data-science",
        "/routes",
        "/progress/track-status",
        "/progress/competencies",
    ],
)
async def test_los_listados_no_piden_el_texto(client, user_a, leccion, consultas, ruta):
    consultas.clear()
    r = await client.get(f"/api/v1{ruta}", headers=user_a["headers"])
    assert r.status_code == 200, r.text
    assert not [c for c in consultas if "lessons.content" in c]


def test_postgres_reutiliza_conexiones_con_tope():
    args = _get_engine_args("postgresql://u:p@host:5432/db")
    assert "poolclass" not in args
    assert POOL_ARGS["max_overflow"] == 0  # todas se conservan
    # Dos instancias a la vez (un despliegue) caben en las 15 del pooler.
    assert 2 * (POOL_ARGS["pool_size"] + POOL_ARGS["max_overflow"]) < 15


def test_solo_comprueba_la_conexion_que_llevaba_rato_quieta(monkeypatch):
    """Y si estaba cerrada, entrega otra nueva en vez de un error."""

    class Conexion:
        def __init__(self, viva=True):
            self.viva, self.pings, self.avisada = viva, 0, False
            self.driver_connection = self

        def is_closed(self):
            return self.avisada

        def ping(self):
            self.pings += 1
            if not self.viva:
                raise OSError("cerrada")

        def rollback(self):
            pass

        close = rollback

    creadas = []

    def crear():
        creadas.append(Conexion())
        return creadas[-1]

    pool = QueuePool(crear, pool_size=1, max_overflow=0)
    database.comprobar_en_reposo(pool)
    pool.connect().close()
    pool.connect().close()
    assert (len(creadas), creadas[0].pings) == (1, 0)

    monkeypatch.setattr(database, "SEGUNDOS_SIN_COMPROBAR", 0)
    pool.connect().close()
    assert (len(creadas), creadas[0].pings) == (1, 1)

    creadas[0].viva = False
    pool.connect().close()
    assert len(creadas) == 2

    creadas[1].avisada = True
    pool.connect().close()
    assert (len(creadas), creadas[1].pings) == (3, 0)


def test_el_pooler_de_transaccion_sigue_sin_reutilizar():
    args = _get_engine_args("postgresql://u:p@host:6543/db")
    assert args["poolclass"] is NullPool
    assert "pool_size" not in args


def test_la_migracion_se_detiene_si_hay_duplicados_y_no_borra():
    spec = importlib.util.spec_from_file_location("m0028", MIGRACION)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    with sa.create_engine("sqlite://").connect() as con:
        con.execute(sa.text("CREATE TABLE user_progress (user_id INT, lesson_id INT)"))
        con.execute(sa.text("INSERT INTO user_progress VALUES (1, 2), (1, 2), (1, 3)"))
        with Operations.context(MigrationContext.configure(con)):
            with pytest.raises(RuntimeError, match="1 parejas"):
                modulo.upgrade()
            total = con.scalar(sa.text("SELECT COUNT(*) FROM user_progress"))
            assert total == 3
            con.execute(sa.text("DELETE FROM user_progress WHERE lesson_id = 2"))
            modulo.upgrade()
        indices = sa.inspect(con).get_indexes("user_progress")
        assert indices[0]["unique"]


async def test_los_listados_avisan_si_alguien_lee_el_texto(leccion):
    from app.services.rutas_service import sin_contenido

    async with async_session_maker() as db:
        fila = await db.scalar(select(Lesson).options(sin_contenido()).limit(1))
        with pytest.raises(sa.exc.InvalidRequestError):
            fila.content


async def test_guardar_progreso_devuelve_lo_guardado(user_a, leccion):
    async with async_session_maker() as db:
        fila = await guardar_progreso(
            db, user_a["id"], leccion, {"progress": 50, "status": "in_progress"}
        )
        assert (fila.progress, fila.attempts) == (50, 0)
