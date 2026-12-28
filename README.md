# Malacatronix: asistente de atención al cliente bilingüe con clasificación de intenciones y RAG

Trabajo Fin de Máster. Chatbot multilingüe (español e inglés) para la atención al cliente de una tienda online ficticia de electrónica, **Malacatronix**. Combina:

- **Clasificación de intenciones y urgencia** entrenada sobre un corpus propio, comparando tres enfoques: TF-IDF con regresión logística, XLM-RoBERTa ajustado y un LLM sin entrenamiento específico (zero-shot).
- **Generación aumentada por recuperación (RAG)**: las respuestas se basan en la documentación de la tienda, con un LLM de pesos abiertos ejecutado en local con Ollama.
- **Evaluación**: métricas de clasificación por idioma, conjunto de preguntas de prueba con respuesta de referencia, LLM como juez y pruebas con usuarios (SUS).

> Malacatronix, sus marcas, productos, precios y políticas son ficticios.

## Estado

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Requisitos, tienda ficticia, base de conocimiento ES/EN, bibliografía | Completada |
| 2 | Corpus bilingüe de entrenamiento (intenciones y urgencia) | Completada |
| 3 | Entrenamiento y comparación de clasificadores | En curso: TF-IDF completado |
| 4 | RAG, backend (FastAPI), base de datos e interfaz web | Pendiente |
| 5 | Evaluación técnica y pruebas con usuarios | Pendiente |
| 6 | Memoria y defensa | Pendiente |

## Estructura

```
results/             Métricas de cada modelo (ver results/README.md)
data/
  catalogo/          Catálogo en CSV, fuente de verdad (un archivo por idioma)
  corpus/            Corpus de intenciones ES/EN y su división (ver data/corpus/README.md)
  kb/es/, kb/en/     Base de conocimiento para el RAG (Markdown)
  urgencia/          Corpus de urgencia ES/EN y su división (ver data/urgencia/README.md)
docs/
  bibliografia.md    Bibliografía en APA 7, organizada por apartados
  revision/          Hojas de revisión manual (traducción y urgencia)
scripts/
  generar_catalogo.py       Genera el catálogo en Markdown desde el CSV
  preparar_corpus.py        Filtra, deduplica y muestrea Bitext; rellena marcadores
  ensamblar_traduccion.py   Valida los lotes de traducción y genera el corpus en español
  dividir_corpus.py         División train/val/test estratificada y por grupos
  verificar_traduccion.py   Comprueba que ES y EN tienen las mismas secciones y cifras
  preparar_urgencia.py      Valida el corpus de urgencia y lo divide en train/val/test
  entrenar_tfidf.py         Modelo de referencia TF-IDF + regresión logística
```

## Uso de los scripts

Requieren Python 3.10 o superior. Los de catálogo y traducción usan solo la librería estándar; los del corpus usan pandas y scikit-learn. Se ejecutan desde la raíz del repositorio:

```bash
# Regenerar el catálogo después de editar un CSV
python scripts/generar_catalogo.py es data/catalogo/catalogo_es.csv data/kb/es/catalogo.md
python scripts/generar_catalogo.py en data/catalogo/catalogo_en.csv data/kb/en/catalogue.md

# Comprobar la coherencia entre idiomas después de cualquier cambio
python scripts/verificar_traduccion.py
```

## Licencias

- **Código** (`scripts/` y futuros módulos): MIT. Ver `LICENSE`.
- **Base de conocimiento, catálogo y corpus de urgencia** (`data/kb/`, `data/catalogo/`, `data/urgencia/`): contenido original del autor, bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Corpus de entrenamiento** (fase 2): derivado del [Bitext Customer Support LLM Chatbot Training Dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset), se publicará bajo la misma licencia, [CDLA-Sharing-1.0](https://cdla.dev/sharing-1-0/), con atribución a Bitext e indicando las modificaciones.

## Autor

Claudio Grondona Pérez
