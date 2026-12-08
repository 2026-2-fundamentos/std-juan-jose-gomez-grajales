import re
from pathlib import Path

import pandas as pd


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    archivo = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"
    reporte = archivo.read_text(encoding="utf-8")
    encabezado_cluster = re.compile(
        r"^[ \t]*(\d+)[ \t]+(\d+)[ \t]+(\d+(?:,\d+)?)[ \t]*%[ \t]*",
        re.MULTILINE,
    )
    encabezados = list(encabezado_cluster.finditer(reporte))
    finales = [encabezado.start() for encabezado in encabezados[1:]] + [len(reporte)]
    registros = []

    for encabezado, fin in zip(encabezados, finales):
        cluster, cantidad, porcentaje = encabezado.groups()
        texto = reporte[encabezado.end():fin].strip().removesuffix(".")
        palabras_clave = ", ".join(
            " ".join(palabra.split()) for palabra in texto.split(",")
        )
        porcentaje_decimal = float(porcentaje.replace(",", "."))
        registros.append((int(cluster), int(cantidad), porcentaje_decimal, palabras_clave))

    return pd.DataFrame(
        registros,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
