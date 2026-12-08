from pathlib import Path

import pandas as pd


COLUMNAS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]
COLUMNAS_TEXTO = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    laboratorio = Path(__file__).resolve().parents[1]
    origen = laboratorio / "data" / "solicitudes_de_credito.csv.gz"
    datos = pd.read_csv(origen, sep=";", usecols=COLUMNAS, dtype="string")[COLUMNAS]

    for columna in COLUMNAS_TEXTO:
        datos[columna] = (
            datos[columna].str.lower().str.replace(r"[\s_-]+", " ", regex=True).str.strip()
        )
    datos = datos.replace("", pd.NA)

    fechas = datos["fecha_de_beneficio"].str.strip()
    fechas_limpias = pd.to_datetime(fechas, format="%d/%m/%Y", errors="coerce")
    for formato in ("%Y-%m-%d", "%Y/%m/%d"):
        fechas_limpias = fechas_limpias.fillna(
            pd.to_datetime(fechas, format=formato, errors="coerce")
        )
    datos["fecha_de_beneficio"] = fechas_limpias.dt.strftime("%Y-%m-%d")

    datos["monto_del_credito"] = (
        datos["monto_del_credito"].str.replace(r"[$,\s]", "", regex=True)
    )
    for columna in ("estrato", "monto_del_credito", "comuna_ciudadano"):
        numeros = pd.to_numeric(datos[columna], errors="coerce")
        datos[columna] = numeros.where(numeros.mod(1).eq(0)).astype("Int64")

    requeridas = [columna for columna in COLUMNAS if columna != "comuna_ciudadano"]
    datos = datos.dropna(subset=requeridas).drop_duplicates()

    salida = laboratorio / "submission" / "solicitudes_de_credito.csv"
    salida.parent.mkdir(exist_ok=True)
    datos.to_csv(salida, sep=";", index=False, encoding="utf-8")
