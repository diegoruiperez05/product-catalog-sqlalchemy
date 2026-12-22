"""Operaciones CRUD sobre productos y categorías.

Las funciones reciben la sesión y los datos ya leídos, de modo que las
comparten la aplicación de consola y la interfaz web. Si algo no es válido
lanzan ``ErrorCatalogo`` con un mensaje para el usuario.
"""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from catalogo.modelos import (
    LONGITUD_DESCRIPCION,
    LONGITUD_NOMBRE,
    Categoria,
    Producto,
)

ENTERO_MAXIMO = 2**63 - 1  # Mayor entero que admite SQLite.


class ErrorCatalogo(Exception):
    """Error que se puede mostrar directamente al usuario."""


# --- Productos ---


def insertar_producto(
    session: Session, nombre: str, descripcion: str, cantidad: int
) -> Producto:
    producto = Producto(
        nombre=_validar_texto(nombre, "El nombre", LONGITUD_NOMBRE),
        descripcion=_validar_texto(descripcion, "La descripción", LONGITUD_DESCRIPCION),
        cantidad=_validar_cantidad(cantidad),
    )
    session.add(producto)
    _guardar(session)
    return producto


def listar_productos(session: Session) -> Sequence[Producto]:
    consulta = select(Producto).options(selectinload(Producto.categorias))
    return session.scalars(consulta.order_by(Producto.id)).all()


def buscar_producto(session: Session, producto_id: int) -> Producto:
    producto = session.get(Producto, producto_id)
    if producto is None:
        raise ErrorCatalogo("No se encontró un producto con ese ID.")
    return producto


def actualizar_producto(
    session: Session,
    producto_id: int,
    nombre: str | None = None,
    descripcion: str | None = None,
    cantidad: int | None = None,
) -> Producto:
    """Actualiza los campos indicados; los que son ``None`` no cambian."""
    producto = buscar_producto(session, producto_id)

    # Se valida todo antes de modificar nada para no dejar cambios a medias.
    cambios = {}
    if nombre is not None:
        cambios["nombre"] = _validar_texto(nombre, "El nombre", LONGITUD_NOMBRE)
    if descripcion is not None:
        cambios["descripcion"] = _validar_texto(
            descripcion, "La descripción", LONGITUD_DESCRIPCION
        )
    if cantidad is not None:
        cambios["cantidad"] = _validar_cantidad(cantidad)

    for campo, valor in cambios.items():
        setattr(producto, campo, valor)
    _guardar(session)
    return producto


def eliminar_producto(session: Session, producto_id: int) -> None:
    """Elimina el producto y sus asociaciones; las categorías se conservan."""
    session.delete(buscar_producto(session, producto_id))
    _guardar(session)


# --- Categorías ---


def insertar_categoria(session: Session, nombre: str) -> Categoria:
    categoria = Categoria(nombre=_validar_nombre_categoria(session, nombre))
    session.add(categoria)
    _guardar(session)
    return categoria


def listar_categorias(session: Session) -> Sequence[Categoria]:
    consulta = select(Categoria).options(selectinload(Categoria.productos))
    return session.scalars(consulta.order_by(Categoria.id)).all()


def buscar_categoria(session: Session, categoria_id: int) -> Categoria:
    categoria = session.get(Categoria, categoria_id)
    if categoria is None:
        raise ErrorCatalogo("No se encontró una categoría con ese ID.")
    return categoria


def actualizar_categoria(session: Session, categoria_id: int, nombre: str) -> Categoria:
    categoria = buscar_categoria(session, categoria_id)
    categoria.nombre = _validar_nombre_categoria(session, nombre, categoria_id)
    _guardar(session)
    return categoria


def eliminar_categoria(session: Session, categoria_id: int) -> None:
    """Elimina la categoría y sus asociaciones; los productos se conservan."""
    session.delete(buscar_categoria(session, categoria_id))
    _guardar(session)


# --- Asociaciones ---


def asociar_producto_categoria(
    session: Session, producto_id: int, categoria_id: int
) -> tuple[Producto, Categoria]:
    producto = buscar_producto(session, producto_id)
    categoria = buscar_categoria(session, categoria_id)
    if categoria in producto.categorias:
        raise ErrorCatalogo(
            f"El producto '{producto.nombre}' ya está asociado "
            f"a la categoría '{categoria.nombre}'."
        )
    producto.categorias.append(categoria)
    _guardar(session)
    return producto, categoria


# --- Funciones auxiliares ---


def _validar_texto(texto: str, campo: str, longitud: int) -> str:
    texto = texto.strip()
    if not texto:
        raise ErrorCatalogo(f"{campo} no puede estar en blanco.")
    if len(texto) > longitud:
        raise ErrorCatalogo(f"{campo} no puede superar los {longitud} caracteres.")
    return texto


def _validar_cantidad(cantidad: int) -> int:
    if not 0 <= cantidad <= ENTERO_MAXIMO:
        raise ErrorCatalogo("La cantidad debe ser un número entero desde 0.")
    return cantidad


def _validar_nombre_categoria(
    session: Session, nombre: str, categoria_id: int | None = None
) -> str:
    """Comprueba el nombre y que no lo use ya otra categoría."""
    nombre = _validar_texto(nombre, "El nombre", LONGITUD_NOMBRE)
    consulta = select(Categoria.id).where(
        func.lower(Categoria.nombre) == func.lower(nombre),
        Categoria.id != (categoria_id or 0),
    )
    if session.scalars(consulta).first() is not None:
        raise ErrorCatalogo(f"Ya existe una categoría llamada '{nombre}'.")
    return nombre


def _guardar(session: Session) -> None:
    """Confirma la transacción o la deshace por completo si falla."""
    try:
        session.commit()
    except SQLAlchemyError as error:
        session.rollback()
        raise ErrorCatalogo("No se han podido guardar los cambios.") from error
