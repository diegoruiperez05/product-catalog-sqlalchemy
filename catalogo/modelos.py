"""Modelos de la base de datos."""

from sqlalchemy import CheckConstraint, Column, ForeignKey, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

LONGITUD_NOMBRE = 100
LONGITUD_DESCRIPCION = 200


class Base(DeclarativeBase):
    """Base declarativa de los modelos."""


# Tabla intermedia. La clave primaria compuesta impide asociaciones duplicadas.
producto_categoria = Table(
    "PRODUCTO_CATEGORIA",
    Base.metadata,
    Column(
        "producto_id", ForeignKey("PRODUCTO.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "categoria_id", ForeignKey("CATEGORIA.id", ondelete="CASCADE"), primary_key=True
    ),
)


class Producto(Base):
    __tablename__ = "PRODUCTO"
    __table_args__ = (
        CheckConstraint("nombre <> ''", name="producto_con_nombre"),
        CheckConstraint("cantidad >= 0", name="cantidad_no_negativa"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(LONGITUD_NOMBRE))
    descripcion: Mapped[str] = mapped_column(String(LONGITUD_DESCRIPCION))
    cantidad: Mapped[int]

    categorias: Mapped[list["Categoria"]] = relationship(
        secondary=producto_categoria,
        back_populates="productos",
        order_by="Categoria.id",
    )


class Categoria(Base):
    __tablename__ = "CATEGORIA"
    __table_args__ = (CheckConstraint("nombre <> ''", name="categoria_con_nombre"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(LONGITUD_NOMBRE), unique=True)

    productos: Mapped[list[Producto]] = relationship(
        secondary=producto_categoria,
        back_populates="categorias",
        order_by="Producto.id",
    )
