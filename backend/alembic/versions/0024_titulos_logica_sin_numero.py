"""titulos de la ruta de Logica sin numero

Revision ID: 0024
Revises: 0023
Create Date: 2026-12-30

Renombra las 10 lecciones de track-0. Tiene que correr antes del seed, que
empareja por titulo: sin ella crearia 10 lecciones nuevas y dejaria el progreso
en las viejas. No toca ids, ejercicios ni progreso. En una base vacia no hace
nada.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0024"
down_revision: Union[str, None] = "0023"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# fmt: off
TITULOS = (
    ("Fundamentos 1 · Que es un algoritmo", "Fundamentos · Qué es un algoritmo"),
    ("Fundamentos 2 · Variables, tipos y expresiones", "Fundamentos · Variables, tipos y expresiones"),  # noqa: E501
    ("Fundamentos 3 · Traza de ejecucion", "Fundamentos · Traza de ejecución"),
    ("Fundamentos 4 · Condicionales", "Fundamentos · Condicionales"),
    ("Fundamentos 5 · Bucles", "Fundamentos · Bucles"),
    ("Fundamentos 6 · Diagramas de flujo", "Fundamentos · Diagramas de flujo"),
    ("Fundamentos 7 · Descomposicion", "Fundamentos · Descomposición"),
    ("Fundamentos 8 · Arreglos y recorridos", "Fundamentos · Arreglos y recorridos"),
    ("Fundamentos 9 · Algoritmos clasicos", "Fundamentos · Algoritmos clásicos"),
    ("Fundamentos 10 · Cuanto cuesta un algoritmo", "Fundamentos · Cuánto cuesta un algoritmo"),  # noqa: E501
)
# fmt: on

_RENOMBRAR = sa.text(
    "UPDATE lessons SET title = :nuevo WHERE track = 'track-0' AND title = :actual"
)


def upgrade() -> None:
    for viejo, nuevo in TITULOS:
        op.get_bind().execute(_RENOMBRAR, {"actual": viejo, "nuevo": nuevo})


def downgrade() -> None:
    for viejo, nuevo in TITULOS:
        op.get_bind().execute(_RENOMBRAR, {"actual": nuevo, "nuevo": viejo})
