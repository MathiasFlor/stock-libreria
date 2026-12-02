from decimal import Decimal
from enum import StrEnum
from datetime import datetime

from sqlalchemy import Enum as SQLEnum, ForeignKey, Integer, Numeric, String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Tipos de unidades disponibles para la venta
class UnidadMedida(StrEnum):
    unidad = "unidad"
    metro = "metro"
    servicio = "servicio"
    
   
class Producto(Base):
    __tablename__ = "productos"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    codigo: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    descripcion: Mapped[str | None] = mapped_column(String(255), nullable=True)
    categoria_id: Mapped[int] = mapped_column(
       Integer,
       ForeignKey("categorias.id"),
       nullable=False,
       index=True,
    )
    unidad_medida: Mapped[UnidadMedida] = mapped_column(
        SQLEnum(UnidadMedida, native_enum=False, length=20),
        default=UnidadMedida.unidad,
        nullable=False,
    )
    stock_actual: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    stock_minimo: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    precio_costo: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    porcentaje_iva: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("21.00"), nullable=False)
    porcentaje_ganancia: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("0.00"), nullable=False)
    precio_venta: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )