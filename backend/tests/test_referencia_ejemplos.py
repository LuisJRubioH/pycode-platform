"""
Referencia de Python: ningun ejemplo roto, todos los metodos cubiertos y una
API publica de solo lectura sobre los JSON de `app/data/referencia/`.
"""

import copy
import subprocess
import sys

import pytest

from app.services.referencia_service import (
    TEMAS,
    ReferenciaInvalida,
    obtener_referencia,
    validar_tema,
)

REFERENCIA = obtener_referencia()
TIPOS = {
    "cadenas": str,
    "listas": list,
    "tuplas": tuple,
    "conjuntos": set,
    "diccionarios": dict,
}
# El editor de PyCode admite `await` fuera de una funcion; un archivo .py, no.
CON_AWAIT = """
import ast, asyncio, inspect, sys
codigo = compile(sys.argv[1], "<ejemplo>", "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
pendiente = eval(codigo, {"__name__": "__main__"})
if inspect.iscoroutine(pendiente):
    asyncio.run(pendiente)
"""
EJEMPLOS = [
    pytest.param(ejemplo, id=f"{tema}-{entrada['slug']}-{n}")
    for tema, datos in REFERENCIA.items()
    for entrada in datos["entradas"]
    for n, ejemplo in enumerate(entrada["ejemplos"], 1)
]


@pytest.mark.parametrize("ejemplo", EJEMPLOS)
def test_el_ejemplo_imprime_su_salida(ejemplo):
    codigo = ejemplo["codigo"]
    argumentos = [CON_AWAIT, codigo] if "await main()" in codigo else [codigo]
    # -X utf8: sin el, la consola cp1252 de Windows no puede con varios textos.
    proceso = subprocess.run(
        [sys.executable, "-I", "-X", "utf8", "-c", *argumentos],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )

    assert proceso.returncode == 0, proceso.stderr
    assert proceso.stdout == ejemplo["salida"]


@pytest.mark.parametrize("tema", TIPOS)
def test_estan_todos_los_metodos_publicos(tema):
    cubiertos = {
        e.get("metodo", e["slug"])
        for e in REFERENCIA[tema]["entradas"]
        if e["tipo"] == "metodo"
    }

    assert cubiertos == {m for m in dir(TIPOS[tema]) if not m.startswith("_")}


def _ver_tambien_roto(datos):
    datos["entradas"][0]["ver_tambien"] = ["no-existe"]


def _grupo_roto(datos):
    datos["grupos"][0]["entradas"].append("no-existe")


def _slug_repetido(datos):
    datos["entradas"].append(datos["entradas"][0])


def _entrada_sin_grupo(datos):
    datos["grupos"][0]["entradas"].pop()


@pytest.mark.parametrize(
    "romper", [_ver_tambien_roto, _grupo_roto, _slug_repetido, _entrada_sin_grupo]
)
def test_un_tema_mal_armado_no_carga(romper):
    datos = copy.deepcopy(REFERENCIA["tuplas"])
    romper(datos)

    with pytest.raises(ReferenciaInvalida):
        validar_tema("tuplas", datos)


@pytest.mark.parametrize("url", ["/api/v1/referencia", "/api/v1/referencia/"])
async def test_listado_sin_autenticacion(client, url):
    respuesta = await client.get(url)

    assert respuesta.status_code == 200
    temas = respuesta.json()
    assert [t["tema"] for t in temas] == list(TEMAS)
    assert set(temas[0]) == {"tema", "titulo", "grupos"}
    assert set(temas[0]["grupos"][0]) == {"titulo", "entradas"}
    for tema in temas:
        entradas = [e for g in tema["grupos"] for e in g["entradas"]]
        assert len(entradas) == len(REFERENCIA[tema["tema"]]["entradas"])
        assert all(set(e) == {"slug", "titulo", "tipo"} for e in entradas)


async def test_un_tema_completo(client):
    respuesta = await client.get("/api/v1/referencia/diccionarios")

    assert respuesta.status_code == 200
    assert respuesta.json() == REFERENCIA["diccionarios"]


async def test_tema_que_no_existe(client):
    respuesta = await client.get("/api/v1/referencia/enlaces")

    assert respuesta.status_code == 404


@pytest.mark.parametrize("url", ["/api/v1/referencia", "/api/v1/referencia/tuplas"])
async def test_tiene_rate_limit(client, url):
    codigos = [(await client.get(url)).status_code for _ in range(101)]

    assert codigos == [200] * 100 + [429]
