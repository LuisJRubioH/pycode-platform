"""Cuadernos de celdas. El codigo se ejecuta en el navegador, no aqui."""

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import get_current_active_user
from app.models.user import User
from app.schemas.cuaderno import CuadernoOut
from app.services.cuadernos_service import obtener_cuaderno

router = APIRouter()


@router.get("/{slug}", response_model=CuadernoOut)
async def ver_cuaderno(slug: str, _: User = Depends(get_current_active_user)):
    """El cuaderno con sus celdas, sin soluciones ni comprobaciones."""
    cuaderno = obtener_cuaderno(slug)
    if cuaderno is None:
        raise HTTPException(status_code=404, detail="Cuaderno no encontrado")
    return cuaderno
