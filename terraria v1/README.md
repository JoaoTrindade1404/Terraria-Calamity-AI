# ⚔️ Terraria Calamity Mod AI Assistant

<div align="center">
  <img src="https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow?style=for-the-badge" alt="Status: Em Desenvolvimento">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/AI-Google%20Gemini-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini">
  <img src="https://img.shields.io/badge/Database-ChromaDB-FD6F22?style=for-the-badge" alt="ChromaDB">
</div>

<br />

> 🤖 Um assistente virtual inteligente capaz de responder perguntas complexas sobre o **Calamity Mod** do Terraria, utilizando **RAG (Retrieval-Augmented Generation)** para fornecer respostas precisas e atualizadas baseadas na Wiki oficial.

---

## 📋 Sobre o Projeto

Este projeto nasceu da necessidade de consultar informações específicas sobre bosses, itens e estratégias do *Calamity Mod* sem precisar navegar por dezenas de abas na Wiki.

O sistema utiliza técnicas de **Web Scraping** para extrair dados, converte essas informações em **Embeddings** e as armazena em um banco de dados vetorial (**ChromaDB**). Quando o usuário faz uma pergunta, a IA busca o contexto relevante e gera uma resposta precisa utilizando a API do **Google Gemini**.

⚠️ **Nota:** Este projeto está atualmente em **construção**. A lógica de ingestão de dados e scraping está funcional, mas o pipeline de RAG e a precisão das respostas estão sendo refinados.

## 🛠️ Arquitetura e Tecnologias

O projeto está estruturado nos seguintes pilares:

* **Linguagem:** Python.
* **LLM (Large Language Model):** Google Gemini 1.5 Flash via API.
* **Banco de Dados Vetorial:** ChromaDB (Persistência local em SQLite).
* **Pipeline de Dados:**
    1.  **Scraping:** Scripts para baixar informações da Wiki e salvar em arquivos de texto (`conhecimento/`).
    2.  **Embedding:** Transformação do texto em vetores numéricos.
    3.  **Retrieval:** Busca semântica para encontrar o trecho mais relevante para a pergunta do usuário.

## 📂 Estrutura do Projeto

```bash
terraria-ai-assistant/
├── conhecimento/       # Base de conhecimento (txt) extraída da Wiki (Ex: Moon Lord, Murasama)
├── meu_db_teste/       # Banco de dados vetorial (ChromaDB)
├── download.py         # Script de Web Scraping e coleta de dados
├── main.py             # Ponto de entrada principal da aplicação
├── list-models.py      # Utilitário para verificar modelos disponíveis na API Gemini
└── .env                # Variáveis de ambiente (API Keys)
