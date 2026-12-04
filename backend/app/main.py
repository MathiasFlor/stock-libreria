from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.modules.categorias.model import Categoria
from app.modules.movimientos.model import MovimientoStock
from app.modules.productos.model import Producto
from app.modules.usuarios.model import Usuario
from app.modules.categorias.router import router as categorias_router

# Crea las tablas si todavía no existen (en producción se usa Alembic)
Base.metadata.create_all(bind=engine)

# Instancia principal de la aplicacion web
app = FastAPI(title=settings.APP_NAME, version="0.1.0")

# Decorador que registra una ruta HTTP GET
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }
    
app.include_router(categorias_router)