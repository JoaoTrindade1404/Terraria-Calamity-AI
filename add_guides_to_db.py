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
print(f"📂 Encontrados {len(arquivos)} arquivos de Guide para processar.")

documentos_texto = []
metadados_json = []
ids_unicos = []

for arquivo in arquivos:
    if not arquivo.exists():
        continue
    all_archive_chunks = processar_arquivo(arquivo, "calamity")
    if all_archive_chunks:
        print(f"  📄 {arquivo.name}: {len(all_archive_chunks)} chunks gerados")
        for i, chunk in enumerate(all_archive_chunks):
            documentos_texto.append(chunk["texto"])
            metadados_json.append(
                {
                    "source": chunk["source"],
                    "title": chunk["page_title"],
                    "section": chunk["secao"],
                    "progression_stage": chunk.get("progression_stage", ""),
                    "class": chunk.get("class", ""),
                    "category": chunk.get("category", ""),
                }
            )
            ids_unicos.append(
                f"{chunk['source']}_{chunk['page_title']}_{chunk['secao']}_{i}"
            )

if documentos_texto:
    total_chunks = len(documentos_texto)
    print(f"\n🚀 Iniciando UPSERT de {total_chunks} chunks de guias no ChromaDB...")

    TAMANHO_LOTE = 200
    for i in range(0, total_chunks, TAMANHO_LOTE):
        lote_docs = documentos_texto[i : i + TAMANHO_LOTE]
        lote_metadatas = metadados_json[i : i + TAMANHO_LOTE]
        lote_ids = ids_unicos[i : i + TAMANHO_LOTE]
        colecao.upsert(
            documents=lote_docs,
            metadatas=lote_metadatas,
            ids=lote_ids,
        )
        print(f"  ✅ Salvos {min(i + TAMANHO_LOTE, total_chunks)}/{total_chunks}...")
        time.sleep(0.5)

    print(f"\n🎉 Sucesso! {total_chunks} chunks de guias atualizados no ChromaDB!")
    print("💡 Metadados 'progression_stage', 'class' e 'category' agora disponíveis.")
else:
    print("⚠️  Nenhum chunk gerado. Verifique se os arquivos Guide_*.txt existem.")
