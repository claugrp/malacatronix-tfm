"""Prepara el corpus de intenciones en inglés a partir del dataset de Bitext.

Pasos:
  1. Filtra las 14 intenciones del proyecto.
  2. Elimina las frases repetidas (evita fugas entre entrenamiento y test).
  3. Muestrea el mismo número de frases por intención (corpus equilibrado).
  4. Sustituye los marcadores {{...}} por valores realistas y coherentes con la tienda.

Uso:
    python scripts/preparar_corpus.py data/raw/bitext.csv data/corpus/intenciones_en.csv

Datos derivados de Bitext (CDLA-Sharing-1.0). Ver data/corpus/README.md.
"""
import random
import re
import sys

import pandas as pd

SEMILLA = 42             # fija el azar: cualquiera que ejecute el script obtiene el mismo corpus
FRASES_POR_INTENCION = 300

INTENCIONES = [
    "cancel_order", "change_order", "track_order",
    "delivery_options", "delivery_period", "change_shipping_address",
    "check_payment_methods", "payment_issue",
    "check_refund_policy", "get_refund", "track_refund",
    "get_invoice",
    "complaint", "contact_human_agent",
]

# --- Valores para rellenar los marcadores -----------------------------------
# Coherentes con Malacatronix: solo envía a España y cobra en euros.
NOMBRES = ["Lucía", "Javier", "Carmen", "David", "Sarah", "James", "Emma", "Pablo",
           "Marta", "Oliver", "Ana", "Daniel", "Sophie", "Miguel", "Laura", "Thomas"]
CIUDADES = ["Málaga", "Marbella", "Fuengirola", "Sevilla", "Granada", "Madrid",
            "Valencia", "Barcelona", "Palma", "Las Palmas", "Santa Cruz de Tenerife",
            "Alicante", "Bilbao", "Murcia"]
# La tienda no envía al extranjero: el "país" de destino se interpreta como zona de envío.
ZONAS = ["Spain", "the Canary Islands", "the Balearic Islands", "Ceuta", "Melilla"]


def rellenar(texto: str, rng: random.Random) -> str:
    """Sustituye cada marcador por un valor aleatorio (pero reproducible gracias a rng)."""
    reemplazos = {
        "{{Order Number}}": lambda: f"MX{rng.randint(100000, 999999)}",
        "{{Invoice Number}}": lambda: f"FAC-2026-{rng.randint(10000, 99999)}",
        "{{Person Name}}": lambda: rng.choice(NOMBRES),
        "{{Delivery City}}": lambda: rng.choice(CIUDADES),
        "{{Delivery Country}}": lambda: rng.choice(ZONAS),
        "{{Currency Symbol}}": lambda: "€",
        "{{Refund Amount}}": lambda: f"{rng.randint(15, 1500)}",
    }
    for marcador, generar in reemplazos.items():
        # Un bucle while (y no replace) para que cada aparición reciba un valor distinto.
        while marcador in texto:
            texto = texto.replace(marcador, generar(), 1)
    # Bitext a veces escribe la moneda como palabra: la tienda cobra en euros.
    # Primero se separa el número de la palabra pegada ("299dollars" -> "299 dollars")
    # y luego se sustituye cualquier variante, incluidas erratas como "ddollars",
    # "dollras" o "doolars" (letras duplicadas o cambiadas de sitio).
    texto = re.sub(r"(\d)(?=d+o+l+[aor]+)", r"\1 ", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\b(d+o+l+[aor]+\w*|bucks|usd)\b", "euros", texto, flags=re.IGNORECASE)
    return texto


def main(ruta_bitext: str, ruta_salida: str) -> None:
    df = pd.read_csv(ruta_bitext)

    # 1. Filtrar las intenciones del proyecto
    df = df[df["intent"].isin(INTENCIONES)]

    # 2. Eliminar duplicados exactos. Se normaliza antes (minúsculas, espacios)
    #    para detectar también "Track my order" frente a "track my order ".
    clave = df["instruction"].str.lower().str.strip().str.replace(r"\s+", " ", regex=True)
    df = df[~clave.duplicated()]

    # 3. Muestreo estratificado: el mismo número de frases por intención.
    #    random_state fija la semilla, así el muestreo es reproducible.
    df = (df.groupby("intent", group_keys=False)
            .sample(n=FRASES_POR_INTENCION, random_state=SEMILLA))

    # 4. Rellenar marcadores con valores realistas
    rng = random.Random(SEMILLA)
    df["texto"] = [rellenar(t, rng) for t in df["instruction"]]

    restos = df["texto"].str.contains(r"\{\{").sum()
    if restos:
        sys.exit(f"Quedan {restos} frases con marcadores sin sustituir: revisar el diccionario.")

    # 5. Columnas finales. El id permite enlazar cada frase con su traducción.
    salida = pd.DataFrame({
        "id": [f"bx-{i:05d}" for i in range(len(df))],
        "idioma": "en",
        "texto": df["texto"].values,
        "intencion": df["intent"].values,
        "categoria_bitext": df["category"].values,
        "flags": df["flags"].values,
        "texto_original_bitext": df["instruction"].values,
    })
    salida.to_csv(ruta_salida, index=False)
    print(f"{len(salida)} frases ({FRASES_POR_INTENCION} por intención) -> {ruta_salida}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
