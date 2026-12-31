"""Cuadernos: formato, que las soluciones no salgan y que el contenido funcione."""

import copy
import sys
from unittest.mock import MagicMock

import pytest

from app.services.cuadernos_service import (
    CARPETA,
    CUADERNOS,
    CuadernoInvalido,
    etiqueta,
    fuente,
    leer_cuaderno,
    validar_cuaderno,
)


@pytest.fixture
def base() -> dict:
    return copy.deepcopy(leer_cuaderno("optimizadores"))


def _celda(datos: dict, id_: str) -> dict:
    return next(c for c in datos["cells"] if c["id"] == id_)


def test_todos_los_archivos_estan_en_la_lista():
    assert sorted(CUADERNOS) == sorted(p.stem for p in CARPETA.glob("*.ipynb"))


@pytest.mark.parametrize(
    "romper, mensaje",
    [
        (lambda d: _celda(d, "gd").update(outputs=[{}]), "tiene salidas"),
        (lambda d: _celda(d, "gd").update(execution_count=3), "tiene salidas"),
        (lambda d: _celda(d, "gd").update(id="intro"), "ids repetidos"),
        (lambda d: _celda(d, "gd").update(id="con espacio"), "id invalido"),
        (lambda d: _celda(d, "gd")["metadata"].update(tags=["complear"]), "desconoc"),
        (lambda d: d["cells"].remove(_celda(d, "gd-solucion")), "su 'solucion'"),
        (lambda d: d["cells"].remove(_celda(d, "gd")), "su 'solucion'"),
        (lambda d: d["metadata"].pop("pycode"), "titulo o resumen"),
        (lambda d: d.update(nbformat_minor=4), "4.5"),
    ],
)
def test_un_cuaderno_mal_armado_no_pasa(base, romper, mensaje):
    romper(base)
    with pytest.raises(CuadernoInvalido, match=mensaje):
        validar_cuaderno("prueba", base)


def _ejecutar(datos: dict, monkeypatch, *, con_solucion: bool) -> dict[str, str]:
    """Corre el cuaderno en orden; devuelve el error de cada celda que falla."""
    # matplotlib no es dependencia del backend: aqui solo importan los numeros.
    monkeypatch.setitem(sys.modules, "matplotlib", MagicMock())
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", MagicMock())
    espacio: dict = {}
    errores = {}
    for celda in datos["cells"]:
        tipo = etiqueta(celda)
        if celda["cell_type"] != "code" or (tipo == "solucion" and not con_solucion):
            continue
        try:
            exec(compile(fuente(celda), celda["id"], "exec"), espacio)
        except Exception as error:
            errores[celda["id"]] = str(error)
    return errores


@pytest.mark.parametrize("nombre", CUADERNOS)
def test_con_la_solucion_todo_pasa(nombre, monkeypatch):
    assert _ejecutar(leer_cuaderno(nombre), monkeypatch, con_solucion=True) == {}


@pytest.mark.parametrize("nombre", CUADERNOS)
def test_sin_completar_no_aprueba_ninguna_verificacion(nombre, monkeypatch):
    datos = leer_cuaderno(nombre)
    errores = _ejecutar(datos, monkeypatch, con_solucion=False)
    assert {c["id"] for c in datos["cells"] if etiqueta(c) == "verificar"} <= set(
        errores
    )
    # La celda para completar se puede ejecutar tal cual, sin error.
    assert not {c["id"] for c in datos["cells"] if etiqueta(c) == "completar"} & set(
        errores
    )


def test_sin_completar_el_error_dice_que_hacer(base, monkeypatch):
    errores = _ejecutar(base, monkeypatch, con_solucion=False)
    assert "Primero completa la función paso_gd" in errores["gd-recorrido"]


def test_lo_que_afirma_el_texto_es_cierto(base, monkeypatch):
    """El cuaderno dice que optimizador baja mas y desde que tasa diverge."""
    monkeypatch.setitem(sys.modules, "matplotlib", MagicMock())
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", MagicMock())
    e: dict = {}
    for celda in base["cells"]:
        if celda["cell_type"] == "code":
            exec(fuente(celda), e)
    final = {k: e["perdida"](p[-1]) for k, p in e["caminos"].items()}
    assert final["momentum"] < final["Adam"] < final["descenso de gradiente"]
    inicio = e["perdida"](e["INICIO"])
    assert e["perdida"](e["recorrer_gd"](0.081)[-1]) > inicio
    assert e["perdida"](e["recorrer_gd"](0.079)[-1]) < inicio
    # Actividad 3: tiene respuesta, y no es la tasa de partida.
    assert final["Adam"] > 0.03
    assert any(
        e["perdida"](e["recorrer_adam"](t / 20)[-1]) < 0.03 for t in range(1, 40)
    )


@pytest.mark.asyncio
async def test_la_api_no_envia_soluciones_ni_comprobaciones(client, auth_headers):
    r = await client.get("/api/v1/cuadernos/optimizadores", headers=auth_headers)
    assert r.status_code == 200, r.text
    cuerpo = r.json()
    ids = [c["id"] for c in cuerpo["celdas"]]
    assert "gd" in ids and "gd-solucion" not in ids and "gd-verificar" not in ids
    assert "w - tasa * g" not in r.text and "assert " not in r.text
    assert {c["modo"] for c in cuerpo["celdas"]} == {"fija", "completar"}


@pytest.mark.asyncio
async def test_api_pide_sesion_y_404_si_no_existe(client, auth_headers):
    assert (await client.get("/api/v1/cuadernos/optimizadores")).status_code == 401
    r = await client.get("/api/v1/cuadernos/../secreto", headers=auth_headers)
    assert r.status_code == 404
    r = await client.get("/api/v1/cuadernos/otro", headers=auth_headers)
    assert r.status_code == 404
