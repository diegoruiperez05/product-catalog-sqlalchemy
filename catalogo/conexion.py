"""Conexión con la base de datos SQLite."""

from pathlib import Path

from sqlalchemy import Engine, StaticPool, create_engine, event

from catalogo.modelos import Base

ARCHIVO_BD = Path(__file__).resolve().parent.parent / "inventario.db"


def conectar(archivo: Path = ARCHIVO_BD) -> Engine:
    """Abre la base de datos y crea el archivo y las tablas si no existen."""
    return _preparar(create_engine(f"sqlite:///{archivo}"))


def conectar_en_memoria() -> Engine:
    """Crea una base de datos temporal que desaparece al cerrarse.

    ``StaticPool`` mantiene una única conexión, porque cada conexión nueva a
    SQLite en memoria abriría una base de datos vacía.
    """
    return _preparar(
        create_engine(
            "sqlite://",
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
    )


def _preparar(motor: Engine) -> Engine:
    event.listen(motor, "connect", _activar_claves_foraneas)
    Base.metadata.create_all(motor)
    return motor


def _activar_claves_foraneas(conexion, _registro) -> None:
    """SQLite no comprueba las claves foráneas si no se le pide."""
    conexion.execute("PRAGMA foreign_keys = ON")
