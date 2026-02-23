import os
import requests
import chromadb
from chromadb.utils import embedding_functions

# Configuração do Modelo Local (Ollama)
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2" # Você pode mudar para "mistral", "phi3", etc.

print('🔌 Conectando ao Banco de Dados de Conhecimento (ChromaDB)...')
local_ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path='./chroma_data')
colecao = client.get_collection(name='terraria_local_rag', embedding_function=local_ef)

print('✅ Banco conectado! Modo Chatbot Local (Ollama) ativado.\n')
print('=' * 60)
print(f'🤖 IA Especialista em Terraria & Calamity Mod (Rodando localmente com {OLLAMA_MODEL})')
print("Digite 'sair' a qualquer momento para encerrar.")
print('=' * 60)

def ask_ollama(prompt, system=""):
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "system": system,
            "stream": False
        })
        if response.status_code == 200:
            return response.json()['response']
        else:
            return f"[Erro do Ollama HTTP {response.status_code}]: {response.text}"
    except requests.exceptions.ConnectionError:
        return "[Erro] Não consegui conectar ao Ollama. O aplicativo do Ollama está aberto e rodando em background?"

while True:
    pergunta_do_usuario = input('\n👉 Você: ')
    
    if pergunta_do_usuario.lower() in ['sair', 'exit', 'quit']:
        print('Até a próxima aventura!')
        break
    
    if not pergunta_do_usuario.strip():
        continue
        
    print('🌍 Gerando variações da pergunta para buscar melhor...')
    prompt_traducao = f"""
Extract 2 to 3 short English search terms from the user's question to search a gaming Wiki.
Focus on the Boss Name, Item Name, and Class.
You MUST reply with ONLY a valid JSON array of strings. Do not say "Here is the array" or any other words.
Example output: ["Devourer of Gods drops", "Devourer of Gods summon weapon"]
User Question: "{pergunta_do_usuario}"
"""
    
    texto_traducao = ask_ollama(prompt_traducao)
    
    import json
    import re
    
    queries_limpas = []
    try:
        match = re.search(r'\[.*\]', texto_traducao, re.DOTALL)
        if match:
            texto_traducao = match.group(0)
            
        queries_em_ingles = json.loads(texto_traducao)
        if isinstance(queries_em_ingles, list):
            queries_limpas = [str(q).strip() for q in queries_em_ingles]
    except json.JSONDecodeError:
        print(f"⚠️ [Aviso] Falha ao extrair JSON puro. Usando busca original. Texto do Ollama: {texto_traducao[:50]}...")
        queries_limpas = [pergunta_do_usuario]
        
    if pergunta_do_usuario not in queries_limpas:
        queries_limpas.insert(0, pergunta_do_usuario)

    if len(queries_limpas) > 4:
        queries_limpas = queries_limpas[:4]
        
    print(f"🔎 Buscando na Wiki por: {queries_limpas}")
        
    print('⏳ Vasculhando a nossa biblioteca mágica offline...')
    resultados = colecao.query(query_texts=queries_limpas, n_results=100)
    
    docs_unicos = []
    metas_unicos = []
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
                    metas_unicos.append(meta)
                    
    contexto_limpo = '\n\n--- PRÓXIMA REFERÊNCIA ---\n\n'.join(docs_unicos[:40])
    
    system_prompt = "You are an AI assistant. You will be provided with documents from a gaming wiki. Your ONLY task is to answer the user's question using information from these documents."
    prompt_com_contexto = f"""
DOCUMENTS:
{contexto_limpo}

QUESTION: {pergunta_do_usuario}

INSTRUCTIONS: 
1. Read the DOCUMENTS carefully.
2. Answer the QUESTION using *only* the facts from the DOCUMENTS.
3. If the DOCUMENTS do not contain the answer, reply exactly with: "A Wiki não menciona isso."
4. DO NOT use your internal knowledge. DO NOT invent items, drops, or lore.
5. Translate your final answer to Portuguese (Brazil).
"""
    
    print('🧠 Consultando o cérebro local (Ollama)...')
    resposta_final = ask_ollama(prompt_com_contexto, system=system_prompt)
    
    print('\n' + '=' * 60)
    print(f'🤖 IA: {resposta_final}')
    print('=' * 60)
    print('\n📚 Fontes utilizadas nesta resposta:')
    for meta in metas_unicos[:40]: 
        pass
    
    titulos_vistos = set()
    for meta in metas_unicos[:15]:
        if meta['title'] not in titulos_vistos:
            titulos_vistos.add(meta['title'])
