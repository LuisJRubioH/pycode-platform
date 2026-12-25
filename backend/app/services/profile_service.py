"""Acceso al perfil del usuario (`user_profiles`, 1:1 con `users`)."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import UserProfile


async def get_profile(db: AsyncSession, user_id: int) -> UserProfile | None:
    result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    return result.scalar_one_or_none()


async def get_or_create_profile(db: AsyncSession, user_id: int) -> UserProfile:
    """Devuelve el perfil; si no existe lo crea (el commit es del llamador)."""
    profile = await get_profile(db, user_id)
    if profile:
        return profile

    profile = UserProfile(user_id=user_id)
    try:
        # SAVEPOINT: si otra petición lo creó a la vez, se deshace solo este
        # INSERT y la sesión (con el usuario ya cargado) sigue siendo usable.
        async with db.begin_nested():
            db.add(profile)
    except IntegrityError:
        existente = await get_profile(db, user_id)
        if existente is None:
            raise
        return existente
    return profile
