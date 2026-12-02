from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Datos que exigimos al CREAR (POST)
class CategoriaCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=255)
    
    
# Datos que aceptamos al EDITAR parcialmente (PATCH)
class CategoriaUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=255)
    activa: bool | None = None
    
    
# Datos que DEVOLVEMOS al frontend (GET / respuestas)
class CategoriaResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    activa: bool
    creado_en: datetime
    actualizado_en: datetime
    
    model_config = ConfigDict(from_attributes=True)