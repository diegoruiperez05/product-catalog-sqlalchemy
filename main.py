"""Punto de entrada de la aplicación de consola."""

from sqlalchemy.orm import Session

from catalogo.conexion import conectar
from catalogo.menu import menu


def main() -> None:
    motor = conectar()
    try:
        with Session(motor) as session:
            menu(session)
    except (KeyboardInterrupt, EOFError):
        print("\nSaliendo del programa... ¡Hasta pronto!")
    finally:
        motor.dispose()


if __name__ == "__main__":
    main()
