"""
Las imagenes que citan las lecciones existen, pesan poco y tienen texto
alternativo. La comprobacion vive en `scripts/check_imagenes_lecciones.py`.
"""

import importlib.util
from pathlib import Path

_RUTA = Path(__file__).resolve().parents[1] / "scripts" / "check_imagenes_lecciones.py"
_spec = importlib.util.spec_from_file_location("check_imagenes", _RUTA)
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def _png(carpeta: Path, ruta: str, tamano: int = 10, oscura: int = 10) -> None:
    """La figura y, si `oscura` no es 0, su version para el modo oscuro."""
    archivo = carpeta / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_bytes(b"x" * tamano)
    if oscura:
        archivo.with_name(f"{archivo.stem}_oscuro.png").write_bytes(b"x" * oscura)


def test_el_repo_actual_pasa():
    assert check.main() == 0


def test_imagen_correcta_no_da_errores_ni_avisos(tmp_path):
    _png(tmp_path, "roc/curva.png", check.MAX_BYTES)
    contenido = 'Antes ![Curva [ROC]](/lecciones/roc/curva.png "titulo") despues'

    assert check.revisar([("L", contenido)], tmp_path) == ([], [])


def test_falla_si_el_archivo_no_existe(tmp_path):
    errores, _ = check.revisar([("L", "![a](/lecciones/no.png)")], tmp_path)

    assert errores == [
        "L: no existe /lecciones/no.png",
        "L: no existe /lecciones/no_oscuro.png",
    ]


def test_falla_si_falta_o_pesa_de_mas_la_version_oscura(tmp_path):
    _png(tmp_path, "a.png", oscura=0)
    _png(tmp_path, "b.png", oscura=check.MAX_BYTES + 1)
    contenido = "![a](/lecciones/a.png) ![b](/lecciones/b.png)"

    errores, _ = check.revisar([("L", contenido)], tmp_path)

    assert errores == [
        "L: no existe /lecciones/a_oscuro.png",
        "L: /lecciones/b_oscuro.png pesa 300 KB (maximo 300 KB)",
    ]


def test_las_mayusculas_importan(tmp_path):
    _png(tmp_path, "Curva.png")

    errores, _ = check.revisar([("L", "![a](/lecciones/curva.png)")], tmp_path)

    assert "L: no existe /lecciones/curva.png" in errores


def test_falla_si_pesa_de_mas(tmp_path):
    _png(tmp_path, "grande.png", check.MAX_BYTES + 1)

    errores, _ = check.revisar([("L", "![a](/lecciones/grande.png)")], tmp_path)

    assert len(errores) == 1 and "300 KB" in errores[0]


def test_falla_si_el_texto_alternativo_esta_vacio(tmp_path):
    _png(tmp_path, "a.png")

    errores, _ = check.revisar([("L", "![  ](/lecciones/a.png)")], tmp_path)

    assert errores == ["L: sin texto alternativo /lecciones/a.png"]


def test_avisa_de_los_png_sin_usar(tmp_path):
    _png(tmp_path, "sobra/x.png", oscura=0)

    assert check.revisar([("L", "sin imagenes")], tmp_path) == (
        [],
        ["ninguna leccion usa /lecciones/sobra/x.png"],
    )


def test_ignora_los_ejemplos_dentro_de_codigo(tmp_path):
    contenido = "```markdown\n![a](/lecciones/no.png)\n```\ny `![](/lecciones/n.png)`"

    assert check.revisar([("L", contenido)], tmp_path) == ([], [])
