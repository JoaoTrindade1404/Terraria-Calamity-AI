import chromadb
from sentence_transformers import SentenceTransformer
import json
from router import extrair_intencao, ask_ollama

print("Carregando o modelo de embeddings... (isso pode demorar uns segundos)")
modelo = SentenceTransformer("all-MiniLM-L6-v2")

print("Conectando ao banco vetorial ChromaDB...")
cliente = chromadb.PersistentClient(path="./chroma_db")
colecao = cliente.get_collection("calamity_wiki") 
print(f"Banco carregado com {colecao.count()} chunks prontos para busca!")

pergunta_user = input("Digite sua pergunta: ")

intent = extrair_intencao(pergunta_user)

print(intent)

QUERY_EXPANSION_PROMPT = """Você é um tradutor de buscas para o banco de dados da Wiki de Terraria Calamity.
Sua única função é pegar a pergunta do usuário e transformá-la em 3 a 5 palavras-chave em INGLÊS que maximizem a chance de achar os dados certos (como estatísticas, dano, drops, etc).
Não responda a pergunta. Responda APENAS com as palavras-chave separadas por espaço. Sem pontuação extra. Sem explicações.
Exemplo Pergunta: "Qual o dano da Murasama"
Exemplo Resposta: Murasama weapon damage stats table
Exemplo Pergunta: "O que usar matar a Plantera de melee"
Exemplo Resposta: Plantera melee true melee weapons armor accessories
"""

query_ingles = ask_ollama(QUERY_EXPANSION_PROMPT, pergunta_user).strip()
print(f"Query otimizada para o DB: '{query_ingles}'")

query_embedding = modelo.encode([query_ingles]).tolist()
filtro = None

if intent["intencao"] == "CLASS_SETUP":
    condicoes = [
        {"macro_stage": {"$eq": intent["macro_stage"]}},
        {"stage": {"$eq": intent["stage"]}},
        {"class": {"$eq": intent["class"]}}
    ]

    if "category" in intent:
        condicoes.append({"category": {"$eq": intent["category"]}})

    filtro = {"$and": condicoes}

elif intent["intencao"] == "ENTITY_INFO":
    filtro = None

elif intent["intencao"] == "GENERAL":
    filtro = None

print("Buscando no banco de conhecimentos...")
resultados = colecao.query(
    query_embeddings=query_embedding,
    where=filtro,
    n_results=5 
)

print("\n--- TOP 5 CHUNKS ENCONTRADOS ---")
contexto_textos = []

for i, documento in enumerate(resultados['documents'][0]):
    print(f"\n[Resultado {i+1}]")
    print(documento[:200] + "...")  
    contexto_textos.append(documento)

print("\n" + "="*50)
print("🧠 Geração Final com Llama 3.2...")

contexto_unido = "\n\n---\n\n".join(contexto_textos)

FINAL_PROMPT = f"""Você é um assistente amigável e hiper-especialista no mod Calamity do jogo Terraria.
Sua missão é responder à pergunta do usuário usando EXCLUSIVAMENTE as informações fornecidas abaixo.

DIRETRIZES:
1. Seja detalhista. Se houver informações de status (dano, knockback) ou métodos de obtenção/crafting, liste-os!
2. Formate sua resposta com markdown (use negrito para nomes de itens, bullet points para listas).
3. Se a informação completa não estiver no texto, responda com o que você sabe e avise claramente que o resto não está nos registros da Wiki.
4. NUNCA invente informações ou alucine. Se a resposta não estiver na Wiki, diga amigavelmente "Desculpe, minhas informações da Wiki não detalham isso."

== INFORMAÇÕES DA WIKI (RECUPERADAS DO BANCO) ==
{contexto_unido}
"""

resposta_final = ask_ollama(FINAL_PROMPT, pergunta_user)

print("\n🤖 RESPOSTA DA IA:")
print(resposta_final)
print("="*50 + "\n")
