"""Comprueba que cada documento traducido conserva la estructura y las cifras del original.

Uso:
    python scripts/verificar_traduccion.py
"""
import re
from collections import Counter
from pathlib import Path

KB = Path("data/kb")

# Correspondencia entre el nombre del documento en español y en inglés.
PAREJAS = {
    "empresa.md": "company.md",
    "envios.md": "shipping.md",
    "devoluciones.md": "returns.md",
    "garantia.md": "guarantee.md",
    "pagos.md": "payments.md",
    "pedidos.md": "orders.md",
    "reembolsos.md": "refunds.md",
    "facturacion.md": "invoicing.md",
    "faq.md": "faq.md",
    "catalogo.md": "catalogue.md",
}

# Un número es una secuencia de dígitos que puede llevar puntos o comas internos:
# "4,95", "4.95", "1.299,00", "24".
PATRON_NUMERO = re.compile(r"\d+(?:[.,]\d+)*")


def cifras(texto: str) -> Counter:
    """Devuelve las cifras del texto, normalizadas para que no importe el formato.

    En español se escribe "4,95 €" y en inglés "€4.95". Si quitamos los puntos
    y las comas, las dos quedan como "495" y se pueden comparar directamente.
    Usamos Counter (y no un conjunto) para detectar también una cifra que
    aparece dos veces en un idioma y solo una en el otro.
    """
    return Counter(re.sub(r"[.,]", "", n) for n in PATRON_NUMERO.findall(texto))


def secciones(texto: str) -> int:
    """Cuenta los encabezados de nivel 2 y 3, que son los que usará el troceado."""
    return len(re.findall(r"^#{2,3} ", texto, flags=re.MULTILINE))


def main() -> None:
    errores = 0
    for es, en in PAREJAS.items():
        texto_es = (KB / "es" / es).read_text(encoding="utf-8")
        texto_en = (KB / "en" / en).read_text(encoding="utf-8")

        problemas = []
        if secciones(texto_es) != secciones(texto_en):
            problemas.append(
                f"secciones distintas ({secciones(texto_es)} frente a {secciones(texto_en)})"
            )
        # Restar dos Counter deja solo lo que sobra en el primero.
        solo_es = cifras(texto_es) - cifras(texto_en)
        solo_en = cifras(texto_en) - cifras(texto_es)
        if solo_es:
            problemas.append(f"cifras solo en español: {dict(solo_es)}")
        if solo_en:
            problemas.append(f"cifras solo en inglés: {dict(solo_en)}")

        estado = "OK" if not problemas else "REVISAR"
        print(f"{estado:8} {es:18} <-> {en}")
        for p in problemas:
            print(f"         - {p}")
        errores += bool(problemas)

    print(f"\n{len(PAREJAS) - errores} de {len(PAREJAS)} documentos sin diferencias.")


if __name__ == "__main__":
    main()
