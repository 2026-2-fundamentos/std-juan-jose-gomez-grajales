from pathlib import Path

import pandas as pd


DIRECTORIO_DATOS = Path(__file__).resolve().parents[1] / "data"


def leer_tabla(nombre):
    return pd.read_csv(DIRECTORIO_DATOS / nombre, sep="\t")
