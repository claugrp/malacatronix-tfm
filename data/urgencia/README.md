# Corpus de urgencia

Mensajes de clientes de Malacatronix etiquetados con un nivel de urgencia
(`baja`, `media`, `alta`) y con su intención. Hay 504 mensajes originales,
escritos en español y traducidos al inglés británico: 1.008 frases en total.

## Por qué un corpus propio

El dataset de Bitext, base del corpus de intenciones, casi no tiene señal de
urgencia: solo 9 de sus 4.200 frases (0,2 %) contienen alguna pista. Sus frases
son plantillas cortas (8,8 palabras de media), mientras que estos mensajes son
más largos (unas 14 palabras) e incluyen contexto realista: números de pedido,
importes, productos del catálogo y lugares.

Los mensajes los generó Claude (Anthropic) siguiendo los criterios de abajo, y el
autor del TFM los revisó a mano. Se declara en el apartado «Uso de la IA» de la
memoria.

## Criterios de etiquetado

| Nivel | Cuándo | Ejemplos |
|---|---|---|
| alta | Hay dinero o un plazo en riesgo inmediato, o el cliente necesita una persona ya | cobro duplicado o no reconocido, posible fraude, pedido perdido o con más de 5 días laborables de retraso, último día de un plazo legal, cliente muy enfadado o que amenaza con reclamar |
| media | Hay una gestión concreta sobre un pedido en curso, sin daño inminente | cambiar la dirección de un pedido en preparación, factura con un dato erróneo, reembolso que aún está en plazo |
| baja | Consulta general, o gestión sin prisa | políticas, métodos de pago, plazos, «no corre prisa» |

Estos criterios coinciden con los casos en que la base de conocimiento
(`data/kb/*/empresa.md`) ordena pasar al cliente a un agente humano.

## Decisiones de diseño

- **La urgencia no se deduce de la intención.** Las 14 intenciones tienen mensajes
  de los tres niveles, en proporciones realistas según tres perfiles:

  | Perfil | Intenciones | baja / media / alta (por idioma) |
  |---|---|---|
  | Informativas | `check_payment_methods`, `delivery_options`, `delivery_period`, `check_refund_policy` | 16 / 12 / 8 |
  | Gestiones | `cancel_order`, `change_order`, `change_shipping_address`, `get_invoice`, `track_order`, `track_refund`, `get_refund` | 10 / 14 / 12 |
  | Problemas | `payment_issue`, `complaint`, `contact_human_agent` | 6 / 12 / 18 |

- **La urgencia no depende de palabras clave.** Hay mensajes urgentes escritos con
  calma y mensajes no urgentes con tono negativo. Solo el 52 % de los mensajes
  `alta` contienen palabras como «urgente», «ya», «hoy» o «inmediato» (o sus
  equivalentes en inglés).
- **Registro variado**: frases sin tildes ni mayúsculas, mayúsculas de enfado y
  algún taco, como en el corpus de intenciones.
- **La traducción conserva el registro** y los números. Los importes siguen el
  formato de cada idioma (`1.299 €` / `€1,299`).

## Archivos

| Archivo | Contenido |
|---|---|
| `es/<intencion>.tsv`, `en/<intencion>.tsv` | fuentes: `urgencia<TAB>texto`; la línea N de cada idioma es la misma frase |
| `urgencia.csv` | corpus completo: `id,idioma,texto,intencion,urgencia` |
| `urgencia_{train,val,test}.csv` | división 70/15/15 |

Se generan con `python scripts/preparar_urgencia.py`, que antes valida:

- que los dos idiomas tengan el mismo número de líneas;
- que cada pareja tenga la misma etiqueta;
- que cada pareja tenga los mismos números;
- que no haya textos repetidos.

## División

La unidad de división es la pareja ES/EN, que comparte `id`: una frase y su
traducción siempre van al mismo conjunto. Las parejas se dividen con
`train_test_split`, primero 70/30 y después ese 30 % en dos mitades.
La división se estratifica por intención y urgencia a la vez, con semilla 42.

| Conjunto | Frases | alta | media | baja |
|---|---|---|---|---|
| train | 704 | 242 | 252 | 210 |
| val | 152 | 48 | 56 | 48 |
| test | 152 | 50 | 56 | 46 |

## Doble uso

Además de entrenar y evaluar el detector de urgencia, el test de este corpus
sirve como **prueba de generalización del clasificador de intenciones**. Un modelo
entrenado con frases de Bitext se evalúa con mensajes de estilo distinto, más
cercanos a los de un cliente real.

## Licencia

CC BY 4.0, igual que la base de conocimiento. No deriva de Bitext, así que no
hereda la licencia CDLA-Sharing.
