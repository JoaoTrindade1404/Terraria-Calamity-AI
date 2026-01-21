import os
import requests
from bs4 import BeautifulSoup

if not os.path.exists("conhecimento"):
    os.makedirs("conhecimento")

itens_wiki = ["Terra_Edge", "Terra_Blade", "Terratomere", "True_Bloody_Edge", "Murasama", "Moon_Lord", "The_Devourer_of_Gods"]

for item in itens_wiki:
    print(f"Baixando informações de: {item}...")
    
    url = f"https://calamitymod.wiki.gg/wiki/{item}"

    response = requests.get(url)

    soup = BeautifulSoup(response.text, 'html.parser')

    main_content = soup.find(id="mw-content-text")

    texto_limpo = main_content.get_text(separator='\n', strip=True)

    with open(f"conhecimento/{item}.txt", "w", encoding="utf-8") as f:
        f.write(texto_limpo)