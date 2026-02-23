import os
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
while True:
    pergunta_do_usuario = input("\n👉 Você: ")
    if pergunta_do_usuario.lower() in ["sair", "exit", "quit"]:
        print("Até a próxima aventura!")
        break
    if not pergunta_do_usuario.strip():
        continue
    print("🌍 Traduzindo a sua pergunta para o idioma do jogo...")
    try:
        prompt_traducao = f"""
Extraia da pergunta do usuário de 2 a 3 termos ou variações curtas de busca em inglês para pesquisar numa Wiki do Terraria e Calamity Mod.
Foque no NOME do chefe, NOME do item e CLASSE.
Retorne APENAS as buscas separadas por vírgula (ex: Devourer of Gods drops, Devourer of Gods summon weapon, Calamity summon weapons).
Pergunta: "{pergunta_do_usuario}"
"""
        for tentativa in range(3):
            try:
                response_traducao = client_genai.models.generate_content(
                    model="gemini-2.5-flash", contents=prompt_traducao
                )
                break
            except Exception as e:
                if "429" in str(e) and tentativa < 2:
                    print("⚠️ Limite da API atingido. Pausando 15s...")
                    time.sleep(15)
                else:
                    raise e
        queries_em_ingles = [q.strip() for q in response_traducao.text.split(",")]
        if len(queries_em_ingles) > 3:
            queries_em_ingles = queries_em_ingles[:3]
        print(f"🔎 Buscando na Wiki por: {queries_em_ingles}")
    except Exception as e:
        queries_em_ingles = [pergunta_do_usuario]

    print("⏳ Vasculhando a nossa biblioteca mágica...")
    resultados = colecao.query(query_texts=queries_em_ingles, n_results=100)

    # Como fizemos múltiplas perguntas, o ChromaDB retorna uma matriz de respostas.
    # Vamos achatar (flatten) e remover documentos duplicados antes de mandar pro Gemini.
    docs_unicos = []
    metas_unicos = []
    urls_vistas = set()

    # Fazemos um round-robin entre os resultados de cada query para que o top N não seja dominado apenas pela primeira
    max_len = (
        max(len(d) for d in resultados["documents"]) if resultados["documents"] else 0
    )
    for j in range(max_len):
        for i in range(len(resultados["documents"])):
            if j < len(resultados["documents"][i]):
                texto = resultados["documents"][i][j]
                meta = resultados["metadatas"][i][j]
                # Usar uma tupla do título e seção para evitar textos duplicados
                identificador = (meta["title"], meta["section"])
                if identificador not in urls_vistas:
                    urls_vistas.add(identificador)
                    docs_unicos.append(texto)
                    metas_unicos.append(meta)
    contexto_limpo = "\n\n--- PRÓXIMA REFERÊNCIA ---\n\n".join(
        docs_unicos[:80]
    )  # Expandimos até os 80 melhores únicos aproveitando a janela massiva de tokens do Gemini Flash
    prompt_com_contexto = f'\n    Você é o especialista NÚMERO 1 do Calamity Mod e do Terraria Base. \n    Você tem acesso profundo a dados brutos da Wiki.\n    Sua missão é gerar uma resposta EXTREMAMENTE RICA, INTELIGENTE E COMPLETA usando as informações de contexto abaixo.\n\n    Regras absolutas:\n    1. Responda diretamente e objetivamente o que o usuário quer saber, mas NÃO ECONOMIZE em detalhes que o contexto forneça.\n    2. Sintetize as informações de múltiplos "chunks" para formar uma resposta coesa.\n    3. Se o usuário pedir dicas, setups, fraquezas ou receitas, liste TUDO que estiver no contexto de forma organizada.\n    4. Se a resposta NÃO estiver nos textos de Contexto, diga claramente "Desculpe, não encontrei essa informação na Wiki." e não invente dados numéricos.\n    5. Responda em Português do Brasil de forma amigável, gamificada e estruturada (use bullet points e negrito para facilitar a leitura)!\n\n    Contexto Extraído da Wiki Oficial (Mais de 10 fragmentos recuperados):\n    {contexto_limpo}\n\n    Pergunta do Usuário:\n    {pergunta_do_usuario}\n    '
    print("🧠 Consultando os Oráculos do Gemini...")
    try:
        for tentativa in range(3):
            try:
                response = client_genai.models.generate_content(
                    model="gemini-2.5-flash", contents=prompt_com_contexto
                )
                break
            except Exception as e:
                if "429" in str(e) and tentativa < 2:
                    print("⚠️ Limite da API atingido. Pausando 15s...")
                    time.sleep(15)
                else:
                    raise e
        print("\n" + "=" * 60)
        print(f"🤖 IA: {response.text}")
        print("=" * 60)
        print("\n📚 Fontes utilizadas nesta resposta:")
        for meta in metas_unicos[:80]:
            print(f"- [{meta['source']}] {meta['title']} (Seção: {meta['section']})")
    except Exception as e:
        print(f"\n❌ Erro ao falar com a IA: {e}")
