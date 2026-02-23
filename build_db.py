import os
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
arquivos = list(path_calamity.glob("*.txt"))
documentos_texto = []
metadados_json = []
ids_unicos = []
print(f"Lendo e chunkando {len(arquivos)} arquivos...")
for arquivo in arquivos:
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
import time

TAMANHO_LOTE = 100
if documentos_texto:
    total_chunks = len(documentos_texto)
    print(f"Iniciando gravação de {total_chunks} chunks no banco de dados...")
    for i in range(0, total_chunks, TAMANHO_LOTE):
        lote_docs = documentos_texto[i : i + TAMANHO_LOTE]
        lote_metadatas = metadados_json[i : i + TAMANHO_LOTE]
        lote_ids = ids_unicos[i : i + TAMANHO_LOTE]
        colecao.add(documents=lote_docs, metadatas=lote_metadatas, ids=lote_ids)
        print(f"Salvos {min(i + TAMANHO_LOTE, total_chunks)} de {total_chunks}...")
        time.sleep(2)
    print(
        f"Sucesso OBJETIVO CONCLUIDO! {total_chunks} chunks totalmente salvos no ChromaDB!"
    )
