from pathlib import Path

import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter


def guardar_mapa(retencion, ultimo_mes, salida):
    matriz = retencion.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )
    periodos = range(ultimo_mes.ordinal - matriz.index[0].ordinal + 1)
    matriz = matriz.reindex(columns=periodos).fillna(0)
    for cohorte in matriz.index:
        meses_observables = ultimo_mes.ordinal - cohorte.ordinal
        matriz.loc[cohorte, meses_observables + 1:] = float("nan")

    figura = Figure(figsize=(9, 6), layout="constrained")
    FigureCanvasAgg(figura)
    eje = figura.subplots()
    imagen = eje.imshow(matriz, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    eje.set_xticks(list(periodos))
    eje.set_yticks(range(len(matriz.index)), matriz.index.astype(str))
    eje.set(xlabel="Meses desde la primera compra", ylabel="Cohorte",
            title="Retención mensual de clientes")
    figura.colorbar(imagen, ax=eje, format=PercentFormatter(xmax=1), label="Retención")

    for fila, valores in enumerate(matriz.to_numpy()):
        for columna, valor in enumerate(valores):
            if pd.notna(valor):
                eje.text(
                    columna, fila, f"{valor:.0%}", ha="center", va="center",
                    color="white" if valor > 0.6 else "#17243a",
                )
    figura.savefig(salida, dpi=160)


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    laboratorio = Path(__file__).resolve().parents[1]
    datos = pd.read_csv(
        laboratorio / "data" / "sales.csv.gz",
        usecols=["CustomerID", "OrderDate"],
        parse_dates=["OrderDate"],
    ).dropna(subset=["CustomerID", "OrderDate"])
    mes_compra = datos["OrderDate"].dt.to_period("M")
    datos["cohort_month"] = mes_compra.groupby(datos["CustomerID"]).transform("min")
    cohorte = datos["cohort_month"]
    datos["period_index"] = (
        (mes_compra.dt.year - cohorte.dt.year) * 12 + mes_compra.dt.month - cohorte.dt.month
    )

    retencion = (
        datos.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
    )
    tamanos = retencion.loc[retencion["period_index"].eq(0)].set_index("cohort_month")
    retencion["cohort_size"] = retencion["cohort_month"].map(tamanos["active_customers"])
    retencion["retention_rate"] = retencion["active_customers"] / retencion["cohort_size"]

    salida = laboratorio / "submission"
    salida.mkdir(exist_ok=True)
    guardar_mapa(retencion, mes_compra.max(), salida / "cohort_retention_heatmap.png")
    retencion["cohort_month"] = retencion["cohort_month"].astype(str)
    retencion.to_csv(salida / "cohort_retention.csv", index=False)
    return retencion
