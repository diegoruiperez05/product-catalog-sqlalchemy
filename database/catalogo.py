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

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Table, ForeignKey
from typing import Optional, List

# Definir las clases como en el proyecto del usuario
Base = declarative_base()

class CATEGORIA(Base):
    __tablename__ = 'CATEGORIA'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))
    PRODUCTO: Mapped[List['PRODUCTO']] = relationship(
        'PRODUCTO',
        secondary='PRODUCTO_CATEGORIA',
        back_populates='CATEGORIA_'
    )

class PRODUCTO(Base):
    __tablename__ = 'PRODUCTO'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[Optional[str]] = mapped_column(String(100))
    descripcion: Mapped[Optional[str]] = mapped_column(String(200))
    cantidad: Mapped[Optional[int]] = mapped_column(Integer)
    CATEGORIA_: Mapped[List['CATEGORIA']] = relationship(
        'CATEGORIA',
        secondary='PRODUCTO_CATEGORIA',
        back_populates='PRODUCTO'
    )

t_PRODUCTO_CATEGORIA = Table(
    'PRODUCTO_CATEGORIA', Base.metadata,
    Column('idproducto', ForeignKey('PRODUCTO.id'), nullable=False),
    Column('idcategoria', ForeignKey('CATEGORIA.id'), nullable=False)
)

# Conexión a base de datos SQLite local
basedir = os.getcwd()
engine = create_engine(f"sqlite:///{os.path.join(basedir, 'catalogo.db')}", echo=False)
Session = sessionmaker(bind=engine)
session = Session()

# Funciones para CATEGORIA
def insertar_categoria():
    nombre = input("Introduce el nombre de la categoría: ")
    nueva_categoria = CATEGORIA(nombre=nombre)
    session.add(nueva_categoria)
    session.commit()
    print("Categoría añadida con éxito.")

def modificar_categoria():
    id_categoria = int(input("Introduce el ID de la categoría a modificar: "))
    categoria = session.query(CATEGORIA).get(id_categoria)
    if categoria:
        nuevo_nombre = input("Introduce el nuevo nombre: ")
        categoria.nombre = nuevo_nombre
        session.commit()
        print("Categoría modificada.")
    else:
        print("Categoría no encontrada.")

def eliminar_categoria():
    id_categoria = int(input("Introduce el ID de la categoría a eliminar: "))
    categoria = session.query(CATEGORIA).get(id_categoria)
    if categoria:
        session.delete(categoria)
        session.commit()
        print("Categoría eliminada.")
    else:
        print("Categoría no encontrada.")

def listar_categorias():
    categorias = session.query(CATEGORIA).all()
    for cat in categorias:
        print(f"ID: {cat.id} | Nombre: {cat.nombre}")

# Funciones para PRODUCTO
def insertar_producto():
    nombre = input("Nombre del producto: ")
    descripcion = input("Descripción: ")
    cantidad = int(input("Cantidad: "))
    nuevo_producto = PRODUCTO(nombre=nombre, descripcion=descripcion, cantidad=cantidad)
    session.add(nuevo_producto)
    session.commit()
    print("Producto añadido con éxito.")

def modificar_producto():
    id_producto = int(input("Introduce el ID del producto a modificar: "))
    producto = session.query(PRODUCTO).get(id_producto)
    if producto:
        producto.nombre = input("Nuevo nombre: ")
        producto.descripcion = input("Nueva descripción: ")
        producto.cantidad = int(input("Nueva cantidad: "))
        session.commit()
        print("Producto actualizado.")
    else:
        print("Producto no encontrado.")

def eliminar_producto():
    id_producto = int(input("Introduce el ID del producto a eliminar: "))
    producto = session.query(PRODUCTO).get(id_producto)
    if producto:
        session.delete(producto)
        session.commit()
        print("Producto eliminado.")
    else:
        print("Producto no encontrado.")

def listar_productos():
    productos = session.query(PRODUCTO).all()
    for p in productos:
        print(f"ID: {p.id} | Nombre: {p.nombre} | Descripción: {p.descripcion} | Cantidad: {p.cantidad}")

def ver_categorias_producto():
    id_producto = int(input("Introduce el ID del producto: "))
    producto = session.query(PRODUCTO).get(id_producto)
    if producto:
        if producto.CATEGORIA_:
            print("Categorías asociadas:")
            for c in producto.CATEGORIA_:
                print(f"- {c.nombre}")
        else:
            print("Este producto no tiene categorías asociadas.")
    else:
        print("Producto no encontrado.")

def asociar_producto_categoria():
    id_producto = int(input("ID del producto: "))
    id_categoria = int(input("ID de la categoría: "))
    producto = session.query(PRODUCTO).get(id_producto)
    categoria = session.query(CATEGORIA).get(id_categoria)
    if producto and categoria:
        producto.CATEGORIA_.append(categoria)
        session.commit()
        print("Asociación creada.")
    else:
        print("Producto o categoría no encontrados.")

def desasociar_producto_categoria():
    id_producto = int(input("ID del producto: "))
    id_categoria = int(input("ID de la categoría: "))
    producto = session.query(PRODUCTO).get(id_producto)
    categoria = session.query(CATEGORIA).get(id_categoria)
    if producto and categoria and categoria in producto.CATEGORIA_:
        producto.CATEGORIA_.remove(categoria)
        session.commit()
        print("Asociación eliminada.")
    else:
        print("Producto o categoría no encontrados o no asociados.")
