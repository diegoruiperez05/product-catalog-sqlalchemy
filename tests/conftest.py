import pytest
from sqlalchemy.orm import Session

from catalogo.conexion import conectar_en_memoria


@pytest.fixture
def session():
    """Sesión sobre una base de datos vacía en memoria."""
    motor = conectar_en_memoria()
    with Session(motor) as sesion:
        yield sesion
    motor.dispose()
