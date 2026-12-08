from collections import defaultdict

from ._datos import leer_registros


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    valores_por_letra = defaultdict(list)
    for letra, valor, _, _, _ in leer_registros():
        valores_por_letra[letra].append(valor)
    return [
        (letra, max(valores), min(valores))
        for letra, valores in sorted(valores_por_letra.items())
    ]
