from pathlib import Path

import numpy as np
import pandas as pd


DIAS_SEMANA = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
]


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    laboratorio = Path(__file__).resolve().parents[1]
    tablas = []
    for canal in ("letter", "web"):
        archivo = laboratorio / "data" / f"historical_requests_{canal}.csv.gz"
        solicitudes = pd.read_csv(archivo).drop_duplicates()
        tablas.append(solicitudes.assign(channel=canal))
    datos = pd.concat(tablas, ignore_index=True)

    entrada = pd.to_datetime(datos["in_date"], format="%Y-%m-%d")
    respuesta = pd.to_datetime(datos["out_date"], format="%Y-%m-%d")
    respondidas = respuesta.notna()
    datos["year"] = entrada.dt.year
    datos["answered"] = respondidas
    datos["pending"] = ~respondidas
    datos["calendar_days"] = (respuesta - entrada).dt.days
    datos["business_days"] = np.nan

    # busday_count incluye el extremo inicial y excluye el final.
    dia = np.timedelta64(1, "D")
    inicio = entrada[respondidas].to_numpy(dtype="datetime64[D]") + dia
    fin = respuesta[respondidas].to_numpy(dtype="datetime64[D]") + dia
    datos.loc[respondidas, "business_days"] = np.busday_count(inicio, fin)
    datos["on_time"] = respondidas & datos["business_days"].le(15)

    canales = datos.groupby("channel", as_index=False).agg(
        requests=("answered", "size"),
        answered=("answered", "sum"),
        pending=("pending", "sum"),
        median_business_days=("business_days", "median"),
        on_time_rate=("on_time", "mean"),
    )
    anual = datos.groupby(["year", "channel"], as_index=False).agg(
        requests=("answered", "size"),
        pending=("pending", "sum"),
        on_time_rate=("on_time", "mean"),
    )
    por_dia = datos.groupby("day_name").agg(
        requests=("answered", "size"),
        median_calendar_days=("calendar_days", "median"),
        median_business_days=("business_days", "median"),
    ).reindex(DIAS_SEMANA).reset_index()

    salida = laboratorio / "submission"
    salida.mkdir(exist_ok=True)
    for nombre, tabla in (
        ("channel_summary.csv", canales),
        ("yearly_summary.csv", anual),
        ("entry_day_summary.csv", por_dia),
    ):
        tabla.to_csv(salida / nombre, index=False)
    return canales, anual, por_dia
