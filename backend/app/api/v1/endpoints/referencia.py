"""
Referencia de Python: material de consulta, publico y de solo lectura.

El limite va escrito en cada endpoint: el `default_limits` del limiter no se
aplica a las rutas incluidas bajo `/api/v1`.
"""

from fastapi import APIRouter, HTTPException, Request

from app.core.rate_limit import limiter
from app.schemas.referencia import (
    EntradaIndice,
    GrupoIndice,
    SolucionEjercicio,
    TemaIndice,
)
from app.services.referencia_service import (
    bloque_de,
    obtener_referencia,
    obtener_solucion,
)

router = APIRouter()


# Sin y con slash final, por el rewrite de Vercel (ver endpoints/lessons.py).
@router.get("", response_model=list[TemaIndice])
@router.get("/", response_model=list[TemaIndice], include_in_schema=False)
@limiter.limit("100/minute")
async def listar_referencia(request: Request):
    """Temas con sus grupos y entradas, para el panel lateral."""
    indice = []
    for slug, datos in obtener_referencia().items():
        entradas = {e["slug"]: e for e in datos["entradas"]}
        indice.append(
            TemaIndice(
                tema=slug,
                titulo=datos["tema"]["titulo"],
                bloque=bloque_de(slug),
                grupos=[
                    GrupoIndice(
                        titulo=grupo["titulo"],
                        entradas=[
                            EntradaIndice(
                                slug=s,
                                titulo=entradas[s]["titulo"],
                                tipo=entradas[s]["tipo"],
                            )
                            for s in grupo["entradas"]
                        ],
                    )
                    for grupo in datos["grupos"]
                ],
            )
        )
    return indice


@router.get("/{tema}")
@limiter.limit("100/minute")
async def ver_tema(tema: str, request: Request) -> dict:
    """Un tema completo, sin las soluciones de sus ejercicios."""
    datos = obtener_referencia().get(tema)
    if datos is None:
        raise HTTPException(status_code=404, detail="Tema no encontrado")
    return datos


@router.get("/{tema}/{entrada}/solucion", response_model=SolucionEjercicio)
@limiter.limit("100/minute")
async def ver_solucion(tema: str, entrada: str, request: Request):
    """La solucion va aparte: solo se envia cuando el alumno la pide."""
    solucion = obtener_solucion(tema, entrada)
    if solucion is None:
        raise HTTPException(status_code=404, detail="Ejercicio no encontrado")
    return SolucionEjercicio(solucion=solucion)
