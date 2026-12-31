"""NumPy en tres lecciones, sin perder el progreso

Revision ID: 0027
Revises: 0026
Create Date: 2026-12-31

«NumPy esencial» pasa a ser «NumPy 1» con el mismo id, y dos de sus practicas
se mudan a «NumPy 2» con el suyo. Tiene que correr antes del seed, que empareja
por titulo: sin ella crearia todo de nuevo y borraria las dos practicas con sus
envios. NumPy 2 todavia no existe en ese momento, asi que se crea aqui con lo
minimo y el seed la completa. En una base vacia no hace nada.
"""

from datetime import datetime
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0027"
down_revision: Union[str, None] = "0026"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ANTES = "NumPy esencial: arrays y broadcasting"
NUMPY_1 = "NumPy 1 · El ndarray: crear, inspeccionar e indexar"
NUMPY_2 = "NumPy 2 · Operar con arrays: vectorización, agregaciones y broadcasting"
SE_MUDAN = ("ReLU sin loops", "Centrar una matriz por columna")

lecciones = sa.table(
    "lessons",
    sa.column("id", sa.Integer),
    sa.column("title", sa.String),
    sa.column("track", sa.String),
    sa.column("category", sa.String),
    sa.column("order", sa.Integer),
    sa.column("prerequisites", sa.JSON),
    sa.column("created_at", sa.DateTime),
    sa.column("updated_at", sa.DateTime),
    sa.column("is_active", sa.Boolean),
)
practicas = sa.table(
    "exercises",
    sa.column("lesson_id", sa.Integer),
    sa.column("title", sa.String),
)


def _id(titulo: str) -> int | None:
    return (
        op.get_bind()
        .execute(
            sa.select(lecciones.c.id).where(
                lecciones.c.title == titulo, lecciones.c.track == "track-2"
            )
        )
        .scalar_one_or_none()
    )


def _renombrar(leccion: int, titulo: str) -> None:
    op.get_bind().execute(
        lecciones.update().where(lecciones.c.id == leccion).values(title=titulo)
    )


def _mudar(origen: int, destino: int) -> None:
    op.get_bind().execute(
        practicas.update()
        .where(practicas.c.lesson_id == origen, practicas.c.title.in_(SE_MUDAN))
        .values(lesson_id=destino)
    )


def upgrade() -> None:
    primera = _id(ANTES)
    if primera is None:
        return
    _renombrar(primera, NUMPY_1)
    if _id(NUMPY_2) is None:
        ahora = datetime.utcnow()
        op.get_bind().execute(
            lecciones.insert().values(
                title=NUMPY_2,
                track="track-2",
                category="numpy",
                order=12,
                prerequisites=[primera],
                created_at=ahora,
                updated_at=ahora,
                is_active=True,
            )
        )
    _mudar(primera, _id(NUMPY_2))


def downgrade() -> None:
    primera = _id(NUMPY_1)
    if primera is None:
        return
    segunda = _id(NUMPY_2)
    if segunda is not None:
        _mudar(segunda, primera)
        # No se borra: puede tener envios de sus practicas nuevas. Se oculta, y
        # el seed la vuelve a activar si se aplica otra vez la migracion.
        op.get_bind().execute(
            lecciones.update().where(lecciones.c.id == segunda).values(is_active=False)
        )
    _renombrar(primera, ANTES)
