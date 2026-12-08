from ._datos import leer_tabla


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """

    categorias = leer_tabla("tbl0.tsv")
    metricas = leer_tabla("tbl2.tsv")
    tabla = categorias.merge(metricas, on="c0")
    return tabla.groupby("c1")["c5b"].sum()
