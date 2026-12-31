"""Tests de los endpoints de capstones (Pieza D.1).

Cubre los tres endpoints de lectura:
- GET /api/v1/capstones -> lista con marca `completed` por usuario
- GET /api/v1/capstones/{slug} -> detalle SIN hidden_tests
- GET /api/v1/capstones/{slug}/my-submission -> ultima submission del user

Verifica el guard rail clave: `hidden_tests` no debe filtrarse en
list ni en detail (mismo patron que `exercises.hidden_tests`).
"""

from datetime import datetime, timedelta

import pytest

from app.core.database import async_session_maker
from app.models.capstone import Capstone, CapstoneSubmission
from app.services.capstone_seed import seed_capstones_if_empty


async def _ensure_real_seeded() -> None:
    """Corre el seeder real (idempotente) para que `track-1-cli-ventas` exista.

    En tests, `ASGITransport` no dispara el lifespan, asi que los seeders del
    `main.py` no corren. Los tests que dependen de los capstones seedeados los
    invocan explicitamente con este helper.
    """
    async with async_session_maker() as session:
        await seed_capstones_if_empty(session)


async def _ensure_capstone(slug: str = "test-cap-1") -> int:
    """Crea un capstone de prueba si no existe; retorna su id."""
    async with async_session_maker() as session:
        from sqlalchemy import select

        existing = await session.execute(select(Capstone).where(Capstone.slug == slug))
        cap = existing.scalar_one_or_none()
        if cap is not None:
            return cap.id

        cap = Capstone(
            slug=slug,
            track="track-1",
            title="Capstone de prueba",
            short_description="Resumen corto.",
            description="## Detalle\n\nLargo en markdown.",
            requirements=[{"id": "R1", "text": "Hacer algo."}],
            starter_files=[
                {"path": "main.py", "content": "# todo\n", "editable": True}
            ],
            hidden_tests=[
                {"name": "test secreto", "code": "assert True"},
                {"name": "otro test secreto", "code": "assert 1 + 1 == 2"},
            ],
            estimated_hours=4,
            difficulty="intermediate",
            order_index=99,
        )
        session.add(cap)
        await session.commit()
        await session.refresh(cap)
        return cap.id


async def _seed_submission(
    user_id: int,
    capstone_id: int,
    *,
    status: str = "passed",
    tests_passed: int = 2,
    tests_total: int = 2,
    created_at: datetime | None = None,
) -> int:
    async with async_session_maker() as session:
        sub = CapstoneSubmission(
            user_id=user_id,
            capstone_id=capstone_id,
            files={"main.py": "print(1)\n"},
            status=status,
            tests_passed=tests_passed,
            tests_total=tests_total,
            test_results=[{"name": "x", "passed": True}],
        )
        if created_at is not None:
            sub.created_at = created_at
        session.add(sub)
        await session.commit()
        await session.refresh(sub)
        return sub.id


# ---------- list ----------


@pytest.mark.asyncio
async def test_list_capstones_returns_seeded(client, auth_headers):
    """La lista incluye al menos el capstone seedeado en main lifespan."""
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones", headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] >= 1
    slugs = [item["slug"] for item in body["items"]]
    assert "track-1-cli-ventas" in slugs


@pytest.mark.asyncio
async def test_list_capstones_no_hidden_tests(client, auth_headers):
    """El payload de la lista nunca contiene `hidden_tests`."""
    await _ensure_capstone()
    r = await client.get("/api/v1/capstones", headers=auth_headers)
    body = r.json()
    for item in body["items"]:
        assert "hidden_tests" not in item


@pytest.mark.asyncio
async def test_list_capstones_marks_completed(client, user_a):
    cap_id = await _ensure_capstone()
    await _seed_submission(user_a["id"], cap_id, status="passed")

    r = await client.get("/api/v1/capstones", headers=user_a["headers"])
    body = r.json()
    target = next(item for item in body["items"] if item["id"] == cap_id)
    assert target["completed"] is True


@pytest.mark.asyncio
async def test_list_capstones_completed_only_for_passed(client, user_a):
    """Una submission con status=failed NO marca completed=True."""
    cap_id = await _ensure_capstone(slug="test-cap-failed")
    await _seed_submission(user_a["id"], cap_id, status="failed")

    r = await client.get("/api/v1/capstones", headers=user_a["headers"])
    body = r.json()
    target = next(item for item in body["items"] if item["id"] == cap_id)
    assert target["completed"] is False


@pytest.mark.asyncio
async def test_list_capstones_isolated_per_user(client, user_a, user_b):
    """B no debe ver completed=True solo porque A lo paso."""
    cap_id = await _ensure_capstone(slug="test-cap-iso")
    await _seed_submission(user_a["id"], cap_id, status="passed")

    rb = await client.get("/api/v1/capstones", headers=user_b["headers"])
    body_b = rb.json()
    target_b = next(item for item in body_b["items"] if item["id"] == cap_id)
    assert target_b["completed"] is False


@pytest.mark.asyncio
async def test_list_capstones_requires_auth(client):
    r = await client.get("/api/v1/capstones")
    assert r.status_code in (401, 403)


# ---------- detail ----------


@pytest.mark.asyncio
async def test_get_capstone_detail_basic(client, auth_headers):
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones/track-1-cli-ventas", headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["slug"] == "track-1-cli-ventas"
    assert body["track"] == "track-1"
    assert isinstance(body["requirements"], list)
    assert isinstance(body["starter_files"], list)
    assert body["tests_total"] >= 1


@pytest.mark.asyncio
async def test_get_capstone_detail_no_hidden_tests(client, auth_headers):
    """El detalle expone `tests_total` pero NUNCA `hidden_tests`."""
    await _ensure_capstone(slug="test-cap-leak")
    r = await client.get("/api/v1/capstones/test-cap-leak", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["tests_total"] == 2
    assert "hidden_tests" not in body
    # Tambien chequea que no este por dentro de algun campo serializado.
    raw = r.text
    assert "test secreto" not in raw
    assert "otro test secreto" not in raw


@pytest.mark.asyncio
async def test_get_capstone_detail_404(client, auth_headers):
    r = await client.get("/api/v1/capstones/no-existe-este-slug", headers=auth_headers)
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_capstone_detail_requires_auth(client):
    r = await client.get("/api/v1/capstones/track-1-cli-ventas")
    assert r.status_code in (401, 403)


# ---------- my-submission ----------


@pytest.mark.asyncio
async def test_get_my_submission_returns_latest(client, user_a):
    cap_id = await _ensure_capstone(slug="test-cap-latest")
    base = datetime(2026, 5, 20, 12, 0, 0)
    await _seed_submission(user_a["id"], cap_id, tests_passed=1, created_at=base)
    await _seed_submission(
        user_a["id"],
        cap_id,
        tests_passed=2,
        created_at=base + timedelta(hours=1),
    )

    r = await client.get(
        "/api/v1/capstones/test-cap-latest/my-submission",
        headers=user_a["headers"],
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["tests_passed"] == 2


@pytest.mark.asyncio
async def test_get_my_submission_cross_user_isolated(client, user_a, user_b):
    """B no debe ver la submission de A (404, no leak)."""
    cap_id = await _ensure_capstone(slug="test-cap-cross")
    await _seed_submission(user_a["id"], cap_id, status="passed")

    rb = await client.get(
        "/api/v1/capstones/test-cap-cross/my-submission",
        headers=user_b["headers"],
    )
    assert rb.status_code == 404, rb.text


@pytest.mark.asyncio
async def test_get_my_submission_404_when_none(client, auth_headers):
    await _ensure_capstone(slug="test-cap-empty")
    r = await client.get(
        "/api/v1/capstones/test-cap-empty/my-submission",
        headers=auth_headers,
    )
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_my_submission_requires_auth(client):
    r = await client.get("/api/v1/capstones/track-1-cli-ventas/my-submission")
    assert r.status_code in (401, 403)


# ---------- capstone Track 3 (ML) ----------


@pytest.mark.asyncio
async def test_track3_capstone_seeded_and_listed(client, auth_headers):
    """El capstone ML de Track 3 se seedea y aparece en la lista."""
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones", headers=auth_headers)
    assert r.status_code == 200, r.text
    slugs = [item["slug"] for item in r.json()["items"]]
    assert "track-3-diagnostico-ml" in slugs


@pytest.mark.asyncio
async def test_track3_capstone_detail_no_hidden_tests(client, auth_headers):
    """Detalle expone tests_total=8 pero nunca los hidden_tests."""
    await _ensure_real_seeded()
    r = await client.get(
        "/api/v1/capstones/track-3-diagnostico-ml", headers=auth_headers
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["track"] == "track-3"
    assert body["tests_total"] == 8
    assert "hidden_tests" not in body
    # Los nombres/codigo de los tests ocultos no deben filtrarse. Usamos
    # marcadores unicos de los hidden_tests (no presentes en starter/enunciado).
    assert "455/114" not in r.text
    assert "diagonal domina" not in r.text


def test_track3_capstone_structure_integrity():
    """8 requisitos, 8 hidden_tests y el starter expone las 8 funciones."""
    from app.services.capstone_seed import CAPSTONES

    cap = next(c for c in CAPSTONES if c["slug"] == "track-3-diagnostico-ml")
    assert len(cap["requirements"]) == 8
    assert len(cap["hidden_tests"]) == 8
    assert cap["track"] == "track-3"
    modelo = next(f for f in cap["starter_files"] if f["path"] == "modelo.py")
    for fn in (
        "dividir_datos",
        "construir_pipeline",
        "entrenar_evaluar",
        "matriz_confusion",
        "cv_media",
        "comparar_C",
        "predecir_con_umbral",
        "ranking_coeficientes",
    ):
        assert f"def {fn}(" in modelo["content"], fn


# ---------- capstone Track 4 (Deep Learning, numpy) ----------


@pytest.mark.asyncio
async def test_track4_capstone_seeded_and_listed(client, auth_headers):
    """El capstone MLP de Track 4 se seedea y aparece en la lista."""
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones", headers=auth_headers)
    assert r.status_code == 200, r.text
    slugs = [item["slug"] for item in r.json()["items"]]
    assert "track-4-mlp-desde-cero" in slugs


@pytest.mark.asyncio
async def test_track4_capstone_detail_no_hidden_tests(client, auth_headers):
    """Detalle expone tests_total=8 pero nunca los hidden_tests."""
    await _ensure_real_seeded()
    r = await client.get(
        "/api/v1/capstones/track-4-mlp-desde-cero", headers=auth_headers
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["track"] == "track-4"
    assert body["tests_total"] == 8
    assert "hidden_tests" not in body
    # Marcadores unicos de los hidden_tests (no presentes en starter/enunciado).
    assert "0.105360516" not in r.text
    assert "atol=1e-4" not in r.text


def test_track4_capstone_structure_integrity():
    """8 requisitos, 8 hidden_tests y el starter expone las 8 funciones."""
    from app.services.capstone_seed import CAPSTONES

    cap = next(c for c in CAPSTONES if c["slug"] == "track-4-mlp-desde-cero")
    assert len(cap["requirements"]) == 8
    assert len(cap["hidden_tests"]) == 8
    assert cap["track"] == "track-4"
    red = next(f for f in cap["starter_files"] if f["path"] == "red.py")
    for fn in (
        "inicializar_pesos",
        "forward",
        "bce",
        "backward",
        "actualizar",
        "entrenar",
        "predecir",
        "accuracy",
    ):
        assert f"def {fn}(" in red["content"], fn


# ---------- capstone Track 5 (AI Engineering, Nebula RAG) ----------


@pytest.mark.asyncio
async def test_track5_capstone_seeded_and_listed(client, auth_headers):
    """El capstone Nebula RAG de Track 5 se seedea y aparece en la lista."""
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones", headers=auth_headers)
    assert r.status_code == 200, r.text
    slugs = [item["slug"] for item in r.json()["items"]]
    assert "track-5-nebula-rag" in slugs


@pytest.mark.asyncio
async def test_track5_capstone_detail_no_hidden_tests(client, auth_headers):
    """Detalle expone tests_total=10 pero nunca los hidden_tests."""
    await _ensure_real_seeded()
    r = await client.get("/api/v1/capstones/track-5-nebula-rag", headers=auth_headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["track"] == "track-5"
    assert body["tests_total"] == 10
    assert "hidden_tests" not in body
    # Marcadores unicos de los hidden_tests (el LLM falso y sus guiones).
    assert "llm_terco" not in r.text
    assert "Tu pedido 1001 ya fue entregado" not in r.text


def test_track5_capstone_structure_integrity():
    """10 requisitos, 10 hidden_tests y cada modulo expone sus funciones."""
    from app.services.capstone_seed import CAPSTONES

    cap = next(c for c in CAPSTONES if c["slug"] == "track-5-nebula-rag")
    assert cap["track"] == "track-5"
    assert len(cap["requirements"]) == 10
    assert len(cap["hidden_tests"]) == 10
    archivos = {f["path"]: f["content"] for f in cap["starter_files"]}
    esperado = {
        "recuperacion.py": ["tokenizar", "embed_bow", "construir_indice", "recuperar"],
        "asistente.py": ["prompt_con_fuentes", "extraer_citas", "async def responder"],
        "herramientas.py": [
            "crear_herramientas",
            "parsear_accion",
            "ejecutar_herramienta",
            "async def ejecutar_agente",
        ],
        "nebula.py": ["async def atender"],
        "evaluacion.py": [
            "contiene_datos",
            "puntuar_fuentes",
            "parsear_veredicto",
            "async def evaluar",
        ],
    }
    for path, funciones in esperado.items():
        for fn in funciones:
            firma = fn if fn.startswith("async def") else f"def {fn}"
            assert f"{firma}(" in archivos[path], (path, fn)
    # Los tests se corrigen con un LLM falso: ninguno debe usar el real.
    for test in cap["hidden_tests"]:
        assert "llm_complete" not in test["code"], test["name"]


@pytest.mark.asyncio
async def test_el_seed_actualiza_un_capstone_sin_tocar_sus_entregas(
    client, auth_headers
):
    """Ampliar un capstone llega a los que ya estan en la base, con su id."""
    from sqlalchemy import select

    from app.services.capstone_seed import CAPSTONES

    slug = "track-0-del-pseudocodigo-al-python"
    await _ensure_real_seeded()
    async with async_session_maker() as session:
        cap = (
            await session.execute(select(Capstone).where(Capstone.slug == slug))
        ).scalar_one()
        cap_id, titulo = cap.id, cap.title
        # Como estaba antes de ampliarlo.
        cap.requirements = cap.requirements[:8]
        cap.hidden_tests = cap.hidden_tests[:8]
        cap.estimated_hours = 6
        await session.commit()

    enviado = await client.post(
        f"/api/v1/capstones/{slug}/submissions",
        headers=auth_headers,
        json={
            "files": [{"path": "algoritmos.py", "content": "x = 1"}],
            "tests_passed": 8,
            "tests_total": 8,
            "test_results": [],
        },
    )
    assert enviado.status_code == 201, enviado.text
    assert enviado.json()["status"] == "passed"

    await _ensure_real_seeded()

    datos = next(c for c in CAPSTONES if c["slug"] == slug)
    async with async_session_maker() as session:
        cap = (
            await session.execute(select(Capstone).where(Capstone.slug == slug))
        ).scalar_one()
        assert (cap.id, cap.title) == (cap_id, titulo)
        assert cap.requirements == datos["requirements"]
        assert cap.hidden_tests == datos["hidden_tests"]
        assert len(cap.hidden_tests) == 10
        assert cap.estimated_hours == 8
        entregas = (
            await session.execute(
                select(CapstoneSubmission).where(
                    CapstoneSubmission.capstone_id == cap_id,
                    CapstoneSubmission.id == enviado.json()["id"],
                )
            )
        ).scalars()
        assert [(e.status, e.tests_total) for e in entregas] == [("passed", 8)]
