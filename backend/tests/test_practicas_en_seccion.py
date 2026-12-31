"""Las practicas pueden ir dentro de la seccion `##` a la que pertenecen."""

import dataclasses
import re
import unicodedata

import pytest
from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.learning import Exercise, Lesson
from app.services import lesson_seed
from app.services.lesson_seed import LESSON_TEMPLATES


def _slug(titulo: str) -> str:
    """Igual que `slugSeccion` de frontend/src/components/lessonSecciones.ts."""
    letras = unicodedata.normalize("NFD", titulo)
    sin = "".join(c for c in letras if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", sin).strip("-") or "seccion"


def _secciones(contenido: str) -> list[str]:
    en_codigo, titulos = False, []
    for linea in contenido.split("\n"):
        if re.match(r"\s*(```|~~~)", linea):
            en_codigo = not en_codigo
        elif not en_codigo and linea.startswith("## "):
            titulos.append(_slug(linea[3:].strip()))
    return titulos


def test_cada_section_anchor_del_seed_existe_en_su_leccion():
    for t in LESSON_TEMPLATES:
        secciones = _secciones(t.content)
        for e in t.exercises:
            if e.section_anchor is not None:
                assert len(e.section_anchor) <= 200
                assert _slug(e.section_anchor) in secciones, f"{t.title}/{e.title}"


@pytest.mark.asyncio
async def test_el_seed_guarda_la_seccion_y_la_api_la_devuelve(
    monkeypatch, client, auth_headers
):
    original = LESSON_TEMPLATES[0]

    async def sembrar(ancla):
        primero = dataclasses.replace(original.exercises[0], section_anchor=ancla)
        leccion = dataclasses.replace(
            original, exercises=[primero, *original.exercises[1:]]
        )
        monkeypatch.setattr(
            lesson_seed, "LESSON_TEMPLATES", [leccion, *LESSON_TEMPLATES[1:]]
        )
        async with async_session_maker() as db:
            await lesson_seed.seed_lessons_with_exercises(db)
            fila = (
                await db.execute(
                    select(Exercise)
                    .join(Lesson)
                    .where(
                        Lesson.title == original.title, Exercise.title == primero.title
                    )
                )
            ).scalar_one()
            return fila.id, fila.lesson_id, fila.section_anchor

    ejercicio, leccion, antes = await sembrar(None)
    assert antes is None
    try:
        assert await sembrar("Más práctica") == (ejercicio, leccion, "Más práctica")

        r = await client.get(f"/api/v1/lessons/{leccion}", headers=auth_headers)
        detalle = r.json()
        anclas = {e["id"]: e["section_anchor"] for e in detalle["exercises"]}
        assert anclas.pop(ejercicio) == "Más práctica"
        assert set(anclas.values()) == {None}
    finally:
        await sembrar(None)
