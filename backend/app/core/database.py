from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# Argumentos condicionales: MIGRAR A PostgreSQL en un futuro
connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

# Conexion a la base de datos
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
)

## SQLite ignora las Foreign Keys por defecto; este bloque las enciende sin romper PostgreSQL
if settings.DATABASE_URL.startswith("sqlite"): # Solo se ejecuta si estás usando SQLite
    @event.listens_for(engine, "connect") # Se dispara solo cada vez que engine abre una conexión nueva
    def activar_fk_sqlite(dbapi_connection, connection_record): # SQLAlchemy siempre entrega estos 2 datos (acá solo usamos el 1°)
        cursor = dbapi_connection.cursor() # Abre un "mensajero" para mandar una orden SQL directa a SQLite
        cursor.execute("PRAGMA foreign_keys=ON") # Activa la validación estricta de Foreign Keys en esta conexión
        cursor.close() # Cierra el mensajero para dejar todo limpio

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