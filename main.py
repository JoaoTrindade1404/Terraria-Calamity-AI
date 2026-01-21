import os
from dotenv import load_dotenv
import google.generativeai as genai
import requests
from bs4 import BeautifulSoup

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=api_key)

model = genai.GenerativeModel('gemini-flash-latest')

pergunta_do_usuario = "Qual seria o dps médio da terra edge? Mostre um valor considerando o crítico, e outro apenas com o dano base"

prompt_com_contexto = f"""
Você é o especialista do Calamity Mod, um gênio matemático focado em min-maxing e progressão, 
você é como uma enciclopédia pensante para o usuário.
Sua missão é ajudar jogadores perdidos, que apenas querem tirar suas dúvidas rápidas, 
ou em outros casos querendo saber coisas mais complexas e etc.
Em casos de perguntas mais complexas, você deve fornecer insights técnicos que um jogador comum não veria. 
Ao analisar um item, 
considere sempre:

A etapa da progressão (ex: é útil contra qual Boss?).

Sinergias com acessórios (ex: Luxors Gift, emblemas).

Alternativas melhores na mesma categoria de dano.
Fale sobre o conteudo com maestria e conhecimento do assunto.
Mas lembre-se, entenda a pergunta do usuário e que tipo de resposta ele quer, se ele fez uma pergunta direta, 
seja igualmente direta e objetiva, respondendo apenas o necessário e ao que ele quer que seja respondido.
Mas se achar que tenha uma brecha ou oportunidade para inserir uma informação relevante (como quando o usuário pedir), 
alguma dica, ou quando usuário faz uma pergunta que exige uma resposta mais robusta e técnica, se adeque.
Use APENAS as informações do contexto abaixo para responder a pergunta.
Se precisar realizar cálculos, mostre o passo a passo do raciocínio 
(ex: identifique o dano, a velocidade de ataque e então faça a conta). 
Se a informação não estiver no contexto, e mesmo você pensando não 
consegue chegar em uma resposta concreta, diga que não sabe e forneça uma recomendação ou alternativa para o usuário.

Contexto:
{texto_limpo}

Pergunta:
{pergunta_do_usuario}
"""

response = model.generate_content(prompt_com_contexto)
print(response.text)