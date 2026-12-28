# Corpus de intenciones de Malacatronix

## Origen y licencia

Este corpus deriva del **Bitext Customer Support LLM Chatbot Training Dataset** (© Bitext Innovations, 2024), publicado en Hugging Face bajo la licencia [CDLA-Sharing-1.0](https://cdla.dev/sharing-1-0/):
https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset

Los archivos de esta carpeta son **datos modificados** ("Enhanced Data") y se distribuyen bajo la misma licencia, CDLA-Sharing-1.0. El archivo original no se incluye en el repositorio (`data/raw/` está excluido de Git); se descarga con la URL anterior. Su huella SHA-256 es `6f81102b0100b97b8468eb04368033a23206bf1fde9d53500d5806ec1001a434`.

## Modificaciones respecto al original

1. **Filtrado** a 14 de las 27 intenciones (ver `scripts/preparar_corpus.py`).
2. **Eliminación de duplicados** exactos tras normalizar mayúsculas y espacios.
3. **Muestreo estratificado** de 300 frases por intención (semilla 42).
4. **Sustitución de marcadores** (`{{Order Number}}`, `{{Refund Amount}}`, etc.) por valores ficticios coherentes con la tienda: números de pedido con formato `MX######`, importes en euros, ciudades y zonas de envío de España. Las menciones a dólares se cambian a euros.
5. **Traducción al español** (`intenciones_es.csv`), siguiendo las pautas de abajo.
6. Se descarta la columna `response` del original: las respuestas las genera el sistema RAG a partir de la base de conocimiento.

## Archivos

| Archivo | Contenido |
|---|---|
| `intenciones_en.csv` | 4.200 frases en inglés (300 por intención) |
| `intenciones_es.csv` | Traducción al español, con el mismo `id` que la frase original |
| `intenciones_train.csv` | Entrenamiento: 5.880 frases (2.940 por idioma, 420 por intención) |
| `intenciones_val.csv` | Validación: 1.260 frases (630 por idioma, 90 por intención) |
| `intenciones_test.csv` | Test: 1.260 frases (630 por idioma, 90 por intención) |
| `traduccion/` | Lotes de traducción por intención, validados con `scripts/ensamblar_traduccion.py` |

Columnas: `id`, `idioma`, `texto`, `intencion`, `categoria_bitext`, `flags` (etiquetas de variación lingüística de Bitext) y `texto_original_bitext`.

## División en entrenamiento, validación y test

`scripts/dividir_corpus.py` divide el corpus bilingüe (8.400 frases) en 70 % / 15 % / 15 %, estratificado por intención y **por grupos**, para evitar fugas de información entre conjuntos:

- Una frase inglesa y su traducción española (mismo `id`) van siempre al mismo conjunto.
- Las frases españolas idénticas van juntas. Hay 239 repeticiones en español que no existen en inglés: frases inglesas distintas cuyo matiz se pierde al traducir (por ejemplo, *"help me check…"* y *"help me checking…"*).

Los grupos se construyen con una estructura union-find y se reparten con `StratifiedGroupKFold` de scikit-learn (20 pliegues: 14 de entrenamiento, 3 de validación y 3 de test; semilla 42). El script comprueba que ningún grupo aparece en dos conjuntos.

## Pautas de traducción al español

La traducción se hizo con un modelo de lenguaje (Claude, de Anthropic) en lotes por intención, con revisión humana de una muestra. Pautas:

- **Variedad:** español de España, tuteo por defecto.
- **Se conserva el registro** de cada frase, guiándose por sus `flags`:
  - Cortés (`P`): fórmulas de cortesía ("¿podría…?", "por favor").
  - Coloquial (`Q`): registro informal ("quiero", "porfa", "oye").
  - Ofensivo (`W`): insultos o tacos equivalentes en español, sin suavizarlos.
  - Erratas (`Z`): se introducen erratas comparables en español, no necesariamente en la misma palabra.
  - Abreviaturas (`E`): abreviaturas habituales en español ("q", "xq", "pq", "info").
  - Estilo palabra clave (`K`): se mantiene telegráfico ("estado pedido MX123456").
- **No se traducen** números de pedido, importes, nombres de persona ni ciudades.
- **Terminología coherente con la base de conocimiento:** order → pedido; refund → reembolso; invoice/bill → factura; delivery/shipping → envío/entrega; shipping address → dirección de envío; human agent → agente o persona.

El objetivo es que el corpus en español tenga la misma dificultad que el inglés, para que la comparación entre idiomas sea justa. Un traductor automático convencional tiende a corregir las erratas y a neutralizar el registro, lo que haría el español artificialmente más fácil.
