"""Interfaz web de demostración del catálogo.

Reutiliza los modelos y las operaciones CRUD de la aplicación de consola. Cada
visitante trabaja con su propia base de datos en memoria, con datos ficticios.
"""

import streamlit as st
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from catalogo import crud
from catalogo.conexion import conectar_en_memoria
from catalogo.modelos import LONGITUD_DESCRIPCION, LONGITUD_NOMBRE

PRODUCTOS_FICTICIOS = [
    ("Teclado Aurora", "Teclado mecánico compacto", 25, ["Informática", "Oficina"]),
    ("Ratón Brisa", "Ratón inalámbrico", 40, ["Informática"]),
    ("Lámpara Nido", "Lámpara de escritorio regulable", 12, ["Oficina", "Hogar"]),
    ("Taza Marea", "Taza de cerámica de 350 ml", 60, ["Hogar"]),
]


def crear_base_de_datos() -> Engine:
    """Crea la base de datos del visitante con los datos ficticios."""
    motor = conectar_en_memoria()
    with Session(motor) as session:
        ids = {
            nombre: crud.insertar_categoria(session, nombre).id
            for nombre in ("Informática", "Oficina", "Hogar")
        }
        for nombre, descripcion, cantidad, categorias in PRODUCTOS_FICTICIOS:
            producto = crud.insertar_producto(session, nombre, descripcion, cantidad)
            for categoria in categorias:
                crud.asociar_producto_categoria(session, producto.id, ids[categoria])
    return motor


def ejecutar(mensaje: str, operacion, *argumentos) -> None:
    """Ejecuta una operación CRUD y recarga la página con los datos nuevos."""
    try:
        operacion(*argumentos)
    except crud.ErrorCatalogo as error:
        st.error(str(error))
    else:
        st.session_state["mensaje"] = mensaje
        st.rerun()


def elegir(etiqueta: str, elementos, clave: str):
    """Muestra un desplegable de productos o categorías y devuelve el elegido."""
    por_id = {elemento.id: elemento for elemento in elementos}
    elegido = st.selectbox(
        etiqueta,
        list(por_id),
        format_func=lambda id_: f"{por_id[id_].nombre} (ID {id_})",
        key=clave,
    )
    return por_id.get(elegido)


def pestana_consultar(productos, categorias) -> None:
    st.subheader("Productos y sus categorías")
    if productos:
        st.dataframe(
            [
                {
                    "ID": p.id,
                    "Nombre": p.nombre,
                    "Descripción": p.descripcion,
                    "Cantidad": p.cantidad,
                    "Categorías": [c.nombre for c in p.categorias],
                }
                for p in productos
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("No hay productos registrados.")

    st.subheader("Categorías y sus productos")
    if categorias:
        st.dataframe(
            [
                {
                    "ID": c.id,
                    "Nombre": c.nombre,
                    "Productos": [p.nombre for p in c.productos],
                }
                for c in categorias
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("No hay categorías registradas.")


def campos_producto(clave: str, producto=None) -> tuple[str, str, int]:
    nombre = st.text_input(
        "Nombre",
        value=producto.nombre if producto else "",
        max_chars=LONGITUD_NOMBRE,
        key=f"{clave}_nombre",
    )
    descripcion = st.text_input(
        "Descripción",
        value=producto.descripcion if producto else "",
        max_chars=LONGITUD_DESCRIPCION,
        key=f"{clave}_descripcion",
    )
    cantidad = st.number_input(
        "Cantidad",
        min_value=0,
        value=min(producto.cantidad, 2**53 - 1) if producto else 0,
        key=f"{clave}_cantidad",
    )
    return nombre, descripcion, cantidad


def pestana_productos(session: Session, productos) -> None:
    with st.form("insertar_producto", clear_on_submit=False):
        st.markdown("**Insertar producto**")
        datos = campos_producto("producto_nuevo")
        if st.form_submit_button("Insertar", type="primary"):
            ejecutar(
                "Producto insertado con éxito.", crud.insertar_producto, session, *datos
            )

    if not productos:
        return
    with st.container(border=True):
        st.markdown("**Actualizar o eliminar producto**")
        producto = elegir("Producto", productos, "producto_elegido")
        datos = campos_producto(f"producto_{producto.id}", producto)
        actualizar, eliminar = st.columns(2)
        if actualizar.button("Actualizar", key="actualizar_producto", width="stretch"):
            ejecutar(
                "Producto actualizado con éxito.",
                crud.actualizar_producto,
                session,
                producto.id,
                *datos,
            )
        if eliminar.button("Eliminar", key="eliminar_producto", width="stretch"):
            ejecutar(
                "Producto eliminado correctamente.",
                crud.eliminar_producto,
                session,
                producto.id,
            )


def pestana_categorias(session: Session, categorias) -> None:
    with st.form("insertar_categoria"):
        st.markdown("**Insertar categoría**")
        nombre = st.text_input("Nombre", max_chars=LONGITUD_NOMBRE, key="categoria")
        if st.form_submit_button("Insertar", type="primary"):
            ejecutar(
                "Categoría insertada con éxito.",
                crud.insertar_categoria,
                session,
                nombre,
            )

    if not categorias:
        return
    with st.container(border=True):
        st.markdown("**Actualizar o eliminar categoría**")
        categoria = elegir("Categoría", categorias, "categoria_elegida")
        nombre = st.text_input(
            "Nombre",
            value=categoria.nombre,
            max_chars=LONGITUD_NOMBRE,
            key=f"categoria_{categoria.id}_nombre",
        )
        actualizar, eliminar = st.columns(2)
        if actualizar.button("Actualizar", key="actualizar_categoria", width="stretch"):
            ejecutar(
                "Categoría actualizada con éxito.",
                crud.actualizar_categoria,
                session,
                categoria.id,
                nombre,
            )
        if eliminar.button("Eliminar", key="eliminar_categoria", width="stretch"):
            ejecutar(
                "Categoría eliminada correctamente.",
                crud.eliminar_categoria,
                session,
                categoria.id,
            )


def pestana_asociar(session: Session, productos, categorias) -> None:
    if not productos or not categorias:
        st.info("Hace falta al menos un producto y una categoría.")
        return
    producto = elegir("Producto", productos, "asociar_producto")
    categoria = elegir("Categoría", categorias, "asociar_categoria")
    if st.button("Asociar", type="primary"):
        ejecutar(
            f"Producto '{producto.nombre}' asociado a '{categoria.nombre}'.",
            crud.asociar_producto_categoria,
            session,
            producto.id,
            categoria.id,
        )


def main() -> None:
    st.set_page_config(page_title="Catálogo de productos", page_icon="📦")
    if "motor" not in st.session_state:
        st.session_state["motor"] = crear_base_de_datos()

    st.title("Catálogo de productos y categorías")
    st.markdown(
        "Proyecto universitario con Python, SQLAlchemy y SQLite. Esta interfaz web se "
        "añadió después para poder probarlo desde el navegador; el programa original "
        "funciona por consola."
    )
    st.caption(
        "Los datos son ficticios. Cada visita usa su propia base de datos temporal, "
        "que se borra al terminar."
    )
    if mensaje := st.session_state.pop("mensaje", None):
        st.success(mensaje)

    with Session(st.session_state["motor"]) as session:
        productos = crud.listar_productos(session)
        categorias = crud.listar_categorias(session)
        consultar, tab_productos, tab_categorias, asociar = st.tabs(
            ["Consultar", "Productos", "Categorías", "Asociar"]
        )
        with consultar:
            pestana_consultar(productos, categorias)
        with tab_productos:
            pestana_productos(session, productos)
        with tab_categorias:
            pestana_categorias(session, categorias)
        with asociar:
            pestana_asociar(session, productos, categorias)


if __name__ == "__main__":
    main()
