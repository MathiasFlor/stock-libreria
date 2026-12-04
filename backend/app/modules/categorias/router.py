from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.categorias import service
from app.modules.categorias.schema import (
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
)

# Agrupa todas las rutas bajo /categorias en la documentacion
router = APIRouter(prefix="/categorias", tags=["Categorias"])


# GET /categorias/ -> Devuelve una LISTA de categorías en formato JSON (list[CategoriaResponse])
@router.get("/", response_model=list[CategoriaResponse])
def listar(
    incluir_inactivas: bool = False, #Query param opcional: ?incluir_inactivas=true
    db: Session = Depends(get_db), # Abre y cierra la sesion sola
):
    return service.listar_categorias(db, incluir_inactivas=incluir_inactivas)


# GET /categorias/1 -> {categoria_id} de la URL entra automáticamente en el parámetro categoria_id
@router.get("/{categoria_id}", response_model=CategoriaResponse)
def obtener(categoria_id: int, db: Session = Depends(get_db)):
    return service.obtener_categoria_por_id(db, categoria_id)


# POST /categorias/ -> Crea un registro nuevo y responde 201 Created en vez de 200 OK
@router.post("/", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear(
    data: CategoriaCreate, # Al ser un schema Pydantic, FastAPI lo lee y valida del JSON del body
    db: Session = Depends(get_db),
    ):
    return service.crear_categoria(db, data)


# PATCH /categorias/1 -> Combina ID de la URL + JSON parcial del body para editar solo lo enviado
@router.patch("/{categoria_id}", response_model=CategoriaResponse)
def actualizar(
    categoria_id: int,
    data: CategoriaUpdate,
    db: Session = Depends(get_db),
):
    return service.actualizar_categoria(db, categoria_id, data)


# DELETE /categorias/1 -> Ejecuta Soft Delete (activa = False) y devuelve la categoría actualizada
@router.delete("/{categoria_id}", response_model=CategoriaResponse)
def desactivar(categoria_id: int, db: Session = Depends(get_db)):
    return service.desactivar_categoria(db, categoria_id)