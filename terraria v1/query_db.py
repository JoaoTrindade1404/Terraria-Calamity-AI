import sys

import chromadb
from chromadb.utils import embedding_functions

local_ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="./chroma_data")
colecao = client.get_collection(name="terraria_local_rag", embedding_function=local_ef)
PERGUNTA = sys.argv[1] if len(sys.argv) > 1 else "How to craft the Terra Blade?"
print(f"\nBuscando as 100 partes da Wiki que mais se parecem com: '{PERGUNTA}'\n")
resultados = colecao.query(query_texts=[PERGUNTA], n_results=100)
print("\n--- RESULTADOS ACHADOS ---")
for i in range(len(resultados["documents"][0])):
    metadados = resultados["metadatas"][0][i]
    print(f"[{i + 1}] ARQUIVO: {metadados['title']} (Seção: {metadados['section']})")
