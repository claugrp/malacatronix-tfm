"""Valida, ensambla y divide el corpus de urgencia.

Entrada: data/urgencia/{es,en}/<intencion>.tsv, una frase por línea con el
formato "urgencia<TAB>texto". La línea N del archivo español y la línea N del
inglés son la misma frase en los dos idiomas.

Comprobaciones (si alguna falla, el script se detiene sin escribir nada):
  1. Los dos idiomas tienen las mismas intenciones y el mismo número de líneas.
  2. Cada pareja ES/EN tiene la misma etiqueta de urgencia.
  3. Cada pareja contiene los mismos números (tras quitar separadores de miles
     y decimales), para detectar importes o pedidos mal copiados.
  4. No hay textos vacíos ni repetidos dentro de un idioma.

Salida:
  data/urgencia/urgencia.csv                 corpus completo (ES + EN)
  data/urgencia/urgencia_{train,val,test}.csv
  docs/revision/revision_urgencia.csv         hoja de revisión manual

Uso: python scripts/preparar_urgencia.py
"""

import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

RAIZ = Path(__file__).resolve().parent.parent
DIR_URGENCIA = RAIZ / "data" / "urgencia"
DIR_REVISION = RAIZ / "docs" / "revision"
NIVELES = ("baja", "media", "alta")
SEMILLA = 42


def leer_tsv(ruta: Path) -> list[tuple[str, str]]:
    """Devuelve una lista de (urgencia, texto) con el orden del archivo."""
    filas = []
    for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        if not linea.strip():
            continue
        partes = linea.split("\t")
        if len(partes) != 2 or partes[0] not in NIVELES or not partes[1].strip():
            sys.exit(f"Formato incorrecto en {ruta.name}, línea {n}: {linea!r}")
        filas.append((partes[0], partes[1].strip()))
    return filas


def numeros(texto: str) -> Counter:
    """Números del texto sin separadores: '1.299,00 €' y '€1,299.00' -> 129900."""
    return Counter(re.findall(r"\d+", re.sub(r"(?<=\d)[.,](?=\d)", "", texto)))


def normalizar(texto: str) -> str:
    return " ".join(texto.lower().split())


def main() -> None:
    errores = []
    filas = []
    intenciones = sorted(p.stem for p in (DIR_URGENCIA / "es").glob("*.tsv"))
    if intenciones != sorted(p.stem for p in (DIR_URGENCIA / "en").glob("*.tsv")):
        sys.exit("Las carpetas es/ y en/ no contienen las mismas intenciones.")

    for intencion in intenciones:
        es = leer_tsv(DIR_URGENCIA / "es" / f"{intencion}.tsv")
        en = leer_tsv(DIR_URGENCIA / "en" / f"{intencion}.tsv")
        if len(es) != len(en):
            errores.append(f"{intencion}: {len(es)} líneas ES y {len(en)} EN")
            continue
        for n, ((u_es, t_es), (u_en, t_en)) in enumerate(zip(es, en), 1):
            if u_es != u_en:
                errores.append(f"{intencion} línea {n}: urgencia {u_es} / {u_en}")
            if numeros(t_es) != numeros(t_en):
                errores.append(f"{intencion} línea {n}: números distintos\n"
                               f"   ES: {t_es}\n   EN: {t_en}")
            # La pareja comparte id: es la unidad que nunca se separa.
            pid = f"ug-{len(filas) // 2:04d}"
            filas.append((pid, "es", t_es, intencion, u_es))
            filas.append((pid, "en", t_en, intencion, u_en))

    df = pd.DataFrame(filas, columns=["id", "idioma", "texto", "intencion", "urgencia"])
    for idioma, grupo in df.groupby("idioma"):
        repetidos = grupo[grupo["texto"].map(normalizar).duplicated(keep=False)]
        for texto in repetidos["texto"].unique():
            errores.append(f"Texto repetido ({idioma}): {texto}")

    if errores:
        print(f"{len(errores)} errores:")
        print("\n".join(f" - {e}" for e in errores))
        sys.exit(1)

    # División 70/15/15 por parejas, estratificada por intención y urgencia a la
    # vez. Se divide la tabla de parejas (una fila por id) y luego cada frase
    # hereda el conjunto de su pareja, así ES y EN nunca quedan separadas.
    # Primero 70/30 y después ese 30 % en dos mitades (val y test).
    parejas = df[df["idioma"] == "es"][["id", "intencion", "urgencia"]]
    estrato = parejas["intencion"] + "|" + parejas["urgencia"]
    train_ids, resto = train_test_split(
        parejas, test_size=0.30, stratify=estrato, random_state=SEMILLA)
    val_ids, test_ids = train_test_split(
        resto, test_size=0.50, stratify=estrato.loc[resto.index], random_state=SEMILLA)
    asignacion = {**dict.fromkeys(train_ids["id"], "train"),
                  **dict.fromkeys(val_ids["id"], "val"),
                  **dict.fromkeys(test_ids["id"], "test")}
    df["conjunto"] = df["id"].map(asignacion)
    assert df["conjunto"].notna().all()
    assert df.groupby("id")["conjunto"].nunique().max() == 1

    df.drop(columns="conjunto").to_csv(DIR_URGENCIA / "urgencia.csv", index=False)
    for nombre in ("train", "val", "test"):
        parte = df[df["conjunto"] == nombre].drop(columns="conjunto")
        parte.to_csv(DIR_URGENCIA / f"urgencia_{nombre}.csv", index=False)

    # Hoja de revisión: una fila por pareja, con ES y EN uno al lado del otro.
    ancho = df.pivot(index="id", columns="idioma", values="texto")
    meta = df[df["idioma"] == "es"].set_index("id")[["intencion", "urgencia"]]
    revision = meta.join(ancho)[["intencion", "urgencia", "es", "en"]]
    revision["de acuerdo (sí/no)"] = ""
    revision["urgencia correcta"] = ""
    revision["comentario"] = ""
    DIR_REVISION.mkdir(parents=True, exist_ok=True)
    revision.to_csv(DIR_REVISION / "revision_urgencia.csv", encoding="utf-8-sig")

    print(f"OK: {len(df)} frases ({len(df) // 2} parejas, {len(intenciones)} intenciones)")
    print(pd.crosstab(df["conjunto"], df["urgencia"], margins=True))


if __name__ == "__main__":
    main()
