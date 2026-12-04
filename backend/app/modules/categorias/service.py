from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.categorias.model import Categoria
from app.modules.categorias.schema import CategoriaCreate, CategoriaUpdate


# LISTAR: Trae todas las categorias ordenadas alfabeticamente
def listar_categorias(db: Session, incluir_inactivas: bool = False) -> list[Categoria]:
    # Arma la consulta SQL: SELECT * FROM categorias ORDER BY nombre
    consulta = select(Categoria).order_by(Categoria.nombre)
    if not incluir_inactivas:
        # Si no pidieron inactivas, agrega el filtro: WHERE activa = True
        consulta = consulta.where(Categoria.activa.is_(True))
    # db.scalars (plural) ejecuta el SQL y devuelve una lista de objetos Categoria
    return list(db.scalars(consulta).all())


# BUSCAR POR ID: Trae una sola categoria o frena con error 404
def obtener_categoria_por_id(db: Session, categoria_id: int) -> Categoria:
    # db.scalar (singular) devuelve 1 solo objeto o None su no encontro nada
    categoria = db.scalar(
        select(Categoria).where(Categoria.id == categoria_id)
    )
    if not categoria:
        # raise corta la funcion en seco y le responde este error HTTP al cliente
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria no encontrada",
        )
    return categoria


# CREAR: Valida que el nombre no exista y guarda una fila nueva
def crear_categoria(db: Session, data: CategoriaCreate) -> Categoria:
    # .strip() borra espacios sobrantes al principio y al final (" Cuadernos " -> "Cuadernos")
    nombre_limpio = data.nombre.strip()
    existente = db.scalar(
        select(Categoria).where(
            # Compara todo en minusculas para que "Cuadernos" y "cuadernos" cuenten como iguales
            func.lower(Categoria.nombre) == nombre_limpio.lower())
    )
    if existente:
        if not existente.activa:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"La Categoria '{existente.nombre}' ya existe pero esta inactiva "
                    f"(ID {existente.id}). Podes reactivarla."
                ),
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una categoria con este nombre",
        )
     
    # Crea el objeto en memoria de Python (todavia no se escribio en .db)
    nueva = Categoria(nombre=nombre_limpio, descripcion=data.descripcion)
    db.add(nueva) # Anota el registro nuevo en la sesion
    db.commit() # Graba los cambios de verdad en SQLite
    db.refresh(nueva) # Recarga el objeto para traer el ID y fechas que genero la base
    return nueva


# ACTUALIZAR (PATCH): Edita solo los campos que mando el cliente
def actualizar_categoria(
    db: Session, categoria_id: int, data: CategoriaUpdate
) -> Categoria:
    # Reutiliza la busqueda: si el ID no existe, ya frena con 404 aca 
    categoria = obtener_categoria_por_id(db, categoria_id)
    
    # Pasa el schema a diccionario dejando SOLO lo que el cliente envio (ignora lo no enviado)
    cambios = data.model_dump(exclude_unset=True)
    
    # Solo valida duplicados si el cliente pidio modificar el nombre
    if "nombre" in cambios:
        # Frena si mandaron explicitamente {"nombre": null}
        if cambios["nombre"] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El nombre no puede ser nulo",
        )
        nombre_limpio = cambios["nombre"].strip()
        duplicado = db.scalar(
        select(Categoria).where(
            func.lower(Categoria.nombre) == nombre_limpio.lower(),
            # Ignora esta misma fila para permitir guardar su propio nombre sin error 409
            Categoria.id != categoria_id, 
        )
    )
        if duplicado:
            raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una categoria con ese nombre",
        )
            
        # Reemplaza el nombre por su version sin espacios (afuera del if duplicados)
        cambios["nombre"] = nombre_limpio
    
    # Recorre los campos enviados y los pisa uno por uno (ej: categoria.descripcion = "Escolar")
    for campo, valor in cambios.items():
        setattr(categoria, campo, valor)
    
    # Aca no hace falta db.add() porque SQLAlchemy ya conoce esta fila que trajo a la base 
    db.commit()
    db.refresh(categoria) # Recarga el objeto con la nueva fecha actualizado_en
    return categoria


# DESACTIVAR (Baja logica): Oculta la categoria sin borrarla de la base
def desactivar_categoria(db: Session, categoria_id: int) -> Categoria:
    categoria = obtener_categoria_por_id(db, categoria_id)
    # Nunca usamos db.delete() para no romper productos vinculados por Foreign Key
    categoria.activa = False
    db.commit()
    db.refresh(categoria)
    return categoria