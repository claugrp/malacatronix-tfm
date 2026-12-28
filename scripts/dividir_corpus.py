"""Divide el corpus bilingüe de intenciones en entrenamiento, validación y test.

La división se hace por GRUPOS para evitar fugas de información:
  - una frase inglesa y su traducción (mismo id) van siempre al mismo conjunto;
  - las frases españolas repetidas (dos originales distintos que se traducen igual)
    también van juntas.

Además es ESTRATIFICADA: cada conjunto conserva la proporción de intenciones.

Uso:
    python scripts/dividir_corpus.py
"""
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

SEMILLA = 42
CORPUS = "data/corpus"


class UnionFind:
    """Estructura para unir elementos en grupos.

    Cada elemento apunta a un "padre"; el representante del grupo es el elemento
    que se apunta a sí mismo. unir(a, b) junta los grupos de a y b.
    """

    def __init__(self):
        self.padre = {}

    def raiz(self, x):
        self.padre.setdefault(x, x)
        while self.padre[x] != x:
            self.padre[x] = self.padre[self.padre[x]]  # acorta el camino para la próxima vez
            x = self.padre[x]
        return x

    def unir(self, a, b):
        self.padre[self.raiz(a)] = self.raiz(b)


def normalizar(texto: str) -> str:
    return " ".join(texto.lower().split())


def main() -> None:
    en = pd.read_csv(f"{CORPUS}/intenciones_en.csv")
    es = pd.read_csv(f"{CORPUS}/intenciones_es.csv")
    corpus = pd.concat([en, es], ignore_index=True)

    # 1. Construir los grupos. El punto de partida es el id: frase y traducción.
    uf = UnionFind()
    for id_ in corpus["id"]:
        uf.raiz(id_)
    # Después se unen los ids cuyos textos coinciden en el mismo idioma.
    for _, mismas in corpus.groupby(["idioma", corpus["texto"].map(normalizar)]):
        ids = mismas["id"].tolist()
        for otro in ids[1:]:
            uf.unir(ids[0], otro)
    corpus["grupo"] = corpus["id"].map(uf.raiz)

    # 2. Dividir. StratifiedGroupKFold reparte grupos completos intentando que
    #    cada pliegue tenga la misma proporción de intenciones. Con 20 pliegues,
    #    14 van a entrenamiento (70 %), 3 a validación (15 %) y 3 a test (15 %).
    sgkf = StratifiedGroupKFold(n_splits=20, shuffle=True, random_state=SEMILLA)
    corpus["pliegue"] = -1
    for k, (_, idx) in enumerate(sgkf.split(corpus, corpus["intencion"], corpus["grupo"])):
        corpus.loc[corpus.index[idx], "pliegue"] = k
    corpus["conjunto"] = pd.cut(corpus["pliegue"], bins=[-1, 13, 16, 19],
                                labels=["train", "val", "test"]).astype(str)

    # 3. Comprobaciones: ningún grupo puede aparecer en dos conjuntos.
    cruzados = corpus.groupby("grupo")["conjunto"].nunique().gt(1).sum()
    assert cruzados == 0, f"{cruzados} grupos aparecen en más de un conjunto"

    for nombre, parte in corpus.groupby("conjunto"):
        cols = ["id", "idioma", "texto", "intencion", "flags"]
        parte[cols].to_csv(f"{CORPUS}/intenciones_{nombre}.csv", index=False)

    # 4. Resumen
    resumen = corpus.pivot_table(index="conjunto", columns="idioma", values="id",
                                 aggfunc="count").reindex(["train", "val", "test"])
    resumen["total"] = resumen.sum(axis=1)
    resumen["%"] = (100 * resumen["total"] / len(corpus)).round(1)
    print(f"Grupos: {corpus['grupo'].nunique()} | frases: {len(corpus)}")
    print(resumen.to_string())
    dispersion = corpus.groupby(["conjunto", "intencion"]).size().groupby("conjunto").agg(["min", "max"])
    print("\nFrases por intención en cada conjunto (mín. y máx.):")
    print(dispersion.reindex(["train", "val", "test"]).to_string())


if __name__ == "__main__":
    main()
