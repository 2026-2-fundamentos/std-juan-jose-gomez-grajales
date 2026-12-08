import csv
import gzip
import json
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path


COLUMNAS_REQUERIDAS = {
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
}
FALTANTES = {"", "N/A"}
FORMATO_CORREO = re.compile(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+")


def unidades_invalidas(valor):
    if valor in FALTANTES:
        return False
    try:
        numero = Decimal(valor)
    except InvalidOperation:
        return False
    return numero.is_finite() and (numero <= 0 or numero != numero.to_integral_value())


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    laboratorio = Path(__file__).resolve().parents[1]
    archivo = laboratorio / "data" / "ventas.csv.gz"
    with gzip.open(archivo, "rt", encoding="utf-8-sig", newline="") as entrada:
        lector = csv.reader(entrada)
        encabezados = [
            "_".join(nombre.replace("\ufeff", "").lower().split())
            for nombre in next(lector)
        ]
        filas = [tuple(fila) for fila in lector]

    columnas = dict(zip(encabezados, zip(*filas))) if filas else dict.fromkeys(encabezados, ())
    ids = Counter(columnas.get("supplier_id", ()))
    reporte = {
        "row_count": len(filas),
        "column_count": len(encabezados),
        "missing_required_columns": sorted(COLUMNAS_REQUERIDAS - columnas.keys()),
        "unexpected_columns": sorted(columnas.keys() - COLUMNAS_REQUERIDAS),
        "duplicate_row_count": len(filas) - len(set(filas)),
        "duplicate_supplier_id_row_count": sum(
            cantidad for cantidad in ids.values() if cantidad > 1
        ),
        "missing_value_count_by_column": {
            nombre: sum(valor in FALTANTES for valor in valores)
            for nombre, valores in columnas.items()
        },
        "invalid_email_count": sum(
            FORMATO_CORREO.fullmatch(valor) is None
            for valor in columnas.get("contact_email", ())
        ),
        "invalid_unit_count": sum(
            unidades_invalidas(valor) for valor in columnas.get("units", ())
        ),
        "country_values": sorted(set(columnas.get("country", ()))),
    }

    salida = laboratorio / "submission" / "data_quality_report.json"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return reporte
