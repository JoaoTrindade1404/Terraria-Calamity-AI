import chromadb
from chromadb.utils import embedding_functions

local_ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="./chroma_data")
colecao = client.get_collection(name="terraria_local_rag", embedding_function=local_ef)

queries = ['Liste as armas recomendadas pre-yharon, considerando que sou melee', 'Melee Class Setups pre-Yharon', 'Best Melee Weapons Pre-Yharon', 'Pre-Yharon Melee Guide']

print("Buscando no Chroma...")
resultados = colecao.query(query_texts=queries, n_results=80)

docs_unicos = []
urls_vistas = set()

max_len = max(len(d) for d in resultados['documents']) if resultados['documents'] else 0
for j in range(max_len):
    for i in range(len(resultados['documents'])):
        if j < len(resultados['documents'][i]):
            texto = resultados['documents'][i][j]
            meta = resultados['metadatas'][i][j]
            identificador = (meta['title'], meta['section'])
            if identificador not in urls_vistas:
                urls_vistas.add(identificador)
                docs_unicos.append(texto)

contexto_limpo = '\n\n--- PRÓXIMA REFERÊNCIA ---\n\n'.join(docs_unicos[:80])

with open("debug_context.txt", "w", encoding="utf-8") as f:
    f.write(contexto_limpo)

print(f"Salvo {len(docs_unicos[:80])} chunks em debug_context.txt. Contém 'Ark of the Cosmos'? {'Ark of the Cosmos' in contexto_limpo}")
print(f"Contém 'Murasama'? {'Murasama' in contexto_limpo}")
print(f"Contém 'Pre-Yharon'? {'Pre-Yharon' in contexto_limpo}")
