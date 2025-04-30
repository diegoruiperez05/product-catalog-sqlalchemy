from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.catalogo import (
    insertar_producto,
    insertar_categoria,
    listar_productos,
    listar_categorias,
    actualizar_producto,
    actualizar_categoria,
    eliminar_producto,
    eliminar_categoria,
    asociar_producto_categoria,
)
from database.catalogo import Base

import os

def main():
    # Crear/Conectar a la base de datos SQLite
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'inventario.db')
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)

    # Crear sesión
    Session = sessionmaker(bind=engine)
    session = Session()

   # Bucle principal del menú
    while True:
        print("\n======= MENÚ PRINCIPAL =======")
        print("1. Insertar nuevo producto")
        print("2. Insertar nueva categoría")
        print("3. Consultar productos y sus categorías")
        print("4. Consultar categorías y sus productos")
        print("5. Actualizar producto o categoría")
        print("6. Eliminar producto o categoría")
        print("7. Asociar producto con categoría")
        print("8. Salir")

        opcion = input("Seleccione una opción (1-8): ").strip()

        if opcion == '1':
            insertar_producto(session)
        elif opcion == '2':
            insertar_categoria(session)
        elif opcion == '3':
            listar_productos(session)
        elif opcion == '4':
            listar_categorias(session)
        elif opcion == '5':
            tipo = input("¿Qué desea actualizar? (p = producto, c = categoría): ").strip().lower()
            if tipo == 'p':
                actualizar_producto(session)
            elif tipo == 'c':
                actualizar_categoria(session)
        elif opcion == '6':
            tipo = input("¿Qué desea eliminar? (p = producto, c = categoría): ").strip().lower()
            if tipo == 'p':
                eliminar_producto(session)
            elif tipo == 'c':
                eliminar_categoria(session)
        elif opcion == '7':
            asociar_producto_categoria(session)
        elif opcion == '8':
            print("Saliendo del programa... ¡Hasta pronto!")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()