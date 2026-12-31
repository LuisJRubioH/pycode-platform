"""Indice de la Referencia de Python (el panel lateral)."""

from pydantic import BaseModel


class EntradaIndice(BaseModel):
    slug: str
    titulo: str
    tipo: str


class GrupoIndice(BaseModel):
    titulo: str
    entradas: list[EntradaIndice]


class TemaIndice(BaseModel):
    tema: str
    titulo: str
    bloque: str
    grupos: list[GrupoIndice]


class SolucionEjercicio(BaseModel):
    solucion: str
