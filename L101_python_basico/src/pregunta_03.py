from collections import defaultdict

from ._datos import leer_registros


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """

    sumas = defaultdict(int)
    for letra, valor, _, _, _ in leer_registros():
        sumas[letra] += valor
    return sorted(sumas.items())
