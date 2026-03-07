import chromadb
import json
from sentence_transformers import SentenceTransformer

with open("chunks.json", "r", encoding="utf-8") as arquivo:
    dados = json.load(arquivo)


cliente = chromadb.PersistentClient(path="./chroma_db")


try:
    cliente.delete_collection("calamity_wiki")
except chromadb.errors.NotFoundError:
    pass

colecao = cliente.create_collection("calamity_wiki", metadata={"hnsw:space": "cosine"})

modelo = SentenceTransformer("all-MiniLM-L6-v2")

documents = []
embeddings = []
metadatas = []
ids = []

for i, chunk in enumerate(dados):
    metadata = chunk["metadata"]
    titulo = metadata.get("title", "")
    
    content_raw = chunk["page_content"]
    content_enriquecido = f"Title: {titulo}\n\n{content_raw}"
    
    documents.append(content_enriquecido)
    metadata = chunk["metadata"]
    metadatas.append(metadata)
    ids.append(str(i))

embeddings = modelo.encode(documents)

BATCH_SIZE = 5000
total = len(documents)

for inicio in range(0, total, BATCH_SIZE):
    fim = inicio + BATCH_SIZE
    colecao.add(
        documents=documents[inicio:fim],
        embeddings=embeddings[inicio:fim],
        metadatas=metadatas[inicio:fim],
        ids=ids[inicio:fim]
    )
    print(f"Inserido batch {inicio} até {min(fim, total)} de {total}")

print("Operação Finalizada")
