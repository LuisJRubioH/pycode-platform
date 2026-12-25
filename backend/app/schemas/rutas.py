"""Schemas de las rutas de estudio."""

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.core.rutas import ruta_por_slug
from app.schemas.learning import LessonListResponse


class RutaTrackOut(BaseModel):
    track: str
    titulo: str
    opcional: bool


class RutaOut(BaseModel):
    slug: str
    titulo: str
    descripcion: str
    requiere: Optional[str]
    tracks: List[RutaTrackOut]
    lecciones_total: int
    lecciones_completadas: int


class RutasOut(BaseModel):
    rutas: List[RutaOut]
    sugerida: Optional[str]


class RutaLessonsOut(BaseModel):
    """Respuesta de `GET /lessons?route=<slug>`."""

    route: str
    lessons: List[LessonListResponse]
    antes_de_empezar: List[LessonListResponse]


class RutaActivaOut(BaseModel):
    route: Optional[str]


class RutaActivaIn(BaseModel):
    # Obligatorio pero anulable: `null` borra la elección, `{}` es un error.
    route: Optional[str] = Field(...)

    @field_validator("route")
    @classmethod
    def _ruta_conocida(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and ruta_por_slug(value) is None:
            raise ValueError("ruta desconocida")
        return value
