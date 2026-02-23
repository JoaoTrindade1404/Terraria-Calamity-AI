import os
import time
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

from chunker import processar_arquivo

local_ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="./chroma_data")
colecao = client.get_or_create_collection(
    name="terraria_local_rag", embedding_function=local_ef
)
print("✅ Banco de dados conectado!")
path_calamity = Path("conhecimento/calamity")
arquivos = list(path_calamity.glob("Guide_*.txt"))
documentos_texto = []
metadados_json = []
ids_unicos = []
for arquivo in arquivos:
    if not arquivo.exists():
        continue
    all_archive_chunks = processar_arquivo(arquivo, "calamity")
    if all_archive_chunks:
        for i, chunk in enumerate(all_archive_chunks):
            documentos_texto.append(chunk["texto"])
            metadados_json.append(
                {
                    "source": chunk["source"],
                    "title": chunk["page_title"],
                    "section": chunk["secao"],
                }
            )
            ids_unicos.append(
                f"{chunk['source']}_{chunk['page_title']}_{chunk['secao']}_{i}"
            )
if documentos_texto:
    total_chunks = len(documentos_texto)
    print(f"Iniciando UPSERT de {total_chunks} chunks de guias...")
    colecao.upsert(documents=documentos_texto, metadatas=metadados_json, ids=ids_unicos)
    print(f"Sucesso! {total_chunks} chunks de guias de classe atualizados no ChromaDB!")
