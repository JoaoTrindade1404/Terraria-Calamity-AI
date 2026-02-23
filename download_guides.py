import json
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup


def sanitize_filename(title: str) -> str:
    return re.sub('[<>:"/\\\\|?*]', "_", title)


def process_table_guide(title):
    print(f"Baixando e processando guias avançados: {title}")
    r = requests.get(
        f"https://calamitymod.wiki.gg/api.php?action=parse&page={title}&prop=text&format=json"
    ).json()
    if "parse" not in r:
        print("Page not found")
        return
    html = r["parse"]["text"]["*"]
    soup = BeautifulSoup(html, "html.parser")
    h2_tags = soup.find_all("h2")
    linhas_finais = []
    for h2 in h2_tags:
        headline = h2.find(class_="mw-headline")
        if not headline or headline.text.strip() == "Using the guide":
            continue
        stage_name = headline.text.strip()
        tabber = h2.find_next_sibling("div", class_="tabber")
        if not tabber:
            continue
        tabs_labels = [
            a.text.strip() for a in tabber.find_all("a", class_="tabber__tab")
        ]
        panels = tabber.find_all("article", class_="tabber__panel")
        if len(tabs_labels) != len(panels):
            print(
                f"Aviso: Número de labels != número de painéis no estágio {stage_name}"
            )
            continue
        for class_name, panel in zip(tabs_labels, panels):
            table = panel.find("table", class_="terraria")
            if not table:
                continue
            headers = [th.get_text(strip=True) for th in table.find_all("th")]
            headers = [
                h.replace(" / Potions / Ammo", "").replace(" / ", "/") for h in headers
            ]
            rows = table.find_all("tr")
            if len(rows) < 2:
                continue
            cells = rows[1].find_all("td")
            if len(cells) != len(headers):
                continue
            for header, cell in zip(headers, cells):
                raw_text = cell.get_text(separator="\n", strip=True)
                clean_lines = []
                for line in raw_text.splitlines():
                    for prefix in [
                        "Spam:",
                        "Stealth:",
                        "Class-specific:",
                        "All-class:",
                        "Mobility:",
                        "Offensive:",
                        "Defensive:",
                        "All-around:",
                        "Support items:",
                        "Minions:",
                        "Sentries:",
                        "Held weapons:",
                        "Ammo:",
                        "All-class:",
                        "(Defensive)",
                    ]:
                        line = line.replace(prefix, "")
                    for sym in ["Ω", "≤", "†", "*"]:
                        line = line.replace(sym, "")
                    line = line.strip()
                    if line == "C" or line == "C +":
                        continue
                    if line and line != "/" and (len(line) > 1):
                        clean_lines.append(line)
                final_text = (
                    ", ".join(clean_lines).replace(" ,", ",").replace(", /,", " /")
                )
                frase = f"[Class Setups] At progression stage '{stage_name}', for the '{class_name}' class, the recommended options for '{header}' are: {final_text}."
                linhas_finais.append(frase)
    filepath = Path(f"conhecimento/calamity/{sanitize_filename(title)}.txt")
    if not linhas_finais:
        texto_limpo = soup.get_text(separator="\n", strip=True)
        filepath.write_text(texto_limpo, encoding="utf-8")
        print(f"Salvo formato normal em {filepath}")
    else:
        texto_limpo = soup.get_text(separator="\n", strip=True)
        conteudo_total = (
            texto_limpo
            + "\n\n=== OPTIMIZED RAG SENTENCES ===\n\n"
            + "\n".join(linhas_finais)
        )
        filepath.write_text(conteudo_total, encoding="utf-8")
        print(
            f"Salvo formato EXTRAÍDO PARA RAG em {filepath} com {len(linhas_finais)} fatos."
        )


if __name__ == "__main__":
    process_table_guide("Guide:Class_setups/Pre-Hardmode")
    process_table_guide("Guide:Class_setups/Hardmode")
    process_table_guide("Guide:Class_setups/Post-Moon_Lord")
