"""renombra un ejercicio "Contar palabras" a "Frecuencia de palabras"

Revision ID: 0022
Revises: 0021
Create Date: 2026-12-25

Habia dos ejercicios titulados "Contar palabras". El de "Listas, Tuplas y
Diccionarios" (id 2723 en produccion) pasa a llamarse "Frecuencia de palabras".

El seed busca cada ejercicio por titulo y borra los que ya no estan en la
plantilla. Renombrar aqui, antes de que corra el seed, conserva el id y lo que
apunte a el. El resto del ejercicio lo actualiza el seed.

Se filtra por id y por titulo actual: en una base sin esa fila (la de los
tests, o una sembrada de cero) no hace nada.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0022"
down_revision: Union[str, None] = "0021"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


EXERCISE_ID = 2723
TITULO_ANTERIOR = "Contar palabras"
TITULO_NUEVO = "Frecuencia de palabras"


def _renombrar(de: str, a: str) -> None:
    op.execute(
        sa.text(
            "UPDATE exercises SET title = :a WHERE id = :id AND title = :de"
        ).bindparams(a=a, id=EXERCISE_ID, de=de)
    )


def upgrade() -> None:
    _renombrar(TITULO_ANTERIOR, TITULO_NUEVO)


def downgrade() -> None:
    _renombrar(TITULO_NUEVO, TITULO_ANTERIOR)
