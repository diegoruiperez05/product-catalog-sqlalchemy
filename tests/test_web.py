"""Pruebas de la interfaz web con el simulador oficial de Streamlit."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


def abrir():
    app = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=30).run()
    assert not app.exception
    return app


@pytest.fixture
def app():
    return abrir()


def pulsar(app, etiqueta, posicion=0):
    [b for b in app.button if b.label == etiqueta][posicion].click().run()
    assert not app.exception


def nombres(app, tabla=0):
    return list(app.dataframe[tabla].value["Nombre"])


def test_muestra_los_datos_ficticios(app):
    assert len(nombres(app)) == 4
    assert nombres(app, 1) == ["Informática", "Oficina", "Hogar"]


def test_insertar_actualizar_y_eliminar_producto(app):
    app.text_input(key="producto_nuevo_nombre").set_value("Libreta")
    app.text_input(key="producto_nuevo_descripcion").set_value("Tapa dura")
    pulsar(app, "Insertar")
    assert app.success[0].value == "Producto insertado con éxito."
    assert "Libreta" in nombres(app)

    app.selectbox(key="producto_elegido").set_value(5).run()
    app.text_input(key="producto_5_nombre").set_value("Cuaderno")
    pulsar(app, "Actualizar")
    assert "Cuaderno" in nombres(app)

    pulsar(app, "Eliminar")
    assert "Cuaderno" not in nombres(app)


def test_categorias(app):
    app.text_input(key="categoria").set_value("Hogar")
    pulsar(app, "Insertar", 1)
    assert "Ya existe" in app.error[0].value

    app.text_input(key="categoria").set_value("Jardín")
    pulsar(app, "Insertar", 1)
    assert "Jardín" in nombres(app, 1)

    app.text_input(key="categoria_1_nombre").set_value("Electrónica")
    pulsar(app, "Actualizar", 1)
    assert "Electrónica" in nombres(app, 1)


def test_asociar(app):
    pulsar(app, "Asociar")
    assert "ya está asociado" in app.error[0].value
    app.selectbox(key="asociar_categoria").set_value(3).run()
    pulsar(app, "Asociar")
    assert "asociado a 'Hogar'" in app.success[0].value


def test_catalogo_vacio(app):
    for _ in range(4):
        pulsar(app, "Eliminar")
    for _ in range(3):
        pulsar(app, "Eliminar")
    assert [aviso.value for aviso in app.info] == [
        "No hay productos registrados.",
        "No hay categorías registradas.",
        "Hace falta al menos un producto y una categoría.",
    ]


def test_cada_visitante_tiene_sus_propios_datos(app):
    otra = abrir()
    pulsar(app, "Eliminar")
    otra.run()
    assert len(nombres(app)) == 3
    assert len(nombres(otra)) == 4
    assert not (RAIZ / "inventario.db").exists()
