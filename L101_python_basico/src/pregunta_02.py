from collections import Counter

from ._datos import leer_registros


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """

    cantidades = Counter(letra for letra, _, _, _, _ in leer_registros())
    return sorted(cantidades.items())
