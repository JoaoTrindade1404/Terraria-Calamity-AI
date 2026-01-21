import requests
from bs4 import BeautifulSoup

url = "https://calamitymod.wiki.gg/wiki/Terra_Edge"

response = requests.get(url)

soup = BeautifulSoup(response.text, 'html.parser')

main_content = soup.find(id="mw-content-text")

texto_limpo = main_content.get_text(separator='\n', strip=True)
