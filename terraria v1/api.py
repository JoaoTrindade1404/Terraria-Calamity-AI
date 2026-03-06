import json
import os
import re

import chromadb
import requests
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv()

LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.1"

app = Flask(__name__)
CORS(app)

print("🔌 Conectando ao ChromaDB...")
local_ef = embedding_functions.DefaultEmbeddingFunction()
client_db = chromadb.PersistentClient(path="./chroma_data")
colecao = client_db.get_collection(name="terraria_local_rag", embedding_function=local_ef)
print("✅ ChromaDB conectado!")

CATEGORIAS_VALIDAS = ["Weapons", "Armor", "Accessories", "Wings"]
CLASSES_VALIDAS = ["Melee", "Ranged", "Magic", "Summon", "Rogue"]
STAGES_VALIDOS = [
    "Pre-Boss", "Pre-Eater of Worlds/Brain of Cthulhu", "Pre-Skeletron",
    "Pre-Wall of Flesh", "Pre-Mechanical Bosses", "Post-Mechanical Boss 1",
    "Post-Mechanical Boss 2", "Pre-Plantera", "Pre-Golem", "Post-Golem",
    "Pre-Lunar Events", "Pre-Moon Lord", "Pre-Providence", "Pre-Polterghast",
    "Pre-Devourer of Gods", "Pre-Yharon", "Pre-Exo Mechs/Supreme Witch, Calamitas", "Endgame",
]

CLASS_MAP = {
    "Mage": "Magic",
    "Summoner": "Summon",
    "Melee": "Melee",
    "Ranged": "Ranged",
    "Rogue": "Rogue",
}


def ask_ollama(prompt: str, system: str = "") -> str:
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {"num_ctx": 16384, "temperature": 0.1}
        })
        if response.status_code == 200:
            return response.json()["response"]
        return f"[Erro Ollama {response.status_code}]"
    except requests.exceptions.ConnectionError:
        return "[Erro] Ollama não está rodando."


def ask_gemini(prompt: str) -> str:
    try:
        from google import genai
        api_key = os.getenv("GOOGLE_API_KEY")
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        return response.text
    except Exception as e:
        return f"[Erro Gemini]: {e}"


def call_llm(prompt: str, system: str = "") -> str:
    if LLM_BACKEND == "gemini":
        return ask_gemini(f"{system}\n\n{prompt}" if system else prompt)
    return ask_ollama(prompt, system=system)


def classificar_intent(pergunta: str) -> dict:
    system_prompt = f"""Você vai receber uma pergunta sobre Terraria Calamity.
    Se a pergunta do usuario for sobre recomendação de build ou setup para alguma classe (como acessórios, armas, armadura, asas),
    voce deve responder com um JSON no formato de exemplo {{"intent": "CLASS_SETUP", "item": "Elysian Wings","stage": "Pre-Yharon", "class": "Magic",
    "category": "Accessories"}}, se o usuario deixar de citar qualquer um dos campos, voce deve deixa-lo como null.
    Agora, se for uma pergunta mais geral como pergunta de receita, drop, características, etc.
    voce deve responder com um JSON no formato de exemplo {{"intent": "GENERAL", "stage": null, "class": null, "category": null, "item": null}} os campos PODEM OU NÃO
    serem null, você deve preencher conforme a pergunta do usuário.
    Os valores válidos para category são APENAS: {', '.join(CATEGORIAS_VALIDAS)}.
    Os valores válidos para class são APENAS: {', '.join(CLASSES_VALIDAS)}.
    Os valores válidos para stage são APENAS: {', '.join(STAGES_VALIDOS)}.
    Use os valores EXATAMENTE como listados acima.
    Exemplos de tradução de category: 'asa' ou 'asas' → Wings, 'armadura' → Armor, 'acessório' → Accessories.
    Exemplos de tradução de class: 'mago' ou 'mágico' ou 'magia' → Magic, 'invocador' ou 'summoner' → Summon, 'ladino' ou 'rogue' → Rogue, 'corpo a corpo' ou 'espada' → Melee, 'archer' ou 'arco' → Ranged.
    IMPORTANTE: Se o usuário mencionar um item específico pelo nome (arma, acessório, asa, armadura, boss, etc.), preencha o campo 'item' com o nome exato do item em inglês como aparece na Wiki do Calamity. Exemplo: 'Elysian Wings', 'Murasama', 'Cosmic Discharge'. Se nenhum item específico foi mencionado, deixe 'item' como null.
    Responda APENAS com o JSON, sem texto adicional."""

    prompt_usuario = f"Pergunta do usuário: {pergunta}"
    resposta = call_llm(prompt_usuario, system=system_prompt)

    json_match = re.search(r'\{.*\}', resposta, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    return {"intent": "GENERAL", "stage": None, "class": None, "category": None}


def buscar_contexto(queries: list, intent: dict):
    if intent["intent"] == "CLASS_SETUP":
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
                resultados = colecao.query(query_texts=queries, n_results=30, where=where_filter)
            except Exception:
                resultados = colecao.query(query_texts=queries, n_results=15)
        else:
            resultados = colecao.query(query_texts=queries, n_results=15)

    elif intent["intent"] == "GENERAL" and any([intent.get("stage"), intent.get("class"), intent.get("category")]):
        r1 = colecao.query(query_texts=queries, n_results=10)
        r2 = colecao.query(query_texts=queries, n_results=5, where={"secao": {"$eq": "Class Setups"}})
        resultados = {
            "documents": r1["documents"] + r2["documents"],
            "metadatas": r1["metadatas"] + r2["metadatas"],
        }
    else:
        resultados = colecao.query(query_texts=queries, n_results=15)

    if intent.get("item"):
        item_res = colecao.get(where={"title": {"$eq": intent["item"]}}, limit=10)
        if item_res["documents"]:
            resultados["documents"] = [item_res["documents"]] + resultados["documents"]
            resultados["metadatas"] = [item_res["metadatas"]] + resultados["metadatas"]

    docs_unicos, metas_unicos, vistos = [], [], set()

    max_len = max((len(d) for d in resultados["documents"]), default=0)
    for j in range(max_len):
        for i in range(len(resultados["documents"])):
            if j < len(resultados["documents"][i]):
                texto = resultados["documents"][i][j]
                meta = resultados["metadatas"][i][j]
                chave = (meta["title"], meta.get("secao", ""), texto[:80])
                if chave not in vistos:
                    vistos.add(chave)
                    docs_unicos.append(texto)
                    metas_unicos.append(meta)

    contexto = "\n\n--- PRÓXIMA REFERÊNCIA ---\n\n".join(docs_unicos[:60])
    return contexto, metas_unicos

print(classificar_intent("Me fale mais sobre a elysian wings, e como consegui-la"))

@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json()
    pergunta = data.get("question", "").strip()
    ui_class = data.get("playerClass", "")
    ui_stage = data.get("progression", "")

    if not pergunta:
        return jsonify({"error": "question is required"}), 400

    intent = classificar_intent(pergunta)

    if intent["intent"] == "CLASS_SETUP":
        # Only use UI class as hint if user explicitly said nothing about class in the question
        # and the LLM also didn't detect one. Never override what the LLM detected.
        pass  # Intent is used as-is; ui_class is only context, not an override

    system_queries = """You are a Search Query Generator for a Terraria Wiki database.
Your ONLY job is to translate the user's question into 2 to 3 short English search terms.
DO NOT answer the question. DO NOT invent weapon names or boss names.
If the user asks for 'best items', 'progression', or 'weapons for class', your queries MUST include 'Class Setups' or 'Guide'.
You MUST reply with ONLY a valid JSON array of strings."""

    prompt_queries = f"""
Example 1:
User: "melhores armas melee pre-yharon"
Output: ["Pre-Yharon Melee Class Setups", "Melee guide pre-Jungle Dragon", "Calamity melee progression"]

Example 2:
User: "O que o devourer of gods dropa?"
Output: ["Devourer of Gods drops", "Devourer of Gods loot", "DoG items"]

User Question: "{pergunta}"
Output:"""

    texto_queries = call_llm(prompt_queries, system=system_queries)
    queries_limpas = [pergunta]
    try:
        match = re.search(r'\[.*\]', texto_queries, re.DOTALL)
        if match:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, list):
                queries_limpas = [str(q).strip() for q in parsed]
                if pergunta not in queries_limpas:
                    queries_limpas.insert(0, pergunta)
                queries_limpas = queries_limpas[:4]
    except (json.JSONDecodeError, Exception):
        pass

    contexto, metas = buscar_contexto(queries_limpas, intent)

    system_resposta = """You are the ultimate Calamity Mod expert and a mathematical min-maxing genius.
CRITICAL: You are STRICTLY FORBIDDEN from using any knowledge outside the DOCUMENTS provided.
If the DOCUMENTS don't explicitly state something, say "A Wiki não menciona isso".
NEVER infer, assume, or extrapolate beyond what is written in the DOCUMENTS.
IMPORTANT: In the context of Calamity Mod, 'Pre-X' indicates the PROGRESSION STAGE where the player is preparing to fight boss X.
It does NOT mean the item is freely available before defeating X — some items may have additional unlock restrictions.
The Calamity Mod has two levels of progression stages. MACRO: Pre-Hardmode, Hardmode, Post-Moon Lord.
MICRO (sub-stages within Post-Moon Lord, in order): Pre-Providence → Pre-Polterghast → Pre-Devourer of Gods → Pre-Yharon → Pre-Exo Mechs → Endgame.
When answering about item availability, ALWAYS use the MICRO stage.
You MAY infer stage availability by comparing the item's stage with the user's queried stage using the MICRO order above."""

    prompt_final = f"""
DOCUMENTS FROM WIKI:
{contexto}

USER QUESTION: {pergunta}

INSTRUCTIONS:
1. Read the DOCUMENTS carefully.
2. Answer the QUESTION adopting your expert persona and following your system rules.
3. NEVER invent items, drops, or lore that are not in the DOCUMENTS.
4. Translate your ENTIRE final answer and explanations to Portuguese (Brazil).
5. Use markdown formatting: **bold** for item names, bullet points for lists.
"""

    resposta_final = call_llm(prompt_final, system=system_resposta)

    sources = []
    seen_titles = set()
    for meta in metas[:15]:
        t = meta.get("title", "")
        if t and t not in seen_titles:
            seen_titles.add(t)
            sources.append(t)

    return jsonify({"answer": resposta_final, "sources": sources})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "llm": LLM_BACKEND})


if __name__ == "__main__":
    print(f"🚀 API rodando em http://localhost:5000 (LLM: {LLM_BACKEND})")
    app.run(debug=False, port=5000)
