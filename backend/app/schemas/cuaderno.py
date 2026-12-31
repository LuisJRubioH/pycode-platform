"""Un cuaderno tal como lo ve el alumno."""

from typing import Literal

from pydantic import BaseModel


class CeldaOut(BaseModel):
    id: str
    tipo: Literal["texto", "codigo"]
    # "solucion" y "verificar" no estan: si una se colara, la respuesta falla.
    modo: Literal["fija", "completar"]
    fuente: str


class CuadernoOut(BaseModel):
    slug: str
    titulo: str
    resumen: str
    celdas: list[CeldaOut]
