"""Compatibilidad: `python -m congreso.boletin` genera el sitio completo (ver sitio.py)."""
from .sitio import Sitio, main  # noqa: F401


def generar(data, out, fecha=None, marca=None, semanal=False):
    return Sitio(data, out, fecha, marca).generar(semanal=semanal)


if __name__ == "__main__":
    main()
