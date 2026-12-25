"""Rutas de estudio."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rutas import RUTAS
from app.core.security import get_current_active_user
from app.core.tracks import track_title
from app.models.user import User
from app.schemas.rutas import RutaOut, RutasOut, RutaTrackOut
from app.services.rutas_service import (
    lecciones_completadas,
    lecciones_de_ruta,
    ruta_sugerida,
)

router = APIRouter()


# Sin y con slash final, por el rewrite de Vercel (ver endpoints/lessons.py).
@router.get("", response_model=RutasOut)
@router.get("/", response_model=RutasOut, include_in_schema=False)
async def list_routes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Rutas disponibles, con el avance del usuario y la ruta sugerida."""
    hechas = await lecciones_completadas(db, current_user.id)
    rutas = []
    for ruta in RUTAS:
        lecciones = await lecciones_de_ruta(db, ruta)
        rutas.append(
            RutaOut(
                slug=ruta.slug,
                titulo=ruta.titulo,
                descripcion=ruta.descripcion,
                requiere=ruta.requiere,
                tracks=[
                    RutaTrackOut(
                        track=track,
                        titulo=track_title(track),
                        opcional=track in ruta.tracks_opcionales,
                    )
                    for track in ruta.tracks
                ],
                lecciones_total=len(lecciones),
                lecciones_completadas=sum(1 for x in lecciones if x.id in hechas),
            )
        )
    return RutasOut(rutas=rutas, sugerida=await ruta_sugerida(db, current_user.id))
