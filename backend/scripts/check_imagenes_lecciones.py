"""
Falla si una leccion cita una imagen que el alumno no va a ver bien.

Recorre el `content` de los `LESSON_TEMPLATES` de `lesson_seed.py` y, por cada
`![texto](/lecciones/...)`, exige que el archivo exista en
`frontend/public/lecciones/`, que no pese mas de 300 KB y que tenga texto
alternativo, y lo mismo con su version para el modo oscuro (`x_oscuro.png` al
lado de `x.png`). Vercel responde 200 con `index.html` a una ruta que no existe, asi
que una ruta mal escrita no da 404: solo se ve la imagen rota.

Avisa (sin fallar) de los PNG que ninguna leccion usa.

Uso:
    cd backend && python scripts/check_imagenes_lecciones.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CARPETA = ROOT.parent / "frontend" / "public" / "lecciones"
MAX_BYTES = 300 * 1024

# Un ejemplo de Markdown dentro de codigo no pinta ninguna imagen.
CODIGO = re.compile(r"^(```|~~~).*?^\1|`[^`\n]*`", re.DOTALL | re.MULTILINE)
# El texto alternativo admite un nivel de corchetes: `![Matriz [2x2]](...)`.
IMAGEN = re.compile(
    r"!\[(?P<alt>(?:[^\[\]]|\[[^\[\]]*\])*)\]\(\s*<?/lecciones/(?P<ruta>[^\s)>]+)"
)


def revisar(
    lecciones: list[tuple[str, str]], carpeta: Path
) -> tuple[list[str], list[str]]:
    """Devuelve (errores, avisos) para pares (titulo, contenido)."""
    # Rutas tal como estan en disco: la comparacion distingue mayusculas, como
    # Vercel (Windows no lo haria).
    archivos = {
        p.relative_to(carpeta).as_posix(): p for p in carpeta.rglob("*") if p.is_file()
    }
    errores: list[str] = []
    usadas: set[str] = set()

    for titulo, contenido in lecciones:
        for imagen in IMAGEN.finditer(CODIGO.sub("", contenido)):
            ruta = unquote(re.split(r"[?#]", imagen["ruta"])[0])
            url = f"/lecciones/{ruta}"
            if not imagen["alt"].strip():
                errores.append(f"{titulo}: sin texto alternativo {url}")
            # El contenido cita la clara; Markdown.tsx busca la oscura al lado.
            for archivo in dict.fromkeys(
                (ruta, re.sub(r"\.png$", "_oscuro.png", ruta))
            ):
                usadas.add(archivo)
                if archivo not in archivos:
                    errores.append(f"{titulo}: no existe /lecciones/{archivo}")
                elif (peso := archivos[archivo].stat().st_size) > MAX_BYTES:
                    errores.append(
                        f"{titulo}: /lecciones/{archivo} pesa {peso // 1024} KB "
                        "(maximo 300 KB)"
                    )

    avisos = [
        f"ninguna leccion usa /lecciones/{ruta}"
        for ruta in sorted(archivos)
        if ruta.lower().endswith(".png") and ruta not in usadas
    ]
    return errores, avisos


def main() -> int:
    from app.services.lesson_seed import LESSON_TEMPLATES

    errores, avisos = revisar([(t.title, t.content) for t in LESSON_TEMPLATES], CARPETA)
    for aviso in avisos:
        print(f"AVISO: {aviso}")
    for error in errores:
        print(f"ERROR: {error}")
    print(
        f"{len(LESSON_TEMPLATES)} lecciones, {len(errores)} errores, "
        f"{len(avisos)} avisos"
    )
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
