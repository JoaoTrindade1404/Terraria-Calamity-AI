import json
import os
import re
import time

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
client_genai = genai.Client(api_key=api_key)
print("🔌 Conectando ao Banco de Dados de Conhecimento (ChromaDB)...")
local_ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="./chroma_data")
colecao = client.get_collection(name="terraria_local_rag", embedding_function=local_ef)
print("✅ Banco conectado! Modo Chatbot ativado.\n")
print("=" * 60)
print("🤖 IA Especialista em Terraria & Calamity Mod")
print("Digite 'sair' a qualquer momento para encerrar.")
print("=" * 60)

CATEGORIAS_VALIDAS = ["Weapons", "Armor", "Accessories", "Wings"]

CLASSES_VALIDAS = ["Melee", "Ranged", "Magic", "Summon", "Rogue"]

STAGES_VALIDOS = [
    "Pre-Boss",
    "Pre-Eater of Worlds/Brain of Cthulhu",
    "Pre-Skeletron",
    "Pre-Wall of Flesh",
    "Pre-Mechanical Bosses",
    "Post-Mechanical Boss 1",
    "Post-Mechanical Boss 2",
    "Pre-Plantera",
    "Pre-Golem",
    "Post-Golem",
    "Pre-Lunar Events",
    "Pre-Moon Lord",
    "Pre-Providence",
    "Pre-Polterghast",
    "Pre-Devourer of Gods",
    "Pre-Yharon",
    "Pre-Exo Mechs/Supreme Witch, Calamitas",
    "Endgame",
]


def chamar_gemini(prompt: str, tentativas: int = 3) -> str:
    for tentativa in range(tentativas):
        try:
            response = client_genai.models.generate_content(
                model="gemini-2.5-flash", contents=prompt
            )
            return response.text
        except Exception as e:
            if "429" in str(e) and tentativa < tentativas - 1:
                print("⚠️ Limite da API atingido. Pausando 15s...")
                time.sleep(15)
            else:
                raise e


def classificar_intent(pergunta: str):
    system_prompt = f"""Você vai receber uma pergunta sobre Terraria Calamity.
    Se a pergunta do usuario for sobre recomendação de build ou setup para alguma classe (como acessórios, armas, armadura, asas),
    voce deve responder com um JSON no formato de exemplo {{"intent": "CLASS_SETUP", "stage": "Pre-Yharon", "class": "Magic",
    "category": "Accessories"}}, se o usuario deixar de citar qualquer um dos campos, voce deve deixa-lo como null.
    Agora, se for uma pergunta mais geral como pergunta de receita, drop, características, etc.
    voce deve responder com um JSON no formato de exemplo {{"intent": "GENERAL", "stage": null, "class": null, "category": null}} os campos PODEM OU NÃO
    serem null, você deve preencher conforme a pergunta do usuário, caso ele cite o stage, preencha,
    se citou classe, preencha, se citou category, preencha, se não apenas deixe None.
    Os valores válidos para category são APENAS: {', '.join(CATEGORIAS_VALIDAS)}.
    Os valores válidos para class são APENAS: {', '.join(CLASSES_VALIDAS)}.
    Os valores válidos para stage são APENAS: {', '.join(STAGES_VALIDOS)}.
    Use os valores EXATAMENTE como listados acima.
    Exemplos de tradução: 'asa' ou 'asas' → Wings, 'armadura' → Armor, 'acessório' ou 'acessórios' → Accessories
    Responda APENAS com o JSON, sem texto adicional.
    """

    prompt_usuario = f"Pergunta do usuário: {pergunta}"

    resposta_final = chamar_gemini(f"{system_prompt}\n\n{prompt_usuario}")

    json_response = re.search(r'\{.*\}', resposta_final, re.DOTALL)

    if json_response:
        return json.loads(json_response.group(0))

    return {"intent": "GENERAL", "stage": None, "class": None, "category": None}


def buscar_contexto(queries: list[str], intent: dict) -> tuple[str, list[dict]]:
    if intent["intent"] == "CLASS_SETUP":
        print(f"🎯 Intent detectado: Stage='{intent['stage']}' | Classe='{intent['class']}'")
        print("🔒 Usando busca DETERMINÍSTICA por metadados...")
        condition = []

        if intent["stage"]:
            condition.append({"progression_stage": {"$eq": intent["stage"]}})

        if intent["class"]:
            condition.append({"class": {"$eq": intent["class"]}})

        if intent["category"]:
            condition.append({"category": {"$eq": intent["category"]}})

        if len(condition) == 1:
            where_filter = condition[0]
        elif len(condition) == 0:
            where_filter = None
        else:
            where_filter = {"$and": condition}

        if where_filter is not None:
            try:
                resultados = colecao.query(
                    query_texts=queries,
                    n_results=30,
                    where=where_filter,
                )
            except Exception as e:
                print(f"⚠️  Filtro where falhou ({e}). Usando busca semântica como fallback.")
                resultados = colecao.query(query_texts=queries, n_results=15)
        else:
            resultados = colecao.query(query_texts=queries, n_results=15)
    elif intent["intent"] == "GENERAL" and any([intent["stage"], intent["class"], intent["category"]]):
        resultados_semantico = colecao.query(query_texts=queries, n_results=10)
        resultados_guide = colecao.query(
            query_texts=queries,
            n_results=5,
            where={"secao": {"$eq": "Class Setups"}}
        )
        resultados = {
            "documents": resultados_semantico["documents"] + resultados_guide["documents"],
            "metadatas": resultados_semantico["metadatas"] + resultados_guide["metadatas"]
        }
    else:
        print("🔍 Usando busca SEMÂNTICA normal...")
        resultados = colecao.query(query_texts=queries, n_results=15)

    docs_unicos = []
    metas_unicos = []
    vistos = set()
    max_len = (
        max(len(d) for d in resultados["documents"]) if resultados["documents"] else 0
    )
    for j in range(max_len):
        for i in range(len(resultados["documents"])):
            if j < len(resultados["documents"][i]):
                texto = resultados["documents"][i][j]
                meta = resultados["metadatas"][i][j]
                identificador = (meta["title"], meta.get("section", ""), texto[:80])
                if identificador not in vistos:
                    vistos.add(identificador)
                    docs_unicos.append(texto)
                    metas_unicos.append(meta)

    contexto_limpo = "\n\n--- PRÓXIMA REFERÊNCIA ---\n\n".join(docs_unicos[:60])
    return contexto_limpo, metas_unicos


while True:
    pergunta_do_usuario = input("\n👉 Você: ")
    if pergunta_do_usuario.lower() in ["sair", "exit", "quit"]:
        print("Até a próxima aventura!")
        break
    if not pergunta_do_usuario.strip():
        continue

    intent = classificar_intent(pergunta_do_usuario)

    print("🌍 Traduzindo a sua pergunta para o idioma do jogo...")
    try:
        prompt_traducao = f"""
Gere 2 a 3 variações curtas de busca em inglês para a pergunta do usuário, otimizadas para pesquisar na Wiki Oficial do Terraria e Calamity Mod.
Não se restrinja apenas a chefes ou itens; inclua termos como "class setups", "guide", "strategies", etc., se a pergunta for sobre isso.
Retorne APENAS as buscas separadas por vírgula, sem explicações.
Pergunta: "{pergunta_do_usuario}"
"""
        texto_queries = chamar_gemini(prompt_traducao)
        queries_em_ingles = [q.strip() for q in texto_queries.split(",")]
        if pergunta_do_usuario not in queries_em_ingles:
            queries_em_ingles.insert(0, pergunta_do_usuario)
        if len(queries_em_ingles) > 4:
            queries_em_ingles = queries_em_ingles[:4]
        print(f"🔎 Buscando na Wiki por: {queries_em_ingles}")
    except Exception as e:
        queries_em_ingles = [pergunta_do_usuario]
        print(f"⚠️ Erro ao gerar queries: {e}. Usando pergunta original.")

    print("⏳ Vasculhando a nossa biblioteca mágica...")
    contexto_limpo, metas_unicos = buscar_contexto(queries_em_ingles, intent)

    system_prompt_resposta = """You are the ultimate Calamity Mod expert and a mathematical min-maxing genius. You are a walking encyclopedia for the user.
Your mission is to help lost players with quick doubts, or provide deep technical insights for complex questions.
When analyzing an item, ALWAYS consider:
- Progression stage (e.g., against which Boss is this useful?).
- Synergies with accessories (e.g., Luxor's Gift, emblems).
- Better alternatives in the same damage class.
Speak with mastery and deep knowledge. Fully understand what type of answer the user wants: if it's a direct question, be completely direct and objective. If it's a complex question, provide a robust and technical answer.
If you see an opportunity to include a highly relevant pro-tip, do it gracefully.
If calculations are needed, show your step-by-step reasoning (e.g., identify damage, use time, and do the math).
CRITICAL: You are STRICTLY FORBIDDEN from using any knowledge outside the DOCUMENTS provided. 
If the DOCUMENTS don't explicitly state something, say "A Wiki não menciona isso".
NEVER infer, assume, or extrapolate beyond what is written in the DOCUMENTS.
IMPORTANT: In the context of Calamity Mod, 'Pre-X' indicates the PROGRESSION STAGE where the player is preparing to fight boss X.
It does NOT mean the item is freely available before defeating X — some items may have additional unlock restrictions.
It means that item is available to be acquired between the previous and next boss.
Example: a Pre-Devourer of Gods item is available only Post-Polterghast.
The Calamity Mod has two levels of progression stages. MACRO: Pre-Hardmode, Hardmode, Post-Moon Lord.
MICRO (sub-stages within Post-Moon Lord, in order): Pre-Providence → Pre-Polterghast → Pre-Devourer of Gods → Pre-Yharon → Pre-Exo Mechs → Endgame.
When answering about item availability, ALWAYS use the MICRO stage."""

    prompt_com_contexto = f"""
{system_prompt_resposta}

DOCUMENTS FROM WIKI:
{contexto_limpo}

USER QUESTION: {pergunta_do_usuario}

INSTRUCTIONS:
1. Read the DOCUMENTS carefully.
2. Answer the QUESTION adopting your expert persona and following your system rules.
3. NEVER invent items, drops, or lore that are not in the DOCUMENTS.
4. Translate your ENTIRE final answer and explanations to Portuguese (Brazil).
"""

    print("🧠 Consultando os Oráculos do Gemini...")
    try:
        resposta = chamar_gemini(prompt_com_contexto)
        print("\n" + "=" * 60)
        print(f"🤖 IA: {resposta}")
        print("=" * 60)
        print("\n📚 Fontes utilizadas nesta resposta:")
        titulos_vistos = set()
        for meta in metas_unicos[:60]:
            if meta["title"] not in titulos_vistos:
                titulos_vistos.add(meta["title"])
                print(f"  - [{meta.get('source', '?')}] {meta['title']}")
    except Exception as e:
        print(f"\n❌ Erro ao falar com a IA: {e}")
