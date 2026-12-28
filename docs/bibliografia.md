# Bibliografía del TFM (APA 7)

Organizada según los apartados del marco teórico de la guía del TFM. Cada referencia indica para qué sirve. Antes de pasarla a la memoria, comprobar el DOI o la URL de cada una.

## 1.1 Chatbots y su papel en el comercio electrónico

- Adam, M., Wessel, M., & Benlian, A. (2021). AI-based chatbots in customer service and their effects on user compliance. *Electronic Markets, 31*(2), 427–445. https://doi.org/10.1007/s12525-020-00414-7
  → Evidencia empírica de que los chatbots de atención al cliente suelen no cumplir las expectativas, y de qué factores influyen. Útil para justificar el problema.
- Adamopoulou, E., & Moussiades, L. (2020). Chatbots: History, technology, and applications. *Machine Learning with Applications, 2*, 100006. https://doi.org/10.1016/j.mlwa.2020.100006
  → Panorama histórico y tipología de chatbots. Base del apartado introductorio.
- Følstad, A., & Brandtzaeg, P. B. (2017). Chatbots and the new world of HCI. *Interactions, 24*(4), 38–42. https://doi.org/10.1145/3085558
  → La conversación como interfaz: por qué el diseño del chatbot es un problema de experiencia de usuario.

## 1.2.1 Procesamiento del lenguaje natural

- Jurafsky, D., & Martin, J. H. (2025). *Speech and language processing* (3.ª ed., borrador). https://web.stanford.edu/~jurafsky/slp3/
  → Manual de referencia: tokenización, clasificación de texto, sistemas de diálogo. Comprobar la fecha de la versión consultada.
- Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems, 30*, 5998–6008.
  → Arquitectura Transformer, base de todos los modelos usados.

## 1.2.2 Aprendizaje automático y profundo en chatbots: clasificación de intenciones

- Casanueva, I., Temčinas, T., Gerz, D., Henderson, M., & Vulić, I. (2020). Efficient intent detection with dual sentence encoders. En *Proceedings of the 2nd Workshop on Natural Language Processing for Conversational AI* (pp. 38–45). Association for Computational Linguistics. https://doi.org/10.18653/v1/2020.nlp4convai-1.5
  → Detección de intenciones con pocos datos (dataset BANKING77). Justifica comparar clasificadores ligeros con modelos grandes.
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. En *Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics* (pp. 4171–4186). https://doi.org/10.18653/v1/N19-1423
  → Modelos preentrenados con ajuste fino para clasificación.
- Larson, S., Mahendran, A., Peper, J. J., Clarke, C., Lee, A., Hill, P., Kummerfeld, J. K., Leach, K., Laurenzano, M. A., Tang, L., & Mars, J. (2019). An evaluation dataset for intent classification and out-of-scope prediction. En *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing* (pp. 1311–1316). https://doi.org/10.18653/v1/D19-1131
  → Dataset CLINC150 y el problema de las consultas fuera de dominio. Útil en limitaciones y trabajo futuro.
- Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., et al. (2020). Language models are few-shot learners. *Advances in Neural Information Processing Systems, 33*, 1877–1901.
  → Fundamenta la clasificación zero-shot con LLM, el tercer enfoque comparado.

## 1.3 Chatbots multilingües

- Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzmán, F., Grave, E., Ott, M., Zettlemoyer, L., & Stoyanov, V. (2020). Unsupervised cross-lingual representation learning at scale. En *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics* (pp. 8440–8451). https://doi.org/10.18653/v1/2020.acl-main.747
  → XLM-RoBERTa, el transformer multilingüe que ajustaremos.
- Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. En *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing* (pp. 3982–3992). https://doi.org/10.18653/v1/D19-1410
  → Embeddings de frases para la búsqueda semántica del RAG.
- Chen, J., Xiao, S., Zhang, P., Luo, K., Lian, D., & Liu, Z. (2024). *BGE M3-Embedding: Multi-lingual, multi-functionality, multi-granularity text embeddings through self-knowledge distillation*. arXiv. https://doi.org/10.48550/arXiv.2402.03216
  → Modelo de embeddings multilingüe candidato (bge-m3). Citar solo si es el que finalmente usamos.

## Generación aumentada por recuperación (RAG) y alucinaciones

- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems, 33*, 9459–9474.
  → Artículo que define el RAG. Imprescindible.
- Karpukhin, V., Oğuz, B., Min, S., Lewis, P., Wu, L., Edunov, S., Chen, D., & Yih, W. (2020). Dense passage retrieval for open-domain question answering. En *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing* (pp. 6769–6781). https://doi.org/10.18653/v1/2020.emnlp-main.550
  → Recuperación densa con embeddings, el componente de búsqueda del RAG.
- Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., Dai, Y., Sun, J., Wang, M., & Wang, H. (2023). *Retrieval-augmented generation for large language models: A survey*. arXiv. https://doi.org/10.48550/arXiv.2312.10997
  → Revisión del estado del arte del RAG: troceado, recuperación, evaluación.
- Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A., & Fung, P. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys, 55*(12), Artículo 248. https://doi.org/10.1145/3571730
  → Definición y tipos de alucinación. Fundamenta la hipótesis de que el RAG las reduce.

## Evaluación

- Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *RAGAS: Automated evaluation of retrieval augmented generation*. arXiv. https://doi.org/10.48550/arXiv.2309.15217
  → Métricas de fidelidad y relevancia para el RAG.
- Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *Advances in Neural Information Processing Systems, 36*.
  → Validez y sesgos del LLM como juez, incluido el sesgo de autopreferencia. Justifica usar un juez distinto y más grande que el generador.
- Brooke, J. (1996). SUS: A "quick and dirty" usability scale. En P. W. Jordan, B. Thomas, B. A. Weerdmeester y I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.
  → Cuestionario SUS de las pruebas con usuarios.
- Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. *International Journal of Human-Computer Interaction, 24*(6), 574–594. https://doi.org/10.1080/10447310802205776
  → Cómo interpretar las puntuaciones SUS.

## Marco normativo

- Real Decreto Legislativo 1/2007, de 16 de noviembre, por el que se aprueba el texto refundido de la Ley General para la Defensa de los Consumidores y Usuarios y otras leyes complementarias. *Boletín Oficial del Estado*, 287, de 30 de noviembre de 2007.
  → Desistimiento y garantía en las políticas de la tienda ficticia.
- Reglamento (UE) 2016/679 del Parlamento Europeo y del Consejo, de 27 de abril de 2016, relativo a la protección de las personas físicas en lo que respecta al tratamiento de datos personales y a la libre circulación de estos datos (Reglamento general de protección de datos). *Diario Oficial de la Unión Europea*, L 119, de 4 de mayo de 2016.
  → Almacenamiento de las conversaciones y pruebas con usuarios.
- Reglamento (UE) 2024/1689 del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen normas armonizadas en materia de inteligencia artificial. *Diario Oficial de la Unión Europea*, L, de 12 de julio de 2024.
  → Obligación de transparencia de los chatbots (art. 50). Verificar la fecha de aplicación vigente al redactar.

## Datos y herramientas

- Bitext. (2024). *Bitext customer support LLM chatbot training dataset* [Conjunto de datos]. Hugging Face. https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset
  → Corpus de partida (licencia CDLA-Sharing-1.0).
- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
  → Clasificador base (TF-IDF y regresión logística).
- Wolf, T., Debut, L., Sanh, V., Chaumond, J., Delangue, C., Moi, A., Cistac, P., Rault, T., Louf, R., Funtowicz, M., Davison, J., Shleifer, S., von Platen, P., Ma, C., Jernite, Y., Plu, J., Xu, C., Le Scao, T., Gugger, S., Drame, M., Lhoest, Q., & Rush, A. M. (2020). Transformers: State-of-the-art natural language processing. En *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: System Demonstrations* (pp. 38–45). https://doi.org/10.18653/v1/2020.emnlp-demos.6
  → Librería del ajuste fino de XLM-RoBERTa.

## Pendientes de añadir cuando se decidan

- Informe técnico del LLM generador y del LLM juez que se elijan (por ejemplo, la familia Qwen).
- Referencia de ChromaDB y de Ollama (documentación oficial, como fuentes web).
