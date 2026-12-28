"""Valida las traducciones por lotes y genera el corpus en español.

Cada lote es un archivo data/corpus/traduccion/<intencion>.tsv con dos columnas
separadas por tabulador: el número del id (sin el prefijo "bx-") y la traducción.

Uso:
    python scripts/ensamblar_traduccion.py            # valida y ensambla
    python scripts/ensamblar_traduccion.py --validar  # solo valida los lotes existentes
"""
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

CORPUS = Path("data/corpus")
LOTES = CORPUS / "traduccion"
NUMERO = re.compile(r"\d+")  # números de pedido, importes, cifras sueltas


def leer_lote(ruta: Path) -> pd.DataFrame:
    # quoting=3 (QUOTE_NONE): las comillas del texto se leen tal cual, sin interpretarlas.
    lote = pd.read_csv(ruta, sep="\t", header=None, names=["num", "texto_es"],
                       dtype=str, quoting=3, keep_default_na=False)
    lote["id"] = "bx-" + lote["num"]
    return lote


def validar(en: pd.DataFrame, lote: pd.DataFrame, intencion: str) -> list[str]:
    errores = []
    esperados = set(en.loc[en["intencion"] == intencion, "id"])
    recibidos = set(lote["id"])
    if lote["id"].duplicated().any():
        errores.append(f"ids repetidos: {lote.loc[lote['id'].duplicated(), 'id'].tolist()}")
    if esperados - recibidos:
        errores.append(f"faltan {len(esperados - recibidos)} ids, p. ej. {sorted(esperados - recibidos)[:3]}")
    if recibidos - esperados:
        errores.append(f"ids que no son de esta intención: {sorted(recibidos - esperados)[:3]}")
    vacias = lote["texto_es"].str.strip() == ""
    if vacias.any():
        errores.append(f"traducciones vacías: {lote.loc[vacias, 'id'].tolist()}")

    # Las cifras deben coincidir exactamente entre original y traducción.
    originales = en.set_index("id")["texto"]
    for fila in lote.itertuples():
        if fila.id not in originales:
            continue
        cifras_en = Counter(NUMERO.findall(originales[fila.id]))
        cifras_es = Counter(NUMERO.findall(fila.texto_es))
        if cifras_en != cifras_es:
            errores.append(f"{fila.id}: cifras distintas {dict(cifras_en)} -> {dict(cifras_es)}")
    return errores


def main(solo_validar: bool) -> None:
    en = pd.read_csv(CORPUS / "intenciones_en.csv")
    intenciones = sorted(en["intencion"].unique())
    traducidas, total_errores = [], 0

    for intencion in intenciones:
        ruta = LOTES / f"{intencion}.tsv"
        if not ruta.exists():
            print(f"PENDIENTE {intencion}")
            continue
        lote = leer_lote(ruta)
        errores = validar(en, lote, intencion)
        print(f"{'OK' if not errores else 'REVISAR':9} {intencion} ({len(lote)} frases)")
        for e in errores:
            print(f"          - {e}")
        total_errores += len(errores)
        traducidas.append(lote[["id", "texto_es"]])

    if solo_validar or total_errores or len(traducidas) < len(intenciones):
        if not solo_validar:
            print("\nNo se ensambla: hay lotes pendientes o con errores.")
        return

    # Ensamblar: cada frase española hereda intención, flags e id de su original.
    es = en.merge(pd.concat(traducidas), on="id", how="inner")
    es = es.assign(idioma="es", texto=es["texto_es"]).drop(columns="texto_es")
    es.to_csv(CORPUS / "intenciones_es.csv", index=False)
    print(f"\nGenerado {CORPUS / 'intenciones_es.csv'}: {len(es)} frases")


if __name__ == "__main__":
    main(solo_validar="--validar" in sys.argv)
