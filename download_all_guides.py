import json
import time
from pathlib import Path

import requests

from download_guides import process_table_guide, sanitize_filename


def get_all_guide_pages(wiki_url):
    print(f"\nBuscando todas as páginas do tipo 'Guide:' em {wiki_url}...")
    pages = []
    apcontinue = ""
    while True:
        url = f"{wiki_url}/api.php?action=query&list=allpages&apnamespace=10000&aplimit=500&format=json"
        if apcontinue:
            url += f"&apcontinue={apcontinue}"
        r = requests.get(url).json()
        if "query" in r and "allpages" in r["query"]:
            for p in r["query"]["allpages"]:
                title = p["title"]
                if "/" not in title or "Class_setups" in title:
                    pages.append(title)
        if "continue" in r and "apcontinue" in r["continue"]:
            apcontinue = r["continue"]["apcontinue"]
        else:
            break
    final_pages = []
    for p in pages:
        if p.endswith(("/pt", "/zh", "/ru", "/es", "/fr", "/de", "/pl")):
            continue
        final_pages.append(p)
    print(f"Encontrados {len(final_pages)} Guias (sem contar traduções).")
    return final_pages


def download_all_guides():
    guides = get_all_guide_pages("https://calamitymod.wiki.gg")
    for i, guide_title in enumerate(guides):
        filepath = Path(f"conhecimento/calamity/{sanitize_filename(guide_title)}.txt")
        if filepath.exists():
            print(f"[{i + 1}/{len(guides)}] Já existe: {guide_title}")
            continue
        print(f"[{i + 1}/{len(guides)}] Baixando Guia: {guide_title}")
        try:
            process_table_guide(guide_title)
            time.sleep(0.5)
        except Exception as e:
            print(f"Erro ao baixar {guide_title}: {e}")


if __name__ == "__main__":
    download_all_guides()
