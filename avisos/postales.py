"""Postales de la asesoría disponibles en el selector de cada aviso."""
from dataclasses import dataclass
from functools import lru_cache

from PySide6.QtGui import QImage

from . import config


@dataclass(frozen=True)
class Postal:
    nombre: str
    texto: str


_FIRMA = ("¡Felices fiestas!\nGracias por contar con nosotros un año más.\n"
          "Le deseamos una Navidad en familia.\nRicardo y Elena")

CATALOGO = {
    "ricardo-elena-completo": Postal("Ricardo y Elena · Fondo completo", _FIRMA),
    "ricardo-elena": Postal("Ricardo y Elena · Fondo difuminado", _FIRMA),
    "ricardo-elena-blanco": Postal("Ricardo y Elena · Fondo blanco", _FIRMA),
    "murcia-2027": Postal(
        "Murcia 2027 · Fondo completo",
        "Felices fiestas\nDesde Murcia, le deseamos un 2027 lleno de salud y alegría.\n"
        "Asesoría E. Marín",
    ),
}


@lru_cache(maxsize=len(CATALOGO))
def imagen(clave: str) -> QImage:
    if clave not in CATALOGO:
        raise ValueError("La postal seleccionada no está disponible.")
    img = QImage(str(config.asset("postales", clave + ".png")))
    if img.isNull():
        raise ValueError("No se pudo cargar la postal. Elija otra o seleccione «Sin postal».")
    return img
