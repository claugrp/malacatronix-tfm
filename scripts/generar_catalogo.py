"""Genera el catálogo en Markdown (para el RAG) a partir del CSV del catálogo.

Uso:
    python scripts/generar_catalogo.py es data/catalogo/catalogo_es.csv data/kb/es/catalogo.md
    python scripts/generar_catalogo.py en data/catalogo/catalogo_en.csv data/kb/en/catalogue.md
"""
import csv
import sys
from collections import defaultdict

# --- 1. Todo el texto fijo, por idioma --------------------------------------
# El CSV guarda códigos neutros en las columnas que el programa interpreta
# (estado, stock, voluminoso). Aquí se decide cómo se muestran en cada idioma.
TEXTOS = {
    "es": {
        "titulo": "# Catálogo de productos de Malacatronix",
        "intro": (
            "Precios con IVA incluido para envíos a la península y Baleares. "
            "Para Canarias, Ceuta y Melilla, los precios se muestran sin IVA al "
            "elegir la dirección de entrega. Todas las marcas y productos son ficticios."
        ),
        "campos": {
            "sku": "Referencia", "categoria": "Categoría", "marca": "Marca",
            "precio": "Precio", "estado": "Estado", "stock": "Disponibilidad",
            "garantia": "Garantía",
        },
        "iva": "(IVA incluido)",
        "estado": {"nuevo": "Nuevo", "reacondicionado": "Reacondicionado",
                   "digital": "Producto digital"},
        "stock": {"en_stock": "En stock", "pocas_unidades": "Pocas unidades",
                  "sin_stock": "Sin stock"},
        "garantia": {
            "nuevo": "3 años (garantía legal)",
            "reacondicionado": "18 meses",
            "digital": "Sin garantía de producto; el código no se puede devolver una vez canjeado",
        },
        "voluminoso": (
            "- Envío: producto voluminoso, con transportista especializado "
            "(3 a 6 días laborables en la península). Entrega dentro del "
            "domicilio opcional por 19,95 €."
        ),
        "sin_stock": (
            "- Este producto no está disponible ahora. Puedes pulsar \"Avísame\" "
            "en su ficha para recibir un correo cuando vuelva a estar en stock."
        ),
        "financiacion": "- Se puede pagar con financiación (pedidos desde 150 €).",
        "especificaciones": "Especificaciones:",
        "categoria_comentario": "Categoría",
    },
    "en": {
        "titulo": "# Malacatronix product catalogue",
        "intro": (
            "Prices include VAT for deliveries to mainland Spain and the Balearic "
            "Islands. For the Canary Islands, Ceuta and Melilla, prices are shown "
            "without VAT when you choose the delivery address. All brands and "
            "products are fictitious."
        ),
        "campos": {
            "sku": "Reference", "categoria": "Category", "marca": "Brand",
            "precio": "Price", "estado": "Condition", "stock": "Availability",
            "garantia": "Guarantee",
        },
        "iva": "(VAT included)",
        "estado": {"nuevo": "New", "reacondicionado": "Refurbished",
                   "digital": "Digital product"},
        "stock": {"en_stock": "In stock", "pocas_unidades": "Few units left",
                  "sin_stock": "Out of stock"},
        "garantia": {
            "nuevo": "3 years (legal guarantee)",
            "reacondicionado": "18 months",
            "digital": "No product guarantee; the code cannot be returned once redeemed",
        },
        "voluminoso": (
            "- Delivery: bulky product, delivered by a specialist carrier "
            "(3 to 6 working days on the mainland). Optional delivery inside "
            "your home for €19.95."
        ),
        "sin_stock": (
            "- This product is not available at the moment. You can click "
            "\"Notify me\" on its page to receive an email when it is back in stock."
        ),
        "financiacion": "- Financing available (orders from €150).",
        "especificaciones": "Specifications:",
        "categoria_comentario": "Category",
    },
}


def formatear_precio(valor: str, idioma: str) -> str:
    """'1299.00' -> '1.299,00 €' en español y '€1,299.00' en inglés."""
    texto = f"{float(valor):,.2f}"  # formato inglés: '1,299.00'
    if idioma == "en":
        return f"€{texto}"
    # En español se intercambian los separadores usando un comodín temporal,
    # porque reemplazarlos directamente desharía el primer cambio.
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{texto} €"


def ficha_producto(p: dict, t: dict, idioma: str) -> str:
    """Construye la sección Markdown de un producto.

    Cada ficha repite la categoría, la garantía y las condiciones de envío,
    aunque sea redundante: el RAG recupera las secciones por separado y cada
    una tiene que entenderse sin el resto del documento.
    """
    c = t["campos"]
    lineas = [
        f"## {p['nombre']}",
        "",
        p["descripcion"],
        "",
        f"- {c['sku']}: {p['sku']}",
        f"- {c['categoria']}: {p['categoria']}",
        f"- {c['marca']}: {p['marca']}",
        f"- {c['precio']}: {formatear_precio(p['precio_eur'], idioma)} {t['iva']}",
        f"- {c['estado']}: {t['estado'][p['estado']]}",
        f"- {c['stock']}: {t['stock'][p['stock']]}",
        f"- {c['garantia']}: {t['garantia'][p['estado']]}",
    ]
    # Avisos condicionales: comparan con códigos, nunca con texto traducido.
    if p["voluminoso"] == "si":
        lineas.append(t["voluminoso"])
    if p["stock"] == "sin_stock":
        lineas.append(t["sin_stock"])
    if float(p["precio_eur"]) >= 150 and p["estado"] != "digital":
        lineas.append(t["financiacion"])

    # Las especificaciones vienen separadas por '|' en el CSV.
    lineas += ["", t["especificaciones"], ""]
    lineas += [f"- {e.strip()}" for e in p["especificaciones"].split("|")]
    return "\n".join(lineas)


def main(idioma: str, ruta_csv: str, ruta_md: str) -> None:
    if idioma not in TEXTOS:
        sys.exit(f"Idioma no válido: {idioma}. Usa uno de: {', '.join(TEXTOS)}")
    t = TEXTOS[idioma]

    # --- 2. Leer el CSV y agrupar los productos por categoría ------------------
    # defaultdict(list) crea automáticamente una lista vacía para cada
    # categoría nueva, así no hay que comprobar si la clave ya existe.
    por_categoria = defaultdict(list)
    with open(ruta_csv, encoding="utf-8") as f:
        for producto in csv.DictReader(f):
            por_categoria[producto["categoria"]].append(producto)

    # --- 3. Componer el documento -----------------------------------------------
    # Las categorías van como comentarios HTML y no como encabezados, para que
    # el troceado por secciones no cree fragmentos vacíos.
    partes = [t["titulo"], "", t["intro"]]
    for categoria, productos in por_categoria.items():
        partes += ["", f"<!-- {t['categoria_comentario']}: {categoria} -->"]
        for p in productos:
            partes += ["", ficha_producto(p, t, idioma)]

    with open(ruta_md, "w", encoding="utf-8") as f:
        f.write("\n".join(partes) + "\n")

    total = sum(len(v) for v in por_categoria.values())
    print(f"Generado {ruta_md}: {total} productos en {len(por_categoria)} categorías")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
