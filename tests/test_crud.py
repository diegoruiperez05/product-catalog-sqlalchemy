"""Pruebas de las operaciones CRUD y de las restricciones de la base de datos."""

import pytest
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from catalogo import crud
from catalogo.conexion import conectar
from catalogo.crud import ErrorCatalogo
from catalogo.modelos import Categoria, Producto, producto_categoria


@pytest.fixture
def producto(session):
    return crud.insertar_producto(session, "Lápiz", "Lápiz HB", 10)


@pytest.fixture
def categoria(session):
    return crud.insertar_categoria(session, "Papelería")


def contar_asociaciones(session):
    return session.scalar(select(func.count()).select_from(producto_categoria))


def test_insertar_y_listar_productos(session):
    crud.insertar_producto(session, "  Lápiz ", " Lápiz HB ", 0)
    [producto] = crud.listar_productos(session)
    assert (producto.nombre, producto.descripcion) == ("Lápiz", "Lápiz HB")
    assert producto.cantidad == 0
    assert producto.categorias == []


@pytest.mark.parametrize(
    ("nombre", "descripcion", "cantidad"),
    [
        ("", "x", 1),
        ("   ", "x", 1),
        ("x", "", 1),
        ("x", "x", -1),
        ("x", "x", 2**63),
        ("x" * 101, "x", 1),
        ("x", "x" * 201, 1),
    ],
)
def test_insertar_producto_no_valido(session, nombre, descripcion, cantidad):
    with pytest.raises(ErrorCatalogo):
        crud.insertar_producto(session, nombre, descripcion, cantidad)
    assert crud.listar_productos(session) == []


def test_actualizar_solo_los_campos_indicados(session, producto):
    crud.actualizar_producto(session, producto.id, cantidad=0)
    assert (producto.nombre, producto.cantidad) == ("Lápiz", 0)
    crud.actualizar_producto(session, producto.id, "Bolígrafo", "Azul")
    assert (producto.nombre, producto.descripcion) == ("Bolígrafo", "Azul")


def test_actualizacion_no_valida_no_cambia_nada(session, producto):
    with pytest.raises(ErrorCatalogo):
        crud.actualizar_producto(session, producto.id, "Bolígrafo", cantidad=-1)
    session.commit()
    session.refresh(producto)
    assert producto.nombre == "Lápiz"


def test_actualizar_categoria(session, categoria):
    crud.actualizar_categoria(session, categoria.id, "Oficina")
    assert categoria.nombre == "Oficina"
    crud.actualizar_categoria(session, categoria.id, "oficina")
    assert categoria.nombre == "oficina"


def test_categoria_duplicada(session, categoria):
    with pytest.raises(ErrorCatalogo, match="Ya existe"):
        crud.insertar_categoria(session, "papelería")
    otra = crud.insertar_categoria(session, "Hogar")
    with pytest.raises(ErrorCatalogo, match="Ya existe"):
        crud.actualizar_categoria(session, otra.id, "Papelería")


def test_la_relacion_se_ve_desde_los_dos_lados(session, producto, categoria):
    crud.asociar_producto_categoria(session, producto.id, categoria.id)
    otra = crud.insertar_categoria(session, "Escolar")
    crud.asociar_producto_categoria(session, producto.id, otra.id)
    session.expire_all()
    assert producto.categorias == [categoria, otra]
    assert categoria.productos == [producto]


def test_asociacion_duplicada(session, producto, categoria):
    crud.asociar_producto_categoria(session, producto.id, categoria.id)
    with pytest.raises(ErrorCatalogo, match="ya está asociado"):
        crud.asociar_producto_categoria(session, producto.id, categoria.id)
    assert contar_asociaciones(session) == 1


def test_eliminar_producto_conserva_la_categoria(session, producto, categoria):
    crud.asociar_producto_categoria(session, producto.id, categoria.id)
    crud.eliminar_producto(session, producto.id)
    assert crud.listar_productos(session) == []
    assert crud.listar_categorias(session) == [categoria]
    assert contar_asociaciones(session) == 0


def test_eliminar_categoria_conserva_el_producto(session, producto, categoria):
    crud.asociar_producto_categoria(session, producto.id, categoria.id)
    crud.eliminar_categoria(session, categoria.id)
    assert crud.listar_categorias(session) == []
    assert crud.listar_productos(session) == [producto]
    assert contar_asociaciones(session) == 0


@pytest.mark.parametrize(
    "operacion",
    [
        lambda s: crud.actualizar_producto(s, 99, "x"),
        lambda s: crud.eliminar_producto(s, 99),
        lambda s: crud.actualizar_categoria(s, 99, "x"),
        lambda s: crud.eliminar_categoria(s, 99),
        lambda s: crud.asociar_producto_categoria(s, 99, 99),
    ],
)
def test_id_inexistente(session, operacion):
    with pytest.raises(ErrorCatalogo, match="No se encontró"):
        operacion(session)


@pytest.mark.parametrize(
    "sentencia",
    [
        insert(Producto).values(nombre="x", descripcion="x", cantidad=-1),
        insert(Producto).values(nombre="", descripcion="x", cantidad=1),
        insert(Producto).values(nombre=None, descripcion="x", cantidad=1),
        insert(Categoria).values([{"nombre": "x"}, {"nombre": "x"}]),
        insert(producto_categoria).values(producto_id=99, categoria_id=99),
    ],
)
def test_restricciones_de_la_base_de_datos(session, sentencia):
    """La base de datos rechaza los datos incorrectos aunque no pasen por crud."""
    with pytest.raises(IntegrityError):
        session.execute(sentencia)


def test_la_clave_compuesta_impide_asociaciones_repetidas(session, producto, categoria):
    fila = {"producto_id": producto.id, "categoria_id": categoria.id}
    session.execute(insert(producto_categoria).values(fila))
    with pytest.raises(IntegrityError):
        session.execute(insert(producto_categoria).values(fila))


def test_un_fallo_al_guardar_deshace_la_transaccion(session, producto, monkeypatch):
    def fallar():
        raise OperationalError("COMMIT", {}, Exception("disco lleno"))

    with monkeypatch.context() as parche:
        parche.setattr(session, "commit", fallar)
        with pytest.raises(ErrorCatalogo, match="No se han podido guardar"):
            crud.actualizar_producto(session, producto.id, "Otro")
    assert producto.nombre == "Lápiz"
    crud.insertar_categoria(session, "La sesión sigue funcionando")


def test_la_base_de_datos_se_crea_sola_y_conserva_los_datos(tmp_path):
    archivo = tmp_path / "inventario.db"
    for esperados in (0, 1):
        motor = conectar(archivo)
        with Session(motor) as session:
            assert len(crud.listar_productos(session)) == esperados
            crud.insertar_producto(session, "Lápiz", "Lápiz HB", 1)
        motor.dispose()
    assert archivo.exists()
