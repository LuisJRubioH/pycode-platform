"""
Referencia de Python: ningun ejemplo roto, todos los metodos cubiertos y una
API publica de solo lectura sobre los JSON de `app/data/referencia/`.
"""

import copy
import json
import subprocess
import sys

import pytest

from app.services.referencia_service import (
    TEMAS,
    ReferenciaInvalida,
    obtener_referencia,
    obtener_solucion,
    preparar_tema,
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
    # Con paquetes, la salida es la de Pyodide 0.26.4: otra version de numpy y
    # enteros de 32 bits. Aqui no coincidiria aunque el ejemplo este bien.
    if not datos.get("paquetes")
    for entrada in datos["entradas"]
    for n, ejemplo in enumerate(entrada["ejemplos"], 1)
]
EJERCICIOS = [
    pytest.param(tema, entrada, id=f"{tema}-{entrada['slug']}")
    for tema, datos in REFERENCIA.items()
    for entrada in datos["entradas"]
    if "ejercicio" in entrada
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


@pytest.mark.parametrize("tema, entrada", EJERCICIOS)
def test_el_ejercicio_solo_pasa_resuelto(tema, entrada):
    ejercicio = entrada["ejercicio"]

    exec(f"{obtener_solucion(tema, entrada['slug'])}\n{ejercicio['tests']}", {})
    # Cualquier error vale: el codigo inicial puede no llegar al assert.
    with pytest.raises(Exception):  # noqa: B017
        exec(f"{ejercicio['inicial']}\n{ejercicio['tests']}", {})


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


EJERCICIO = {
    "titulo": "Área del círculo",
    "enunciado": "Escribe `area(r)`.",
    "inicial": "def area(r):\n    pass\n",
    "solucion": "def area(r):\n    return 3 * r * r\n",
    "tests": "assert area(1) == 3\n",
}


def test_un_grupo_puede_traer_varios_ejercicios():
    datos = copy.deepcopy(REFERENCIA["tuplas"])
    datos["grupos"][0]["ejercicio"] = [EJERCICIO, EJERCICIO | {"titulo": "Otro"}]
    validar_tema("tuplas", datos)

    visible, _ = preparar_tema(datos)

    assert visible["grupos"][0]["entradas"][-2:] == [
        "ejercicio-area-del-circulo",
        "ejercicio-otro",
    ]


def test_el_ejercicio_es_la_ultima_entrada_de_su_grupo():
    datos = copy.deepcopy(REFERENCIA["tuplas"])
    datos["grupos"][0]["ejercicio"] = EJERCICIO

    visible, soluciones = preparar_tema(datos)

    slug = visible["grupos"][0]["entradas"][-1]
    assert slug == "ejercicio-area-del-circulo"
    entrada = visible["entradas"][-1]
    assert entrada["titulo"] == "Ejercicio: área del círculo"
    assert entrada["ejercicio"] == {k: EJERCICIO[k] for k in ("inicial", "tests")}
    assert soluciones == {slug: EJERCICIO["solucion"]}


@pytest.mark.parametrize(
    "ejercicio",
    [
        {k: v for k, v in EJERCICIO.items() if k != "tests"},
        EJERCICIO | {"solucion": None},
        EJERCICIO | {"inicial": ""},
        [EJERCICIO, EJERCICIO | {"tests": ""}],
        "texto",
    ],
)
def test_un_ejercicio_incompleto_no_carga(ejercicio):
    datos = copy.deepcopy(REFERENCIA["tuplas"])
    datos["grupos"][0]["ejercicio"] = ejercicio

    with pytest.raises(ReferenciaInvalida):
        validar_tema("tuplas", datos)


@pytest.mark.parametrize("url", ["/api/v1/referencia", "/api/v1/referencia/"])
async def test_listado_sin_autenticacion(client, url):
    respuesta = await client.get(url)

    assert respuesta.status_code == 200
    temas = respuesta.json()
    assert [t["tema"] for t in temas] == list(TEMAS)
    assert set(temas[0]) == {"tema", "titulo", "bloque", "grupos"}
    assert set(temas[0]["grupos"][0]) == {"titulo", "entradas"}
    for tema in temas:
        entradas = [e for g in tema["grupos"] for e in g["entradas"]]
        assert len(entradas) == len(REFERENCIA[tema["tema"]]["entradas"])
        assert all(set(e) == {"slug", "titulo", "tipo"} for e in entradas)


async def test_un_tema_completo(client):
    respuesta = await client.get("/api/v1/referencia/diccionarios")

    assert respuesta.status_code == 200
    assert respuesta.json() == REFERENCIA["diccionarios"]


async def test_la_solucion_solo_se_envia_si_se_pide(client):
    tema = (await client.get("/api/v1/referencia/numpy")).json()
    ejercicio = next(e for e in tema["entradas"] if e["tipo"] == "ejercicio")
    respuesta = await client.get(
        f"/api/v1/referencia/numpy/{ejercicio['slug']}/solucion"
    )

    assert respuesta.status_code == 200
    solucion = respuesta.json()["solucion"]
    assert "return" in solucion
    # Se busca en todo el JSON, no solo en la entrada.
    assert json.dumps(solucion)[1:-1] not in json.dumps(tema)
    assert '"solucion"' not in json.dumps(tema)


@pytest.mark.parametrize(
    "ruta", ["numpy/ndarray/solucion", "tuplas/nada/solucion", "nada/nada/solucion"]
)
async def test_solucion_que_no_existe(client, ruta):
    assert (await client.get(f"/api/v1/referencia/{ruta}")).status_code == 404


async def test_los_temas_van_en_su_bloque(client):
    temas = (await client.get("/api/v1/referencia")).json()
    bloques = {t["tema"]: t["bloque"] for t in temas}

    assert bloques["cadenas"] == "Python"
    assert bloques["numpy"] == "Python para ciencia de datos"


async def test_tema_que_no_existe(client):
    respuesta = await client.get("/api/v1/referencia/enlaces")

    assert respuesta.status_code == 404


@pytest.mark.parametrize("url", ["/api/v1/referencia", "/api/v1/referencia/tuplas"])
async def test_tiene_rate_limit(client, url):
    codigos = [(await client.get(url)).status_code for _ in range(101)]

    assert codigos == [200] * 100 + [429]
