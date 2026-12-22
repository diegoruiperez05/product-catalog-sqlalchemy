"""Menú de consola del catálogo."""

from sqlalchemy.orm import Session

from catalogo import crud
from catalogo.crud import ErrorCatalogo


def menu(session: Session) -> None:
    """Muestra el menú principal hasta que el usuario elige salir."""
    opciones = {
        "1": insertar_producto,
        "2": insertar_categoria,
        "3": listar_productos,
        "4": listar_categorias,
        "5": actualizar,
        "6": eliminar,
        "7": asociar,
    }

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
        if opcion == "8":
            print("Saliendo del programa... ¡Hasta pronto!")
            break
        if opcion not in opciones:
            print("Opción no válida.")
            continue

        try:
            opciones[opcion](session)
        except ErrorCatalogo as error:
            print(f"Error: {error}")


def insertar_producto(session: Session) -> None:
    print("\n--- Insertar nuevo producto ---")
    nombre = input("Nombre del producto: ")
    descripcion = input("Descripción del producto: ")
    cantidad = _leer_entero("Cantidad: ", "La cantidad")
    producto = crud.insertar_producto(session, nombre, descripcion, cantidad)
    print(f"Producto '{producto.nombre}' insertado con éxito (ID: {producto.id}).")


def insertar_categoria(session: Session) -> None:
    print("\n--- Insertar nueva categoría ---")
    categoria = crud.insertar_categoria(session, input("Nombre de la categoría: "))
    print(f"Categoría '{categoria.nombre}' insertada con éxito (ID: {categoria.id}).")


def listar_productos(session: Session) -> None:
    print("\n--- Lista de productos y sus categorías ---")
    productos = crud.listar_productos(session)
    if not productos:
        print("(No hay productos registrados.)")
    for producto in productos:
        print(
            f"- Producto [ID {producto.id}]: {producto.nombre} – "
            f"{producto.descripcion} (Cantidad: {producto.cantidad})"
        )
        if producto.categorias:
            print("  Categorías:")
            for categoria in producto.categorias:
                print(f"    * {categoria.nombre} [ID {categoria.id}]")
        else:
            print("  (Sin categorías asociadas)")


def listar_categorias(session: Session) -> None:
    print("\n--- Lista de categorías y sus productos ---")
    categorias = crud.listar_categorias(session)
    if not categorias:
        print("(No hay categorías registradas.)")
    for categoria in categorias:
        print(f"- Categoría [ID {categoria.id}]: {categoria.nombre}")
        if categoria.productos:
            print("  Productos:")
            for producto in categoria.productos:
                print(f"    * {producto.nombre} [ID {producto.id}]")
        else:
            print("  (Sin productos asociados)")


def actualizar(session: Session) -> None:
    if _leer_tipo("actualizar") == "p":
        _actualizar_producto(session)
    else:
        _actualizar_categoria(session)


def eliminar(session: Session) -> None:
    if _leer_tipo("eliminar") == "p":
        producto = crud.buscar_producto(
            session, _leer_entero("Ingrese el ID del producto a eliminar: ")
        )
        if _confirmar(f"¿Seguro que desea eliminar el producto '{producto.nombre}'?"):
            crud.eliminar_producto(session, producto.id)
            print("Producto eliminado correctamente.")
    else:
        categoria = crud.buscar_categoria(
            session, _leer_entero("Ingrese el ID de la categoría a eliminar: ")
        )
        if _confirmar(f"¿Seguro que desea eliminar la categoría '{categoria.nombre}'?"):
            crud.eliminar_categoria(session, categoria.id)
            print("Categoría eliminada correctamente.")


def asociar(session: Session) -> None:
    print("\n--- Asociar un producto con una categoría ---")
    producto_id = _leer_entero("Ingrese el ID del producto: ")
    categoria_id = _leer_entero("Ingrese el ID de la categoría: ")
    producto, categoria = crud.asociar_producto_categoria(
        session, producto_id, categoria_id
    )
    print(
        f"Producto '{producto.nombre}' asociado a categoría "
        f"'{categoria.nombre}' correctamente."
    )


def _actualizar_producto(session: Session) -> None:
    producto = crud.buscar_producto(
        session, _leer_entero("Ingrese el ID del producto a actualizar: ")
    )
    print(
        f"Producto seleccionado: {producto.nombre} – {producto.descripcion} "
        f"(Cantidad: {producto.cantidad})"
    )
    nombre = _leer_opcional("Nuevo nombre")
    descripcion = _leer_opcional("Nueva descripción")
    cantidad = _leer_opcional("Nueva cantidad")
    crud.actualizar_producto(
        session,
        producto.id,
        nombre,
        descripcion,
        None if cantidad is None else convertir_entero(cantidad, "La cantidad"),
    )
    print("Producto actualizado con éxito.")


def _actualizar_categoria(session: Session) -> None:
    categoria = crud.buscar_categoria(
        session, _leer_entero("Ingrese el ID de la categoría a actualizar: ")
    )
    print(f"Categoría seleccionada: {categoria.nombre}")
    nombre = _leer_opcional("Nuevo nombre")
    if nombre is None:
        print("No se ha cambiado nada.")
        return
    crud.actualizar_categoria(session, categoria.id, nombre)
    print("Categoría actualizada con éxito.")


def convertir_entero(texto: str, campo: str = "El ID") -> int:
    """Convierte el texto en un entero que quepa en la base de datos."""
    texto = texto.strip()
    if texto.isdecimal() and len(texto) <= 19 and int(texto) <= crud.ENTERO_MAXIMO:
        return int(texto)
    raise ErrorCatalogo(f"{campo} debe ser un número entero válido, sin signo.")


def _leer_entero(mensaje: str, campo: str = "El ID") -> int:
    return convertir_entero(input(mensaje), campo)


def _leer_opcional(campo: str) -> str | None:
    """Devuelve ``None`` si el usuario deja la respuesta en blanco."""
    return input(f"{campo} (dejar en blanco para no cambiar): ").strip() or None


def _leer_tipo(accion: str) -> str:
    tipo = input(f"¿Qué desea {accion}? (p = producto, c = categoría): ")
    tipo = tipo.strip().lower()
    if tipo not in ("p", "c"):
        raise ErrorCatalogo("Escriba p para producto o c para categoría.")
    return tipo


def _confirmar(pregunta: str) -> bool:
    if input(f"{pregunta} (s/n): ").strip().lower() == "s":
        return True
    print("Operación cancelada.")
    return False
