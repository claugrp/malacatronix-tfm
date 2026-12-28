# Resultados

Cada modelo guarda en su carpeta:

- `metricas.json`: hiperparámetros, rejilla de validación y métricas de test (global y por idioma);
- `informe_*.txt`: precisión, *recall* y F1 por clase;
- `confusion_*.csv`: matrices de confusión.

Los modelos entrenados se guardan en `models/`, que no se sube al repositorio.
Se regeneran con el script de cada modelo.

## Conjuntos de evaluación

| Nombre | Origen | Frases | Para qué |
|---|---|---|---|
| test Bitext | `data/corpus/intenciones_test.csv` | 1.260 | intención, mismo estilo que el entrenamiento |
| test realista | `data/urgencia/urgencia_test.csv` | 152 | urgencia; e intención fuera de distribución |

## 1. TF-IDF + regresión logística (`results/tfidf/`)

`python scripts/entrenar_tfidf.py` (unos 15 s en CPU)

Representación: TF-IDF de palabras (1-2 gramas) unido a TF-IDF de n-gramas de
caracteres (de 2 a 4). Un solo modelo para los dos idiomas. C se eligió en
validación entre 1, 10 y 100.

### Intención (macro-F1 en test)

| Datos de entrenamiento | Test Bitext | Test realista |
|---|---|---|
| Solo Bitext | 0,997 | 0,545 |
| Bitext + train de urgencia (352 frases) | 0,997 | 0,700 |

- **Bitext es casi trivial para un modelo léxico** (99,7 %): sus frases salen de
  plantillas y cada intención tiene un vocabulario muy marcado.
- **El rendimiento se desploma con mensajes realistas** (54,5 %). Una de las
  causas es un **atajo** (*shortcut learning*). En Bitext, el número de pedido
  aparece en el 96 % de las frases de `cancel_order`, `change_order` y
  `track_order`, y nunca en las otras 11 intenciones. Por eso el modelo
  clasifica «Necesito la factura del pedido MX309482» como `track_order`.
- Añadir pocos mensajes realistas al entrenamiento rompe el atajo: el F1 sube
  15,5 puntos y no se pierde nada en Bitext. Los hiperparámetros se eligen con
  la validación combinada, dominada por Bitext. Con C=10 fijo, el F1 realista
  llega a 0,724.
- Algunos errores restantes vienen de intenciones genuinamente cercanas, como
  `track_refund` frente a `get_refund` o `delivery_period` frente a
  `delivery_options`. La revisión manual del etiquetado lo matizará.

### Urgencia (test realista)

| Modelo | Accuracy | Macro-F1 | *Recall* de «alta» |
|---|---|---|---|
| Regla de palabras clave («urgente», «ya», «hoy»…) | 0,461 | 0,389 | 0,48 |
| TF-IDF + regresión logística | 0,868 | 0,871 | 0,84 |

Matriz de confusión (filas: real; columnas: predicho):

| | baja | media | alta |
|---|---|---|---|
| **baja** | 44 | 2 | 0 |
| **media** | 5 | 46 | 5 |
| **alta** | 0 | 8 | 42 |

- **Nunca se confunden los extremos**: todos los errores son entre niveles vecinos.
- Los mensajes urgentes que se escapan están escritos con calma y son urgentes
  por su contenido. Un ejemplo: «El paquete del pedido MX906154 ha llegado
  abierto y vacío. ¿Qué hago?». Es la hipótesis a contrastar con los modelos
  contextuales: XLM-RoBERTa y el LLM zero-shot.
