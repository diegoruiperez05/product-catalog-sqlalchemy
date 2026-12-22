# Product Catalog with SQLAlchemy

A console application to manage products and categories, built with Python, SQLAlchemy and SQLite. It covers the four CRUD operations and a many-to-many relationship between products and categories.

**Live demo:** not deployed yet.

![Web interface listing products and categories](docs/web-catalog.png)

## Academic context

Diego González and I developed this project in April and May 2025 at Universidad Francisco de Vitoria (UFV). The original was a console application in Spanish, and the interface and code still use Spanish names.

This repository keeps the original commits, with their dates and messages. The virtual environment, IDE settings, compiled files and database files were left out of the history, and the university email address was replaced.

## Learning objectives

- Connect a Python program to a relational database.
- Define tables and relationships with an ORM.
- Manage a many-to-many relationship through an association table.
- Implement create, read, update and delete operations from an interactive menu.

## Features

- Add, list, update and delete products and categories
- Associate a product with one or more categories
- List each product with its categories, and each category with its products
- Confirmation before deleting
- Automatic creation of the database the first time the program runs

## Data model

```mermaid
erDiagram
    PRODUCTO ||--o{ PRODUCTO_CATEGORIA : "is linked in"
    CATEGORIA ||--o{ PRODUCTO_CATEGORIA : "is linked in"
    PRODUCTO {
        int id PK
        string nombre "required"
        string descripcion "required"
        int cantidad "0 or more"
    }
    CATEGORIA {
        int id PK
        string nombre "required, unique"
    }
    PRODUCTO_CATEGORIA {
        int producto_id PK, FK
        int categoria_id PK, FK
    }
```

A product can belong to several categories, and a category can contain several products. Deleting either one removes its associations but keeps the other side.

## Technologies

- Python 3.11 or later
- SQLAlchemy 2 and SQLite
- pytest and GitHub Actions for automated tests
- Streamlit for the web demo

## Installation

```bash
git clone https://github.com/diegoruiperez05/product-catalog-sqlalchemy.git
cd product-catalog-sqlalchemy
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run the console application:

```bash
python main.py
```

Run the web interface:

```bash
streamlit run streamlit_app.py
```

## Usage example

```text
======= MENÚ PRINCIPAL =======
1. Insertar nuevo producto
2. Insertar nueva categoría
3. Consultar productos y sus categorías
4. Consultar categorías y sus productos
5. Actualizar producto o categoría
6. Eliminar producto o categoría
7. Asociar producto con categoría
8. Salir
Seleccione una opción (1-8): 7

--- Asociar un producto con una categoría ---
Ingrese el ID del producto: 1
Ingrese el ID de la categoría: 1
Producto 'Lámpara' asociado a categoría 'Hogar' correctamente.
```

Option 3 then shows:

```text
--- Lista de productos y sus categorías ---
- Producto [ID 1]: Lámpara – Lámpara de escritorio (Cantidad: 12)
  Categorías:
    * Hogar [ID 1]
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests use temporary databases. They cover the CRUD operations, the database constraints, the console menu and the web interface.

## Project structure

```text
├── main.py                  Console entry point
├── streamlit_app.py         Web interface
├── catalogo/
│   ├── modelos.py           Tables and relationships
│   ├── conexion.py          Database connection and creation
│   ├── crud.py              CRUD operations and validation
│   └── menu.py              Console menu
├── tests/
├── docs/                    Screenshots
└── .github/workflows/       Test automation
```

## Technical decisions

- **CRUD functions do not read input or print.** They receive a session and values, so the console, the web interface and the tests share them.
- **The database enforces the rules too.** The association table has a composite primary key, so the same pair cannot be stored twice. Required names, unique category names and non-negative quantities are also constraints.
- **Foreign keys are switched on explicitly.** SQLite ignores them unless each connection runs `PRAGMA foreign_keys = ON`.
- **Changes are saved completely or not at all.** Values are checked before the record is modified, and a failed commit is rolled back.
- **Each demo visitor gets a separate in-memory database.** It starts with fictional data and disappears with the session, so visitors cannot see or change each other's data.

## Improvements made for this portfolio

Added in December 2026, after the university project was finished:

- Split the single `catalogo.py` file into models, connection, CRUD operations and menu
- Fixed crashes with very large numbers and with characters such as `²`
- Prevented duplicate associations and duplicate category names in the database itself
- Replaced the deprecated `Query.get()` calls and removed two unused dependencies (`pyodbc` and `sqlacodegen`)
- Removed two committed database files; the program creates its own
- Added automated tests, GitHub Actions, the Streamlit interface and this documentation

## Authors

- Diego Ruipérez ([@diegoruiperez05](https://github.com/diegoruiperez05))
- Diego González

We developed the original university project together. The original commits were all made from Diego Ruipérez's account.
