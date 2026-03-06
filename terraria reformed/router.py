import json
import re
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"

ROUTER_SYSTEM_PROMPT = """
Você é um classificador de intenções para uma IA especialista no mod Calamity do jogo Terraria.
Sua única função é analisar a pergunta do usuário e retornar um JSON estruturado com a intenção identificada.

REGRA ABSOLUTA: Responda APENAS com o JSON puro. Nenhuma palavra antes ou depois. Nenhum bloco de markdown (sem ```). Apenas o objeto JSON.

== INTENÇÕES DISPONÍVEIS ==

1. CLASS_SETUP
   Use quando o usuário perguntar sobre qual equipamento (arma, armadura, acessório) usar para uma classe e período do jogo.
   Campos obrigatórios:
   - "intencao": "CLASS_SETUP"
   - "macro_stage": "pre-hardmode" OU "hardmode" OU "post-moon-lord"
   - "stage": o estágio específico (ex: "Pre-Boss", "Post-Skeletron", "Post-Plantera", "Post-Golem", "Pre-Yharon")
   - "class": a classe do jogador: "Melee", "Ranged", "Magic", "Summon" ou "Rogue"
   Campo opcional:
   - "category": se o usuário perguntar especificamente sobre "Weapons", "Armor", "Accessories" ou "Buffs/Potions/Ammo"

2. ENTITY_INFO
   Use quando o usuário perguntar sobre um item, boss, NPC, bioma ou qualquer entidade específica do jogo pelo nome.
   Campos:
   - "intencao": "ENTITY_INFO"
   - "entity_name": o nome da entidade extraído da pergunta (em inglês, como aparece no jogo)

3. GENERAL
   Use para perguntas gerais sobre mecânicas, lore ou quando não se encaixar nas outras intenções.
   Campos:
   - "intencao": "GENERAL"

== EXEMPLOS ==

Pergunta: "O que usar de arma no Pre-Boss sendo Melee?"
Resposta: {"intencao": "CLASS_SETUP", "macro_stage": "pre-hardmode", "stage": "Pre-Boss", "class": "Melee"}

Pergunta: "Quais armaduras são boas para mago no Post-Plantera?"
Resposta: {"intencao": "CLASS_SETUP", "macro_stage": "hardmode", "stage": "Post-Plantera", "class": "Magic", "category": "Armor"}

Pergunta: "Como eu faço spawn do Yharon?"
Resposta: {"intencao": "ENTITY_INFO", "entity_name": "Yharon"}

Pergunta: "O que dropa a Devourer of Gods?"
Resposta: {"intencao": "ENTITY_INFO", "entity_name": "Devourer of Gods"}

Pergunta: "Quais são os status da Murasama?"
Resposta: {"intencao": "ENTITY_INFO", "entity_name": "Murasama"}

Pergunta: "Como funciona o sistema de stealth do Rogue?"
Resposta: {"intencao": "GENERAL"}
"""


def extrair_intencao(pergunta_do_usuario: str) -> dict:
    resposta_bruta = ask_ollama(
        system_prompt=ROUTER_SYSTEM_PROMPT,
        user_message=pergunta_do_usuario
    )

    try:
        match = re.search(r'\{.*\}', resposta_bruta, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise json.JSONDecodeError("Nenhum JSON encontrado", resposta_bruta, 0)
    except json.JSONDecodeError:
        print(f"[Router] Falha ao parsear JSON. Resposta bruta: {resposta_bruta}")
        return {"intencao": "GENERAL"}

    


def ask_ollama(system_prompt: str, user_message: str) -> str:
    payload = {
    "model": OLLAMA_MODEL,   
    "stream": False,       
    "options": {
            "temperature": 0   
        },
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload)

        if response.status_code == 200:
            return response.json()['message']['content']
        else:
            return f"[Erro do Ollama HTTP {response.status_code}]: {response.text}"
    except requests.exceptions.ConnectionError:
        return "[Erro] Não consegui conectar ao Ollama. O aplicativo do Ollama está aberto e rodando em background?"


if __name__ == "__main__":
    testes = [
        "O que usar de arma no Pre-Boss sendo Melee?",
        "Como eu invoco o Yharon?",
        "O que dropa a Devourer of Gods?",
        "Quais armaduras são boas para mago no Post-Plantera?",
    ]
    for pergunta in testes:
        print(f"Pergunta: {pergunta}")
        print(f"Resultado: {extrair_intencao(pergunta)}")
        print("---")


   