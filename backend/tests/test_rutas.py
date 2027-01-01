"""Rutas de estudio: definición en código, ruta activa y filtros por ruta.

Los conteos usan solo los títulos de `LESSON_TEMPLATES`: la SQLite de tests es
compartida y otros tests crean lecciones sueltas en ella.
"""

from dataclasses import replace

import pytest
import pytest_asyncio
from sqlalchemy import delete, select

from app.core.database import async_session_maker
from app.core.rutas import RUTAS, ruta_de_track, ruta_por_slug, validar_rutas
from app.core.tracks import TRACK_TITLES, orden_de_track
from app.models.learning import Lesson, UserProgress
from app.models.user import UserProfile
from app.services import profile_service
from app.services.lesson_seed import LESSON_TEMPLATES, seed_lessons_with_exercises

TITULOS = {t.title for t in LESSON_TEMPLATES}
COMPRENSIONES = "Comprensiones y Manejo de Errores"
ESTADISTICA = "Estadística descriptiva: resumir un dataset"


@pytest_asyncio.fixture(autouse=True)
async def _lecciones_sembradas():
    async with async_session_maker() as session:
        await seed_lessons_with_exercises(session)


async def _ids_por_titulo() -> dict[str, int]:
    async with async_session_maker() as session:
        filas = await session.execute(select(Lesson.title, Lesson.id))
        return dict(filas.all())


async def _progreso(user_id: int, titulo: str, progress: int, status: str) -> None:
    ids = await _ids_por_titulo()
    async with async_session_maker() as session:
        session.add(
            UserProgress(
                user_id=user_id,
                lesson_id=ids[titulo],
                progress=progress,
                status=status,
            )
        )
        await session.commit()


async def _filas_progreso(user_id: int) -> list[dict]:
    async with async_session_maker() as session:
        filas = await session.execute(
            select(UserProgress)
            .where(UserProgress.user_id == user_id)
            .order_by(UserProgress.id)
        )
        return [
            {c.name: getattr(fila, c.name) for c in fila.__table__.columns}
            for fila in filas.scalars().all()
        ]


async def _perfil(user_id: int) -> UserProfile | None:
    async with async_session_maker() as session:
        return await profile_service.get_profile(session, user_id)


async def _borrar_perfil(user_id: int) -> None:
    async with async_session_maker() as session:
        await session.execute(delete(UserProfile).where(UserProfile.user_id == user_id))
        await session.commit()


def _sembradas(lecciones: list[dict]) -> list[dict]:
    return [lesson for lesson in lecciones if lesson["title"] in TITULOS]


# --- Definición en código -------------------------------------------------


def test_cada_track_esta_en_una_ruta():
    en_rutas = [track for ruta in RUTAS for track in ruta.tracks]
    assert sorted(en_rutas) == sorted(TRACK_TITLES)
    assert [ruta.slug for ruta in RUTAS] == [
        "logica-algoritmos",
        "python",
        "analisis-datos",
        "estadistica",
        "data-science",
        "ingenieria-ia",
    ]
    # Ninguna ruta pide otra que va después.
    vistas: set[str | None] = {None}
    for ruta in RUTAS:
        assert ruta.requiere in vistas
        vistas.add(ruta.slug)
    assert ruta_de_track("track-4").slug == "data-science"
    assert ruta_de_track("track-99") is None
    assert ruta_por_slug("nada") is None


@pytest.mark.parametrize(
    "rutas",
    [
        pytest.param((*RUTAS, replace(RUTAS[0], tracks=())), id="slug-repetido"),
        pytest.param(RUTAS[:-1], id="falta-un-track"),
        pytest.param(
            (replace(RUTAS[0], tracks=("track-0", "track-1", "track-2")), *RUTAS[1:]),
            id="track-en-dos-rutas",
        ),
        pytest.param(
            (replace(RUTAS[0], requiere="no-existe"), *RUTAS[1:]),
            id="requiere-inexistente",
        ),
        pytest.param(
            (RUTAS[0], replace(RUTAS[1], requiere="ingenieria-ia"), *RUTAS[2:]),
            id="ciclo",
        ),
        pytest.param(
            (replace(RUTAS[0], tracks_opcionales=("track-6",)), *RUTAS[1:]),
            id="opcional-ajeno",
        ),
        pytest.param(
            (replace(RUTAS[0], tracks=("track-0", "track-1", "track-9")), *RUTAS[1:]),
            id="track-inexistente",
        ),
    ],
)
def test_el_validador_rechaza(rutas):
    with pytest.raises(ValueError):
        validar_rutas(rutas)


def test_un_track_compartido_puede_repetirse():
    rutas = (
        replace(RUTAS[0], tracks=("track-0", "track-2")),
        *RUTAS[1:],
    )
    validar_rutas(rutas, compartidos=frozenset({"track-2"}))


# --- Ruta activa ----------------------------------------------------------


@pytest.mark.asyncio
async def test_put_route_valida_invalida_y_null(client, user_a):
    h = user_a["headers"]
    r = await client.get("/api/v1/users/me/route", headers=h)
    assert r.json() == {"route": None}

    r = await client.put(
        "/api/v1/users/me/route", headers=h, json={"route": "data-science"}
    )
    assert r.status_code == 200, r.text
    assert (await client.get("/api/v1/users/me/route", headers=h)).json() == {
        "route": "data-science"
    }

    for cuerpo in ({"route": "cocina"}, {}, {"route": ""}):
        r = await client.put("/api/v1/users/me/route", headers=h, json=cuerpo)
        assert r.status_code == 422, cuerpo
    assert (await _perfil(user_a["id"])).active_route == "data-science"

    r = await client.put("/api/v1/users/me/route", headers=h, json={"route": None})
    assert r.status_code == 200
    assert (await _perfil(user_a["id"])).active_route is None


@pytest.mark.asyncio
async def test_usuario_sin_perfil(client, user_a):
    await _borrar_perfil(user_a["id"])
    h = user_a["headers"]

    r = await client.get("/api/v1/users/me/route", headers=h)
    assert r.json() == {"route": None}
    assert await _perfil(user_a["id"]) is None, "el GET no debe crear el perfil"

    r = await client.put("/api/v1/users/me/route", headers=h, json={"route": "python"})
    assert r.status_code == 200, r.text
    assert (await _perfil(user_a["id"])).active_route == "python"


@pytest.mark.asyncio
async def test_perfil_creado_a_la_vez_por_otra_peticion(user_a, monkeypatch):
    """La primera lectura no ve el perfil (otra petición aún no había hecho
    commit): el INSERT choca con unique(user_id) y se relee."""
    real = profile_service.get_profile
    llamadas = []

    async def a_ciegas(db, user_id):
        llamadas.append(user_id)
        return None if len(llamadas) == 1 else await real(db, user_id)

    monkeypatch.setattr(profile_service, "get_profile", a_ciegas)
    async with async_session_maker() as session:
        perfil = await profile_service.get_or_create_profile(session, user_a["id"])
        assert perfil.user_id == user_a["id"]
        perfil.active_route = "python"
        await session.commit()
    assert len(llamadas) == 2
    monkeypatch.undo()
    assert (await _perfil(user_a["id"])).active_route == "python"


@pytest.mark.asyncio
async def test_cambiar_de_ruta_no_toca_el_progreso(client, user_a):
    await _progreso(user_a["id"], "Python desde Cero", 50, "in_progress")
    await _progreso(user_a["id"], COMPRENSIONES, 100, "completed")
    antes = await _filas_progreso(user_a["id"])

    for slug in ("python", "ingenieria-ia", None):
        r = await client.put(
            "/api/v1/users/me/route", headers=user_a["headers"], json={"route": slug}
        )
        assert r.status_code == 200
        if slug:
            await client.get(f"/api/v1/lessons?route={slug}", headers=user_a["headers"])

    assert await _filas_progreso(user_a["id"]) == antes


# --- GET /lessons ---------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "slug,total",
    [
        ("logica-algoritmos", 37),
        ("python", 10),
        ("analisis-datos", 13),
        ("data-science", 16),
        ("ingenieria-ia", 11),
    ],
)
async def test_lecciones_por_ruta(client, auth_headers, slug, total):
    r = await client.get(f"/api/v1/lessons?route={slug}", headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["route"] == slug
    lecciones = _sembradas(body["lessons"])
    assert len(lecciones) == total

    tracks = ruta_por_slug(slug).tracks
    claves = [(tracks.index(x["track"]), x["order"]) for x in lecciones]
    assert claves == sorted(claves), "van por módulo y luego por order"


@pytest.mark.asyncio
async def test_antes_de_empezar(client, user_a):
    await _progreso(user_a["id"], COMPRENSIONES, 100, "completed")
    h = user_a["headers"]

    async def previas(slug):
        body = (await client.get(f"/api/v1/lessons?route={slug}", headers=h)).json()
        return {x["title"]: x for x in _sembradas(body["antes_de_empezar"])}

    analisis = await previas("analisis-datos")
    assert analisis[COMPRENSIONES]["status"] == "completed"
    assert ESTADISTICA in await previas("data-science")
    # Estadística usa las librerías que enseña la ruta anterior.
    assert set(await previas("estadistica")) == {
        "NumPy 2 · Operar con arrays: vectorización, agregaciones y broadcasting",
        "Pandas esencial: Series, DataFrame e indexing",
        "Visualización 1: matplotlib esencial",
    }
    assert await previas("python") == {}
    assert await previas("ingenieria-ia") == {}


@pytest.mark.asyncio
async def test_los_filtros_no_recortan_antes_de_empezar(client, auth_headers):
    r = await client.get(
        "/api/v1/lessons?route=analisis-datos&difficulty=no-existe",
        headers=auth_headers,
    )
    body = r.json()
    assert body["lessons"] == []
    assert COMPRENSIONES in {x["title"] for x in body["antes_de_empezar"]}


@pytest.mark.asyncio
async def test_lecciones_sin_ruta_no_cambia(client, auth_headers):
    r = await client.get("/api/v1/lessons", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert len(_sembradas(body)) == len(LESSON_TEMPLATES)
    assert set(body[0]) == {
        "id",
        "title",
        "description",
        "difficulty",
        "category",
        "track",
        "estimated_duration",
        "order",
        "progress",
        "status",
    }
    ordenes = [x["order"] for x in body]
    assert ordenes == sorted(ordenes)


@pytest.mark.asyncio
async def test_ruta_desconocida_es_422(client, auth_headers):
    for url in (
        "/api/v1/lessons?route=cocina",
        "/api/v1/lessons?route=",
        "/api/v1/progress/track-status?route=cocina",
    ):
        r = await client.get(url, headers=auth_headers)
        assert r.status_code == 422, url


# --- GET /routes y track-status -------------------------------------------


@pytest.mark.asyncio
async def test_routes_avance_sugerida_y_aislamiento(client, user_a, user_b):
    async def rutas(user):
        r = await client.get("/api/v1/routes", headers=user["headers"])
        assert r.status_code == 200, r.text
        body = r.json()
        return {ruta["slug"]: ruta for ruta in body["rutas"]}, body["sugerida"]

    # Solo abierta, al 0 %: no sugiere nada.
    await _progreso(user_a["id"], ESTADISTICA, 0, "in_progress")
    por_slug, sugerida = await rutas(user_a)
    assert sugerida is None
    assert list(por_slug) == [ruta.slug for ruta in RUTAS]
    async with async_session_maker() as session:
        activas = (
            await session.execute(select(Lesson.track).where(Lesson.is_active))
        ).all()
    for ruta in RUTAS:
        esperado = sum(1 for (track,) in activas if track in ruta.tracks)
        assert por_slug[ruta.slug]["lecciones_total"] == esperado
        assert por_slug[ruta.slug]["lecciones_completadas"] == 0
    assert por_slug["logica-algoritmos"]["tracks"] == [
        {"track": "track-0", "titulo": TRACK_TITLES["track-0"], "opcional": False}
    ]
    assert por_slug["data-science"]["requiere"] == "analisis-datos"

    await _progreso(user_a["id"], COMPRENSIONES, 100, "completed")
    await _progreso(
        user_a["id"],
        "ML 1 · Tu primer clasificador con scikit-learn",
        17,
        "in_progress",
    )
    por_slug, sugerida = await rutas(user_a)
    assert sugerida == "data-science"
    assert por_slug["python"]["lecciones_completadas"] == 1
    assert por_slug["data-science"]["lecciones_completadas"] == 0

    por_slug_b, sugerida_b = await rutas(user_b)
    assert sugerida_b is None
    assert por_slug_b["python"]["lecciones_completadas"] == 0


@pytest.mark.asyncio
async def test_track_status_por_ruta(client, auth_headers):
    r = await client.get(
        "/api/v1/progress/track-status?route=data-science", headers=auth_headers
    )
    assert r.status_code == 200
    assert [t["track"] for t in r.json()] == ["track-3", "track-4"]

    todos = await client.get("/api/v1/progress/track-status", headers=auth_headers)
    assert [t["track"] for t in todos.json()] == list(TRACK_TITLES)


@pytest.mark.asyncio
async def test_exige_autenticacion(client):
    respuestas = [
        await client.get("/api/v1/routes"),
        await client.get("/api/v1/users/me/route"),
        await client.put("/api/v1/users/me/route", json={"route": "python"}),
        await client.get("/api/v1/lessons?route=python"),
        await client.get("/api/v1/progress/track-status?route=python"),
    ]
    assert all(r.status_code in (401, 403) for r in respuestas)


def test_los_titulos_visibles_llevan_tildes():
    assert TRACK_TITLES["track-2"] == "Track 2 · Python para ciencia de datos"
    assert TRACK_TITLES["track-3"] == "Track 3 · ML Clásico"
    logica, python, analisis, estadistica, _, ia = RUTAS
    assert logica.titulo == "Lógica de programación y algoritmos"
    assert "Pseudocódigo" in logica.descripcion
    assert "pseudocódigo" not in python.descripcion
    assert analisis.titulo == "Python para ciencia de datos"
    assert "análisis exploratorio (EDA) y estadística" in analisis.descripcion
    assert ia.titulo == "Ingeniería de IA"
    assert "cómo llevarlos a producción" in ia.descripcion
    assert estadistica.titulo == "Estadística con Python"


def test_los_tracks_se_ordenan_por_numero_y_no_como_texto():
    assert sorted(TRACK_TITLES, key=orden_de_track) == list(TRACK_TITLES)
    assert sorted(["otro", "track-10", "track-2"], key=orden_de_track) == [
        "track-2",
        "track-10",
        "otro",
    ]
