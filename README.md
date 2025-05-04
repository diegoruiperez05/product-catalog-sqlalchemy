# Catálogo de Categorías y Productos

## Autores
- Diego Ruipérez
- Diego González

---

## Descripción

Este proyecto consiste en una aplicación de consola escrita en Python que permite gestionar un catálogo de productos y categorías mediante operaciones **CRUD**. El sistema está desarrollado utilizando **SQLAlchemy** como ORM y **SQLite** como base de datos local.

El objetivo principal es poner en práctica la conexión entre Python y bases de datos relacionales, así como la gestión de relaciones **muchos a muchos** entre entidades.

---

## Funcionalidades implementadas

A través de un menú interactivo en consola, el usuario puede realizar las siguientes operaciones:

======= MENÚ PRINCIPAL =======

1. Insertar nuevo producto
2. Insertar nueva categoría
3. Consultar productos y sus categorías
4. Consultar categorías y sus productos
5. Actualizar producto o categoría
6. Eliminar producto o categoría
7. Asociar producto con categoría
8. Salir


Cada operación solicita los datos necesarios mediante `input()` y comunica al usuario el éxito o fallo de la operación.

---

## Estructura de la base de datos

La base de datos está compuesta por:

- Una tabla `PRODUCTO`
- Una tabla `CATEGORIA`
- Una tabla intermedia `PRODUCTO_CATEGORIA` para establecer relaciones muchos a muchos

---

## Tecnologías utilizadas

- Python 3.12
- SQLAlchemy
- SQLite
- WSL (Ubuntu 20.04)
- PyCharm

---

## Instalación

Para instalar las dependencias necesarias, ejecutar el siguiente comando en la raíz del proyecto:

```bash
pip install -r requirements.txt