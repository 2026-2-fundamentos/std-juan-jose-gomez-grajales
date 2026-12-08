from collections import defaultdict

from ._datos import leer_registros


def pregunta_07():
    """
    Para cada valor distinto de la segunda columna (`value`), construya la
    lista de letras de la primera columna (`letter`) que aparecen con ese
    valor. Conserve las letras repetidas y el orden en que aparecen en el
    archivo. Retorne una lista de tuplas `(valor, letras)` ordenada por el
    valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["E", "B", "E"]), (2, ["A", "E"]), ...]
    """

    letras_por_valor = defaultdict(list)
    for letra, valor, _, _, _ in leer_registros():
        letras_por_valor[valor].append(letra)
    return sorted(letras_por_valor.items())
