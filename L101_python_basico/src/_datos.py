import csv
import gzip
from pathlib import Path


ARCHIVO_DATOS = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"


def leer_registros():
    with gzip.open(ARCHIVO_DATOS, "rt", encoding="utf-8", newline="") as archivo:
        for letra, valor, fecha, codigos, metricas in csv.reader(archivo, delimiter="\t"):
            pares = [par.split(":", 1) for par in metricas.split(",") if par]
            yield (
                letra,
                int(valor),
                fecha,
                codigos.split(",") if codigos else [],
                [(clave, int(numero)) for clave, numero in pares],
            )
