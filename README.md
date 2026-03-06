# Terraria Calamity RAG (Reformed V2) 🐉

Um sistema especialista de IA baseado em RAG (Retrieval-Augmented Generation) focado inteiramente no mod **Calamity** do jogo Terraria.

Este projeto é uma **reconstrução arquitetural (V2)** construída do zero. O objetivo principal deste V2 é focar 100% na qualidade dos dados (Engenharia de Dados), resolvendo o grande problema da "V1": _embeddar cegamente HTML/texto da Wiki destrói o contexto de tabelas e resulta em alucinações severas do LLM_.

---

## 🏗️ Arquitetura e Fases do Projeto

O projeto adota uma arquitetura modular dividida em etapas claras de ingestão de dados e orquestração de IA.

### Fase 1 & 2: Ingestão de Dados e Chunking Semântico (Concluídas)

Para que o RAG seja preciso com jargões de jogos ("Pre-Yharon", "Class Setups", itens específicos), o dado precisava ser perfeito antes de ser vetorizado.

- **`scraper.py` (Scraping Perfeito):** Web scraper resiliente em Python com `requests` e `BeautifulSoup`. Descarta lixo visual da Wiki e reconstrói tabelas HTML complexas em Strings com contexto semântico injetado. Suporta paginação e salva os resultados iniciais em arquivos `.txt`.
- **`chunker.py` (Chunking com Estado):** Diferente de splitters genéricos de langchain baseados em contagem de caracteres, este script realiza a quebra de contexto baseada em _cabeçalhos visuais_ (ex: `[Melee]`, `[Weapons]`). Exporta um arquivo auditável intermediário chamado `chunks.json` contendo **metadados ricos** (`title`, `macro_stage`, `stage`, `class`, `category`) mapeados para cada bloco linguístico.

### Fase 3: "The Brain" — Vetorização e Roteamento (Em andamento)

Desacoplamento de responsabilidades usando ferramentas nativas, locais e rápidas, liberando o modelo LLM principal de sobrecargas matemáticas.

- **`db_builder.py` (Persistência no BD Vetorial):**
  Script rodado uma única vez (Rebuild) para ingerir os milhares de chunks do `chunks.json`.
  - **Banco de Dados:** ChromaDB (`PersistentClient` local).
  - **Hospedagem Matemática:** Utiliza `sentence-transformers` (`all-MiniLM-L6-v2`) operando offline via paralelismo em batch. Modelos pequenos focados em gerar embeddings garantem velocidade e precisão de similaridade _cosine_.
  - **Estratégia:** Inserção em lotes de 5000 registros para otimizar alocação de memória e contornar limites transacionais.

- **`router.py` (O Roteador Semântico):**
  Um extrator de intenções alimentado por um System Prompt Few-Shot rodando num modelo veloz local (`llama3.2` via **Ollama**). Ao invés de jogar a pergunta nua no VectorDB, o roteador analisa a _string crua_ e extrai JSONs perfeitos baseados em 3 intenções claras:
  1. `CLASS_SETUP:` Extrai progressão e classes requeridas. (ex: "O que usar de arma no Pre-Boss de Melee?")
  2. `ENTITY_INFO:` Para dúvidas de drops, recipes ou mecânicas de itens/bosses singulares. (ex: "Como invocar o Yharon?")
  3. `GENERAL:` Dúvidas de Lore ou mecânicas amplas.

- **`main_rag.py` (O Orquestrador) _[A FAZER]_:**
  Ponto de entrada do Backend/API final. Irá amarrar tudo:
  1. Utiliza o `router.py` para descobrir a intenção.
  2. Executa Query Expansion (ampliando vocabulário para facilitar match matemático).
  3. Interpola as entidades do JSON em filtros Hardcoded (`$and`, `$contains`) de Metadados no ChromaDB, podando lixo contextual.
  4. Injera os Top-K resultados em um Super Prompt Final na LLM (Ollama) enviando para o front-end reposta em formato humano.

---

## 🛠️ Stack Tecnológica

- **Python** (Linguagem Principal e scripts Backend)
- **BeautifulSoup4** (Extração DOM DOM da Wiki)
- **ChromaDB** (Banco de Dados Vetorial Nativo)
- **Sentence-Transformers (HuggingFace)** (Embeddings Locais)
- **Ollama (`llama3.2`)** (Inferencia LLM 100% Local via REST API)
- **Regex e Hashing (`hashlib_md5`)** (Sanitização e Controle de Indexação ID)

---

## 💡 A Maior Lição

Como diz o título, uma lição aprendida desde a V1:

> _"RAG não é sobre o quão inteligente o LLM é, mas sim sobre o quão perfeita é a sua Engenharia de Dados."_
