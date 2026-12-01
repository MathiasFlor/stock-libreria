from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# Argumentos condidionales: MIGRAR A PostgreSQL en un futuro
connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

# Coneccion a la base de datos
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
)

# Fabrica de sesiones, una sesion nueva por cada request HTTP
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Clase padre de la que heredan todos los modelos (tablas)
class Base(DeclarativeBase):
    pass

# Dependencia que abre y cierra la sesion automaticamente
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()