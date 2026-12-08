from collections import Counter

from ._datos import leer_registros


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """

    cantidades = Counter(fecha[5:7] for _, _, fecha, _, _ in leer_registros())
    return sorted(cantidades.items())
