"""Un ejemplo con gráfica se puede abrir solo en el editor: tiene que importar
matplotlib y mostrar la figura sin apoyarse en los fragmentos anteriores."""

import ast
import builtins
import re

import pytest

from app.services.lesson_seed import LESSON_TEMPLATES

BLOQUE = re.compile(r"^```python\b[^\n]*\n(.*?)^```", re.S | re.M)
EJEMPLOS = [
    pytest.param(codigo, id=f"{leccion.title[:30]}-{n}")
    for leccion in LESSON_TEMPLATES
    for n, codigo in enumerate(BLOQUE.findall(leccion.content))
    if "plt." in codigo
]


def test_hay_ejemplos_con_graficas():
    assert len(EJEMPLOS) > 20


@pytest.mark.parametrize("codigo", EJEMPLOS)
def test_el_ejemplo_con_grafica_esta_completo(codigo):
    assert "plt.show()" in codigo
    arbol = ast.parse(codigo)
    definidos = set(dir(builtins))
    usados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.Import, ast.ImportFrom)):
            definidos |= {(a.asname or a.name).split(".")[0] for a in nodo.names}
        elif isinstance(nodo, (ast.FunctionDef, ast.ClassDef)):
            definidos.add(nodo.name)
        elif isinstance(nodo, ast.arg):
            definidos.add(nodo.arg)
        elif isinstance(nodo, ast.Name):
            (usados if isinstance(nodo.ctx, ast.Load) else definidos).add(nodo.id)
    assert not usados - definidos
