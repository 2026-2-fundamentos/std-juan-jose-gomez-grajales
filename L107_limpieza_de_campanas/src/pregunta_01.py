from pathlib import Path

import pandas as pd


MONTH_NUMBERS = {
    month: number
    for number, month in enumerate(
        ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"),
        start=1,
    )
}


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    activity_dir = Path(__file__).resolve().parents[1]
    files = sorted((activity_dir / "data").glob("bank-marketing-campaing-*.csv.gz"))
    data = pd.concat((pd.read_csv(path) for path in files), ignore_index=True)
    data = data.sort_values("client_id", ignore_index=True)

    client = data[
        ["client_id", "age", "job", "marital", "education", "credit_default", "mortgage"]
    ].copy()
    client["job"] = client["job"].str.replace(".", "", regex=False).str.replace("-", "_", regex=False)
    client["education"] = (
        client["education"].replace("unknown", pd.NA).str.replace(".", "_", regex=False)
    )
    for column in ("credit_default", "mortgage"):
        client[column] = client[column].eq("yes").fillna(False).astype(int)

    campaign = data[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
        ]
    ].copy()
    campaign["previous_outcome"] = campaign["previous_outcome"].eq("success").fillna(False).astype(int)
    campaign["campaign_outcome"] = campaign["campaign_outcome"].eq("yes").fillna(False).astype(int)
    date_parts = {"year": 2022, "month": data["month"].map(MONTH_NUMBERS), "day": data["day"]}
    campaign["last_contact_date"] = pd.to_datetime(date_parts).dt.strftime("%Y-%m-%d")

    economics = data[["client_id", "cons_price_idx", "euribor_three_months"]].copy()
    output_dir = activity_dir / "submission"
    output_dir.mkdir(exist_ok=True)
    for name, table in (
        ("client", client),
        ("campaign", campaign),
        ("economics", economics),
    ):
        table.to_csv(output_dir / f"{name}.csv", index=False, encoding="utf-8")

    return client, campaign, economics
