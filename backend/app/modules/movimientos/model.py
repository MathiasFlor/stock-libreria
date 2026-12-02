from decimal import Decimal
from enum import StrEnum
from datetime import datetime

from sqlalchemy import Enum as SQLEnum, ForeignKey, Integer, Numeric, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Tipos de cambio de stock
class TipoMovimiento(StrEnum):
    venta = "venta"
    devolucion = "devolucion"
    rotura = "rotura"
    reposicion = "reposicion"
    ajuste = "ajuste"
    

class MovimientoStock(Base):
    __tablename__ = "movimientos_stock"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    producto_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("productos.id"),
        nullable=False,
        index=True,
    )
    usuario_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
        index=True,
    )
    tipo: Mapped[TipoMovimiento] = mapped_column(
        SQLEnum(TipoMovimiento, native_enum=False, length=20),
        nullable=False,
        index=True,
    )
    cantidad: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    precio_unitario: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    observacion: Mapped[str | None] = mapped_column(String(255), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )