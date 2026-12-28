"""Modelo de referencia: TF-IDF + regresión logística.

Entrena dos clasificadores independientes:
  - intención (14 clases) con el corpus de intenciones (derivado de Bitext);
  - urgencia (baja/media/alta) con el corpus de urgencia propio.

Protocolo:
  1. Los hiperparámetros se eligen con el conjunto de validación (macro-F1).
  2. El modelo elegido se evalúa una sola vez con el conjunto de test.
  3. El clasificador de intenciones se evalúa además con el test del corpus de
     urgencia, que también lleva etiqueta de intención: es una prueba fuera de
     distribución (mensajes más largos y de estilo distinto a Bitext). Se
     entrena en dos variantes: solo Bitext, y Bitext más el train de urgencia.
  4. Para la urgencia se añade un baseline trivial de palabras clave.

Salida: results/tfidf/metricas.json, informes por clase y matrices de confusión.
Uso: python scripts/entrenar_tfidf.py
"""

import json
import re
from itertools import product
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, recall_score)
from sklearn.pipeline import FeatureUnion, Pipeline

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "results" / "tfidf"
MODELOS = RAIZ / "models" / "tfidf"
SEMILLA = 42

# Rejilla pequeña a propósito: el objetivo es un baseline honesto, no exprimirlo.
#   C: inverso de la regularización. C bajo = modelo más simple (pesos pequeños).
#   char_max: longitud máxima de los n-gramas de caracteres.
REJILLA = {"C": [1, 10, 100], "char_max": [4, 5]}


def construir_modelo(C: float, char_max: int, balanceado: bool) -> Pipeline:
    """Une dos vistas del texto en un solo vector y le pone un clasificador encima.

    - Palabras (1-2 gramas): captan expresiones como "no reconozco" o "track order".
    - Caracteres (2-char_max) dentro de cada palabra ("char_wb"): toleran erratas,
      porque "invoise" e "invoice" comparten la mayoría de sus trozos.
    sublinear_tf usa 1 + log(frecuencia), para que repetir una palabra cinco veces
    no pese cinco veces más.
    """
    vectores = FeatureUnion([
        ("palabras", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True,
                                     lowercase=True, min_df=1)),
        ("caracteres", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, char_max),
                                       sublinear_tf=True, lowercase=True, min_df=2)),
    ])
    clasificador = LogisticRegression(
        C=C, max_iter=3000, random_state=SEMILLA,
        class_weight="balanced" if balanceado else None)
    return Pipeline([("tfidf", vectores), ("lr", clasificador)])


def elegir_y_entrenar(train: pd.DataFrame, val: pd.DataFrame, etiqueta: str,
                      balanceado: bool) -> tuple[Pipeline, dict, list]:
    """Prueba cada combinación de la rejilla y se queda con la de mejor macro-F1
    en validación. Devuelve el modelo, sus hiperparámetros y la tabla de pruebas."""
    pruebas = []
    mejor = None
    for C, char_max in product(REJILLA["C"], REJILLA["char_max"]):
        modelo = construir_modelo(C, char_max, balanceado)
        modelo.fit(train["texto"], train[etiqueta])
        f1 = f1_score(val[etiqueta], modelo.predict(val["texto"]), average="macro")
        pruebas.append({"C": C, "char_max": char_max, "macro_f1_val": round(f1, 4)})
        print(f"   C={C:<4} char_max={char_max}  macro-F1 val = {f1:.4f}")
        if mejor is None or f1 > mejor[0]:
            mejor = (f1, modelo, {"C": C, "char_max": char_max})
    return mejor[1], mejor[2], pruebas


def evaluar(y_real, y_pred, idiomas, nombre: str, clases: list[str]) -> dict:
    """Métricas globales y por idioma; guarda el informe por clase y la matriz."""
    resultado = {
        "n": len(y_real),
        "accuracy": round(accuracy_score(y_real, y_pred), 4),
        "macro_f1": round(f1_score(y_real, y_pred, average="macro", zero_division=0), 4),
        "por_idioma": {},
    }
    for idioma in sorted(set(idiomas)):
        m = idiomas == idioma
        resultado["por_idioma"][idioma] = {
            "accuracy": round(accuracy_score(y_real[m], y_pred[m]), 4),
            "macro_f1": round(f1_score(y_real[m], y_pred[m], average="macro", zero_division=0), 4),
        }
    (SALIDA / f"informe_{nombre}.txt").write_text(
        classification_report(y_real, y_pred, labels=clases, digits=3, zero_division=0), encoding="utf-8")
    pd.DataFrame(confusion_matrix(y_real, y_pred, labels=clases),
                 index=clases, columns=clases).to_csv(SALIDA / f"confusion_{nombre}.csv")
    return resultado


def baseline_palabras_clave(textos: pd.Series) -> list[str]:
    """Regla trivial: 'alta' si aparece una palabra de urgencia; si no, 'baja'.
    Sirve para demostrar que el corpus no se resuelve con palabras clave."""
    patron = re.compile(r"\b(urgente|urgentemente|ya|hoy|inmediat\w*|"
                        r"urgent|urgently|now|today|immediate\w*)\b", re.IGNORECASE)
    return ["alta" if patron.search(t) else "baja" for t in textos]


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    MODELOS.mkdir(parents=True, exist_ok=True)
    leer = lambda ruta: pd.read_csv(RAIZ / ruta)
    it_train, it_val, it_test = (leer(f"data/corpus/intenciones_{p}.csv")
                                 for p in ("train", "val", "test"))
    ur_train, ur_val, ur_test = (leer(f"data/urgencia/urgencia_{p}.csv")
                                 for p in ("train", "val", "test"))
    metricas = {}

    # --- Intención ---------------------------------------------------------
    # Dos variantes de datos de entrenamiento:
    #   "bitext": solo el corpus de intenciones.
    #   "mixto":  además, los mensajes realistas del train de urgencia (que
    #             también llevan intención). En Bitext solo cancel/change/
    #             track_order contienen números de pedido, y el modelo aprende
    #             ese atajo; los mensajes realistas lo rompen.
    # En ambos casos el test realista (urgencia_test) queda sin tocar.
    clases_it = sorted(it_train["intencion"].unique())
    variantes = {
        "bitext": (it_train, it_val),
        "mixto": (pd.concat([it_train, ur_train]), pd.concat([it_val, ur_val])),
    }
    for variante, (train, val) in variantes.items():
        print(f"Intención ({variante}): búsqueda de hiperparámetros")
        modelo_it, params_it, pruebas_it = elegir_y_entrenar(
            train, val, "intencion", balanceado=False)
        metricas[f"intencion_{variante}"] = {
            "hiperparametros": params_it,
            "rejilla": pruebas_it,
            "test": evaluar(it_test["intencion"], modelo_it.predict(it_test["texto"]),
                            it_test["idioma"], f"intencion_{variante}_test", clases_it),
            # Mensajes realistas del corpus de urgencia (test), nunca vistos.
            "test_realista": evaluar(
                ur_test["intencion"], modelo_it.predict(ur_test["texto"]),
                ur_test["idioma"], f"intencion_{variante}_realista", clases_it),
        }
        joblib.dump(modelo_it, MODELOS / f"intencion_{variante}.joblib")

    # --- Urgencia ----------------------------------------------------------
    print("Urgencia: búsqueda de hiperparámetros")
    modelo_ur, params_ur, pruebas_ur = elegir_y_entrenar(
        ur_train, ur_val, "urgencia", balanceado=True)
    clases_ur = ["baja", "media", "alta"]
    pred_ur = modelo_ur.predict(ur_test["texto"])
    pred_kw = pd.Series(baseline_palabras_clave(ur_test["texto"]))
    metricas["urgencia"] = {
        "hiperparametros": params_ur,
        "rejilla": pruebas_ur,
        "test": evaluar(ur_test["urgencia"], pred_ur, ur_test["idioma"],
                        "urgencia_test", clases_ur),
        "baseline_palabras_clave": evaluar(ur_test["urgencia"], pred_kw.values,
                                           ur_test["idioma"], "urgencia_kw", clases_ur),
    }
    for clave, pred in (("test", pred_ur), ("baseline_palabras_clave", pred_kw)):
        metricas["urgencia"][clave]["recall_alta"] = round(recall_score(
            ur_test["urgencia"], pred, labels=["alta"], average="macro"), 4)
    joblib.dump(modelo_ur, MODELOS / "urgencia.joblib")

    (SALIDA / "metricas.json").write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")

    # --- Resumen por pantalla ---------------------------------------------
    print("\nRESULTADOS EN TEST")
    for tarea, claves in (("intencion_bitext", ("test", "test_realista")),
                          ("intencion_mixto", ("test", "test_realista")),
                          ("urgencia", ("test", "baseline_palabras_clave"))):
        for clave in claves:
            r = metricas[tarea][clave]
            extra = f"  recall(alta)={r['recall_alta']}" if "recall_alta" in r else ""
            idiomas = "  ".join(f"{i}: F1={v['macro_f1']}" for i, v in r["por_idioma"].items())
            print(f"{tarea:<17} {clave:<24} n={r['n']:<5} acc={r['accuracy']:.3f} "
                  f"macroF1={r['macro_f1']:.3f}{extra}   [{idiomas}]")


if __name__ == "__main__":
    main()
