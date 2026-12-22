"""Pruebas de la aplicación de consola con entradas simuladas."""

import pytest

from catalogo import crud
from catalogo.menu import convertir_entero, menu


@pytest.fixture
def ejecutar(session, monkeypatch, capsys):
    """Ejecuta el menú con las respuestas dadas y devuelve lo que muestra."""

    def _ejecutar(*respuestas):
        pendientes = iter([*respuestas, "8"])
        monkeypatch.setattr("builtins.input", lambda _="": next(pendientes))
        menu(session)
        assert next(pendientes, None) is None, "Quedaron respuestas sin usar"
        return capsys.readouterr().out

    return _ejecutar


@pytest.fixture
def con_datos(ejecutar):
    ejecutar("1", "Lápiz", "Lápiz HB", "10", "2", "Papelería", "7", "1", "1")


def test_listas_vacias(ejecutar):
    salida = ejecutar("3", "4")
    assert "(No hay productos registrados.)" in salida
    assert "(No hay categorías registradas.)" in salida


def test_insertar_asociar_y_consultar(ejecutar):
    salida = ejecutar(
        "1", "Lápiz", "Lápiz HB", "10", "2", "Papelería", "3", "7", "1", "1", "3", "4"
    )
    assert "Producto 'Lápiz' insertado con éxito (ID: 1)." in salida
    assert "Categoría 'Papelería' insertada con éxito (ID: 1)." in salida
    assert "(Sin categorías asociadas)" in salida
    assert "asociado a categoría 'Papelería' correctamente" in salida
    assert "- Producto [ID 1]: Lápiz – Lápiz HB (Cantidad: 10)" in salida
    assert "    * Papelería [ID 1]" in salida
    assert "    * Lápiz [ID 1]" in salida


def test_actualizar(con_datos, ejecutar, session):
    salida = ejecutar("5", "p", "1", "", "", "3", "5", "c", "1", "Oficina")
    assert "Producto actualizado con éxito." in salida
    assert "Categoría actualizada con éxito." in salida
    producto = crud.buscar_producto(session, 1)
    assert (producto.nombre, producto.cantidad) == ("Lápiz", 3)
    assert crud.buscar_categoria(session, 1).nombre == "Oficina"


def test_actualizar_categoria_sin_cambios(con_datos, ejecutar):
    assert "No se ha cambiado nada." in ejecutar("5", "c", "1", "")


def test_eliminar_pide_confirmacion(con_datos, ejecutar, session):
    assert "Operación cancelada." in ejecutar("6", "p", "1", "n")
    assert len(crud.listar_productos(session)) == 1
    salida = ejecutar("6", "p", "1", "s", "6", "c", "1", "S")
    assert "Producto eliminado correctamente." in salida
    assert "Categoría eliminada correctamente." in salida
    assert crud.listar_productos(session) == []
    assert crud.listar_categorias(session) == []


def test_entradas_incorrectas_no_cierran_el_programa(con_datos, ejecutar):
    salida = ejecutar(
        *("9", "", "5", "z", "5", "p", "abc", "6", "c", "99"),
        *("1", "x", "x", "-1", "1", "", "x", "1", "2", " "),
        *("7", "1", "1", "5", "p", "1", "Otro", "", "dos"),
    )
    assert salida.count("Opción no válida.") == 2
    assert "Escriba p para producto o c para categoría." in salida
    assert "El ID debe ser un número entero válido" in salida
    assert "No se encontró una categoría con ese ID." in salida
    assert salida.count("La cantidad debe ser un número entero válido") == 2
    assert salida.count("El nombre no puede estar en blanco.") == 2
    assert "ya está asociado" in salida
    assert "Producto [ID 1]: Lápiz" in ejecutar("3")


@pytest.mark.parametrize("texto", ["", "-1", "1.5", "abc", "²", "9" * 19, "9" * 5000])
def test_enteros_no_validos(texto):
    """El original se cerraba con '²' y con números enormes."""
    with pytest.raises(crud.ErrorCatalogo):
        convertir_entero(texto)


def test_entero_valido():
    assert convertir_entero(" 42 ") == 42
