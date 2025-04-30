from typing import List, Optional

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class CATEGORIA(Base):
    __tablename__ = 'CATEGORIA'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))

    PRODUCTO: Mapped[List['PRODUCTO']] = relationship('PRODUCTO', secondary='PRODUCTO_CATEGORIA', back_populates='CATEGORIA_')


class PRODUCTO(Base):
    __tablename__ = 'PRODUCTO'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))
    descripcion: Mapped[Optional[str]] = mapped_column(String(200))
    cantidad: Mapped[Optional[int]] = mapped_column(Integer)

    CATEGORIA_: Mapped[List['CATEGORIA']] = relationship('CATEGORIA', secondary='PRODUCTO_CATEGORIA', back_populates='PRODUCTO')


t_PRODUCTO_CATEGORIA = Table(
    'PRODUCTO_CATEGORIA', Base.metadata,
    Column('idproducto', ForeignKey('PRODUCTO.id'), nullable=False),
    Column('idcategoria', ForeignKey('CATEGORIA.id'), nullable=False)
)

from typing import List, Optional
import os
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

# Base declarativa
class Base(DeclarativeBase):
    pass

# Tabla intermedia
PRODUCTO_CATEGORIA = Table(
    'PRODUCTO_CATEGORIA', Base.metadata,
    Column('producto_id', ForeignKey('PRODUCTO.id'), nullable=False),
    Column('categoria_id', ForeignKey('CATEGORIA.id'), nullable=False)
)

# Modelo PRODUCTO
class PRODUCTO(Base):
    __tablename__ = 'PRODUCTO'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))
    descripcion: Mapped[Optional[str]] = mapped_column(String(200))
    cantidad: Mapped[Optional[int]] = mapped_column(Integer)

    categorias: Mapped[List['CATEGORIA']] = relationship(
        'CATEGORIA',
        secondary=PRODUCTO_CATEGORIA,
        back_populates='productos'
    )

# Modelo CATEGORIA
class CATEGORIA(Base):
    __tablename__ = 'CATEGORIA'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))

    productos: Mapped[List[PRODUCTO]] = relationship(
        'PRODUCTO',
        secondary=PRODUCTO_CATEGORIA,
        back_populates='categorias'
    )

# ===================== FUNCIONES CRUD =====================

def insertar_producto(session):
    print("\n--- Insertar nuevo producto ---")
    nombre = input("Nombre del producto: ").strip()
    descripcion = input("Descripción del producto: ").strip()
    cant_input = input("Cantidad: ").strip()
    if not cant_input.isdigit():
        print("Error: la cantidad debe ser un número entero.")
        return
    cantidad = int(cant_input)
    if nombre == "" or descripcion == "":
        print("Error: nombre y descripción no pueden estar vacíos.")
        return
    nuevo_prod = PRODUCTO(nombre=nombre, descripcion=descripcion, cantidad=cantidad)
    session.add(nuevo_prod)
    try:
        session.commit()
        print(f"Producto '{nombre}' insertado con éxito (ID: {nuevo_prod.id}).")
    except Exception as e:
        session.rollback()
        print("Error al insertar el producto:", e)

def insertar_categoria(session):
    print("\n--- Insertar nueva categoría ---")
    nombre = input("Nombre de la categoría: ").strip()
    if nombre == "":
        print("Error: el nombre de la categoría no puede estar vacío.")
        return
    nueva_cat = CATEGORIA(nombre=nombre)
    session.add(nueva_cat)
    try:
        session.commit()
        print(f"Categoría '{nombre}' insertada con éxito (ID: {nueva_cat.id}).")
    except Exception as e:
        session.rollback()
        print("Error al insertar la categoría:", e)

def listar_productos(session):
    print("\n--- Lista de productos y sus categorías ---")
    productos = session.query(PRODUCTO).all()
    if not productos:
        print("(No hay productos registrados.)")
    for prod in productos:
        print(f"- Producto [ID {prod.id}]: {prod.nombre} – {prod.descripcion} (Cantidad: {prod.cantidad})")
        if prod.categorias:
            print("  Categorías:")
            for cat in prod.categorias:
                print(f"    * {cat.nombre} [ID {cat.id}]")
        else:
            print("  (Sin categorías asociadas)")

def listar_categorias(session):
    print("\n--- Lista de categorías y sus productos ---")
    categorias = session.query(CATEGORIA).all()
    if not categorias:
        print("(No hay categorías registradas.)")
    for cat in categorias:
        print(f"- Categoría [ID {cat.id}]: {cat.nombre}")
        if cat.productos:
            print("  Productos:")
            for prod in cat.productos:
                print(f"    * {prod.nombre} [ID {prod.id}]")
        else:
            print("  (Sin productos asociados)")

def actualizar_producto(session):
    prod_id = input("Ingrese el ID del producto a actualizar: ").strip()
    if not prod_id.isdigit():
        print("Error: debe ingresar un número de ID válido.")
        return
    prod = session.query(PRODUCTO).get(int(prod_id))
    if not prod:
        print("No se encontró un producto con ese ID.")
        return
    print(f"Producto seleccionado: {prod.nombre} – {prod.descripcion} (Cantidad: {prod.cantidad})")
    nuevo_nombre = input("Nuevo nombre (dejar en blanco para no cambiar): ").strip()
    nueva_desc = input("Nueva descripción (dejar en blanco para no cambiar): ").strip()
    nueva_cant = input("Nueva cantidad (dejar en blanco para no cambiar): ").strip()
    if nuevo_nombre:
        prod.nombre = nuevo_nombre
    if nueva_desc:
        prod.descripcion = nueva_desc
    if nueva_cant:
        if nueva_cant.isdigit():
            prod.cantidad = int(nueva_cant)
        else:
            print("Advertencia: la cantidad debe ser un número entero. Se mantiene el valor anterior.")
    try:
        session.commit()
        print("Producto actualizado con éxito.")
    except Exception as e:
        session.rollback()
        print("Error al actualizar el producto:", e)

def actualizar_categoria(session):
    cat_id = input("Ingrese el ID de la categoría a actualizar: ").strip()
    if not cat_id.isdigit():
        print("Error: debe ingresar un número de ID válido.")
        return
    cat = session.query(CATEGORIA).get(int(cat_id))
    if not cat:
        print("No se encontró una categoría con ese ID.")
        return
    print(f"Categoría seleccionada: {cat.nombre}")
    nuevo_nombre = input("Nuevo nombre (dejar en blanco para no cambiar): ").strip()
    if nuevo_nombre:
        cat.nombre = nuevo_nombre
    try:
        session.commit()
        print("Categoría actualizada con éxito.")
    except Exception as e:
        session.rollback()
        print("Error al actualizar la categoría:", e)

def eliminar_producto(session):
    prod_id = input("Ingrese el ID del producto a eliminar: ").strip()
    if not prod_id.isdigit():
        print("Error: debe ingresar un número de ID válido.")
        return
    prod = session.query(PRODUCTO).get(int(prod_id))
    if not prod:
        print("No se encontró un producto con ese ID.")
        return
    confirm = input(f"¿Seguro que desea eliminar el producto '{prod.nombre}'? (s/n): ").strip().lower()
    if confirm != 's':
        print("Operación cancelada.")
        return
    prod.categorias = []  # desvincular de todas las categorías
    try:
        session.delete(prod)
        session.commit()
        print("Producto eliminado correctamente.")
    except Exception as e:
        session.rollback()
        print("Error al eliminar el producto:", e)

def eliminar_categoria(session):
    cat_id = input("Ingrese el ID de la categoría a eliminar: ").strip()
    if not cat_id.isdigit():
        print("Error: debe ingresar un número de ID válido.")
        return
    cat = session.query(CATEGORIA).get(int(cat_id))
    if not cat:
        print("No se encontró una categoría con ese ID.")
        return
    confirm = input(f"¿Seguro que desea eliminar la categoría '{cat.nombre}'? (s/n): ").strip().lower()
    if confirm != 's':
        print("Operación cancelada.")
        return
    cat.productos = []  # desvincular de todos los productos
    try:
        session.delete(cat)
        session.commit()
        print("Categoría eliminada correctamente.")
    except Exception as e:
        session.rollback()
        print("Error al eliminar la categoría:", e)

def asociar_producto_categoria(session):
    print("\n--- Asociar un producto con una categoría ---")
    prod_id = input("Ingrese el ID del producto: ").strip()
    cat_id = input("Ingrese el ID de la categoría: ").strip()
    if not prod_id.isdigit() or not cat_id.isdigit():
        print("Error: los IDs deben ser números enteros.")
        return
    prod = session.query(PRODUCTO).get(int(prod_id))
    cat = session.query(CATEGORIA).get(int(cat_id))
    if not prod or not cat:
        print("No se encontró el producto o la categoría especificados.")
        return
    if cat in prod.categorias:
        print(f"El producto '{prod.nombre}' ya está asociado a la categoría '{cat.nombre}'.")
        return
    prod.categorias.append(cat)
    try:
        session.commit()
        print(f"Producto '{prod.nombre}' asociado a categoría '{cat.nombre}' correctamente.")
    except Exception as e:
        session.rollback()
        print("Error al asociar producto con categoría:", e)