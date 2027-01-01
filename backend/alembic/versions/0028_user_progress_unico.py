"""una sola fila de progreso por usuario y leccion

Revision ID: 0028
Revises: 0027
Create Date: 2026-12-31

Abrir una leccion por primera vez en dos ventanas a la vez creaba dos filas, y
desde entonces esa leccion respondia 500. El indice unico lo impide en la base.

Si ya hubiera duplicados, la migracion se detiene sin borrar nada: decidir con
que fila se queda el alumno es de una persona. En ese caso el despliegue falla y
sigue sirviendo la version anterior.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0028"
down_revision: Union[str, None] = "0027"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

INDICE = "uq_user_progress_user_lesson"


def upgrade() -> None:
    repetidas = (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT COUNT(*) FROM (SELECT 1 FROM user_progress "
                "GROUP BY user_id, lesson_id HAVING COUNT(*) > 1) AS r"
            )
        )
        .scalar()
    )
    if repetidas:
        raise RuntimeError(
            f"user_progress tiene {repetidas} parejas (usuario, leccion) repetidas; "
            "hay que unificarlas antes de crear el indice unico."
        )
    op.create_index(INDICE, "user_progress", ["user_id", "lesson_id"], unique=True)


def downgrade() -> None:
    op.drop_index(INDICE, table_name="user_progress")
