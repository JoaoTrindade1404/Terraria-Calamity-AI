from pathlib import Path
from bs4 import BeautifulSoup
import requests
import re
import time

WIKI_LINKS = {
    "calamity": "https://calamitymod.wiki.gg",
}

CLASS_GUIDES_LINKS = {
    "pre-hardmode": "Guide:Class_setups/Pre-Hardmode",
    "hardmode": "Guide:Class_setups/Hardmode",
    "post-moonlord": "Guide:Class_setups/Post-Moon_Lord"
}

REQUEST_TIME = 0.5

OUTPUT_DIR = Path("conhecimento")

CLASS_GUIDES_DIR = OUTPUT_DIR / "class guides"

SESSION = requests.Session()

SESSION.headers.update({
    "User-Agent":"TerrariaCalamiReformed/1.0 (projeto pessoal de estudo; Python/requests)"
})

SECOES_IGNORAR = {"History", "See Also", "References"}


def sanitize_filename(title: str) -> str:
    return re.sub(r'[<>:"/\\|?*]', "_" ,title)

def tem_texto_util(texto: str) -> bool:
    return len(texto) > 3 and bool(re.search(r'[a-zA-Z0-9]', texto))

def get_all_pages_name() -> list[str]:
    all_titles = []
    complete_url = WIKI_LINKS["calamity"] + "/api.php"
    params = {
        "action": "query",
        "apnamespace": 0,
        "aplimit": 500,
        "format": "json",
        "list": "allpages"
    }

    while True:
        response = SESSION.get(complete_url, params=params, timeout=30)

        data = response.json()

        pages = data["query"]["allpages"]

        for page in pages:
            all_titles.append(page["title"])

        if "continue" in data:
            params.update(data["continue"])
        else:
            break    

    return all_titles 

def filtrar_titulos(titles: list[str]) -> list[str]:
    filtered_titles = []
    padrao_ver = re.compile("^\\d+(\\.\\d+)+(\\s*\\(.*\\))?$")

    for title in titles:
        if "/" in title:
            continue
        if padrao_ver.match(title):
            continue
        
        filtered_titles.append(title)
    
    return filtered_titles

def download_page(title: str): 
    filename = sanitize_filename(title) + ".txt"
    filename_output = OUTPUT_DIR / filename

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if filename_output.exists():
        return True

    url = WIKI_LINKS["calamity"] + "/api.php"

    params = {
        "action": "parse",
        "page": title,
        "prop": "text",
        "format": "json",
        "disablelimitreport": True
    }

    response = SESSION.get(url, params=params, timeout=30)

    data = response.json()
    
    html_content = data["parse"]["text"]["*"]

    soup = BeautifulSoup(html_content, "html.parser")

    for el in soup.find_all(["script", "style"]):
        el.decompose()

    for el in soup.find_all("span", class_="mw-editsection"):
        el.decompose()    

    desc = extract_desc(soup)
    infobox = extract_infobox(soup)
    drops = extract_drop_table(soup)
    sections = extract_sections(soup)
    conteudo = f"== {title} ==\n\n"
    conteudo += f"[DESCRIPTION]\n{desc}\n\n" if desc else ""
    conteudo += f"[STATISTICS]\n{infobox}\n\n" if infobox else ""
    conteudo += f"[DROP SOURCE]\n{drops}\n\n" if drops else ""
    conteudo += sections
    
    if not desc and not infobox and not drops and not sections:
        return False

    filename_output.write_text(conteudo, encoding="utf-8")
    
    return True
    
def extract_desc(soup: BeautifulSoup):
    textos = []
    conteudo = soup.find("div", class_="mw-parser-output")
    if not conteudo:
        return ""

    for elemento in conteudo.children:
        if elemento.name == "h2":
            break
        if elemento.name == "p":
            texto = elemento.get_text(separator=" " ,strip=True)
            if len(texto) > 20:
                textos.append(texto)

    return "\n\n".join(textos) 

def extract_infobox(soup: BeautifulSoup):
    infobox = soup.find("div", class_="infobox")
    if not infobox:
        return ""

    secao = infobox.find("div", class_="statistics")
    if not secao:
        return ""

    linhas = []

    table = secao.find("table")

    if table:
        for linha in table.find_all("tr"):
            th = linha.find("th")
            td = linha.find("td")

            if th and td:
                th_text = th.get_text(separator=" ",strip=True)
                td_text = td.get_text(separator=" ", strip=True)

                tr = f"{th_text}: {td_text}"

                linhas.append(tr)

    return "\n".join(linhas)
    
def extract_drop_table(soup: BeautifulSoup):
    linhas = []
    tables = soup.find_all("table", class_="infobox")

    for table in tables:
        if "Dropped by" not in table.get_text():
            continue

        for tr in table.find_all("tr", class_="bottomline"):
            tds = tr.find_all("td")
            if len(tds) >= 3:
                entidade = tds[0].get_text(separator="", strip=True)
                quantidade = tds[1].get_text(strip=True)
                taxa = tds[2].get_text(strip=True)
                linhas.append(f"{entidade} → {quantidade} ({taxa})")

    return "\n".join(linhas)    

def extract_sections(soup: BeautifulSoup):
    conteudo = soup.find("div", class_="mw-parser-output")
    if not conteudo:
        return ""

    secoes = []
    secao_atual = None
    bloco_atual = []

    for elemento in conteudo.children:
        if elemento.name == "h2":
            nome_novo =  elemento.get_text(strip=True)
            if secao_atual and bloco_atual and secao_atual not in SECOES_IGNORAR:
                secoes.append(f"[SECTION: {secao_atual}]\n" + "\n".join(bloco_atual))
            secao_atual = nome_novo
            bloco_atual = []
        elif secao_atual is not None:
            if elemento.name == "table":
                rows = elemento.find_all("tr")
                if len(rows) > 15:  
                    continue

            texto = elemento.get_text(separator="\n", strip=True)
            texto = re.sub(r'\s+([.,!?])', r'\1', texto)
            if texto:
                bloco_atual.append(texto)

    if secao_atual and bloco_atual and secao_atual not in SECOES_IGNORAR:
        secoes.append(f"[SECTION: {secao_atual}]\n" + "\n".join(bloco_atual))

    return "\n\n".join(secoes)

def scraper_guides():
    api_url = WIKI_LINKS["calamity"] + "/api.php"
    CLASS_GUIDES_DIR.mkdir(parents=True, exist_ok=True)

    for macro_stage, page_title in CLASS_GUIDES_LINKS.items():
        macro_dir = CLASS_GUIDES_DIR / macro_stage
        macro_dir.mkdir(parents=True, exist_ok=True)

        params = {
            "action": "parse",
            "page": page_title, 
            "prop": "text",
            "format": "json",
            "disablelimitreport": True
        }

        response = SESSION.get(api_url, params=params, timeout=30)

        data = response.json()

        html_content = data["parse"]["text"]["*"]
        
        soup = BeautifulSoup(html_content, "html.parser")

        for el in soup.find_all(["script", "style"]):
            el.decompose()

        for el in soup.find_all("span", class_="mw-editsection"):
            el.decompose()

        main_content = soup.find("div", class_="mw-parser-output")

        secao_atual = None
        secoes = []
        bloco_atual = []

        for elemento in main_content.children:
            if elemento.name == "h2":
                new_section = elemento.get_text(strip=True)
                if new_section in {"Using the guide", "Contents"}:
                    continue
                if secao_atual:
                    secoes.append(f"[SECTION: {secao_atual}]\n" + "\n".join(bloco_atual))
                    filename = sanitize_filename(secao_atual) + ".txt"
                    filepath = macro_dir / filename
                    
                    conteudo = f"== Class Setups: {secao_atual} ==\n\n"
                    conteudo += "\n".join(bloco_atual)

                    filepath.write_text(conteudo, encoding="utf-8")
                secao_atual = new_section
                bloco_atual = []
            elif secao_atual is not None:
                if elemento.name == "p":
                    description = elemento.get_text(separator=" ", strip=True)
                    bloco_atual.append(description)
                
                elif elemento.name == "div":
                    tabber_section = elemento.find("section", class_="tabber__section")
                    if not tabber_section:
                        continue

                    for article in tabber_section.find_all("article"):
                        class_id = article.get("id", "")
                        class_name = class_id.split("-")[0]

                        table = article.find("table")
                        if not table:
                            continue

                        headers = [th.get_text(strip=True) for th in table.find_all("th")]

                        tds = table.find_all("td")
                        
                        bloco_atual.append(f"\n[{class_name}]")
                        for i, td in enumerate(tds):
                            col_name = headers[i] if i < len(headers) else "?"
                            items = td.get_text(separator="\n", strip=True)
                            b_texts = {b.get_text(strip=True) for b in td.find_all("b")}
                            items_lines = items.split("\n")
                            items_lines = [l.strip() for l in items_lines if l.strip() and tem_texto_util(l.strip())]
                            items_lines = [l + "\n" if i + 1 < len(items_lines) and items_lines[i + 1] in b_texts else l for i, l in enumerate(items_lines)]
                            items = "\n".join(items_lines)
                            bloco_atual.append(f"({col_name}): \n{items}\n")

        if secao_atual and bloco_atual:
            secoes.append(f"[SECTION: {secao_atual}]\n" + "\n".join(bloco_atual))
            filename = sanitize_filename(secao_atual) + ".txt"
            filepath = macro_dir / filename

            conteudo = f"== Class Setups: {secao_atual} ==\n\n"
            conteudo += "\n".join(bloco_atual)

            filepath.write_text(conteudo, encoding="utf-8")

def scraper_wiki():
    print("📋 Coletando títulos...")
    titles = get_all_pages_name()
    titles = filtrar_titulos(titles)
    start_index = 0
    for i in range(len(titles) - 1, -1, -1):
        filename = sanitize_filename(titles[i]) + ".txt"
        if (OUTPUT_DIR / filename).exists():
            start_index = i
            break
            
    titulos_restantes = titles[start_index:]
            
    print(f"→ {len(titulos_restantes)} de {len(titles)} páginas restantes para tentar processar")
    
    for i, title in enumerate(titulos_restantes, start=1):
        print(f"[{i}/{len(titulos_restantes)}] {title}")
        download_page(title)
        time.sleep(REQUEST_TIME)      

if __name__ == "__main__":
    scraper_wiki()
    scraper_guides()




