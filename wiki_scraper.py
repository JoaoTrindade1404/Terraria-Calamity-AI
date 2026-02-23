import logging
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

WIKIS = {
    "calamity": "https://calamitymod.wiki.gg",
    "terraria": "https://terraria.wiki.gg",
}
OUTPUT_DIR = Path("conhecimento")
REQUEST_DELAY = 0.5
SESSION = requests.Session()
SESSION.headers.update(
    {
        "User-Agent": "TerrariCalamityRAGBot/1.0 (projeto pessoal de estudo; Python/requests)"
    }
)
logging.basicConfig(
    filename="scraper_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def sanitize_filename(title: str) -> str:
    return re.sub('[<>:"/\\\\|?*]', "_", title)


def get_all_page_titles(base_url: str) -> list[str]:
    all_titles = []
    params = {
        "action": "query",
        "list": "allpages",
        "apnamespace": 0,
        "aplimit": 500,
        "format": "json",
    }
    api_url = f"{base_url}/api.php"
    page_number = 1
    while True:
        print(f"  Listando páginas... (batch {page_number})")
        for attempt in range(3):
            try:
                response = SESSION.get(api_url, params=params, timeout=30)
                data = response.json()
                if "query" not in data:
                    raise KeyError("Resposta da API sem campo 'query'")
                break
            except (KeyError, requests.exceptions.RequestException) as e:
                wait_time = 2**attempt
                print(f"    ⚠️  Tentativa {attempt + 1}/3 falhou: {e}")
                print(f"    ⏳ Esperando {wait_time}s antes de tentar novamente...")
                time.sleep(wait_time)
        else:
            logging.error(f"Falha ao listar páginas no batch {page_number}")
            print(
                f"  ❌ Falha permanente no batch {page_number}. Veja scraper_errors.log"
            )
            break
        pages = data["query"]["allpages"]
        for page in pages:
            all_titles.append(page["title"])
        if "continue" in data:
            params.update(data["continue"])
            page_number += 1
        else:
            break
        time.sleep(0.5)
    return all_titles


def filter_titles(titles: list[str]) -> list[str]:
    filtered = []
    version_pattern = re.compile("^\\d+(\\.\\d+)+(\\s*\\(.*\\))?$")
    for title in titles:
        if "/" in title:
            continue
        if version_pattern.match(title):
            continue
        filtered.append(title)
    return filtered


def download_page(base_url: str, title: str, output_dir: Path) -> bool:
    filename = sanitize_filename(title) + ".txt"
    filepath = output_dir / filename
    if filepath.exists():
        return True
    try:
        api_url = f"{base_url}/api.php"
        params = {
            "action": "parse",
            "page": title,
            "prop": "text",
            "format": "json",
            "disablelimitreport": True,
        }
        response = SESSION.get(api_url, params=params, timeout=30)
        data = response.json()
        if "error" in data:
            logging.error(f"API error for '{title}': {data['error']}")
            return False
        html_content = data["parse"]["text"]["*"]
        soup = BeautifulSoup(html_content, "html.parser")
        for element in soup.find_all(["script", "style"]):
            element.decompose()
        texto_limpo = soup.get_text(separator="\n", strip=True)
        filepath.write_text(texto_limpo, encoding="utf-8")
        return True
    except requests.exceptions.Timeout:
        logging.error(f"Timeout downloading '{title}'")
        return False
    except Exception as e:
        logging.error(f"Error downloading '{title}': {e}")
        return False


def scrape_wiki(name: str, base_url: str):
    print(f"\n{'=' * 60}")
    print(f"  WIKI: {name.upper()} ({base_url})")
    print(f"{'=' * 60}")
    print("\n📋 Coletando lista de todas as páginas...")
    all_titles = get_all_page_titles(base_url)
    print(f"  Total de páginas encontradas: {len(all_titles)}")
    titles = filter_titles(all_titles)
    print(f"  Após filtros: {len(titles)} artigos relevantes")
    output_dir = OUTPUT_DIR / name
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n⬇️  Iniciando download...\n")
    success_count = 0
    skip_count = 0
    error_count = 0
    for i, title in enumerate(titles, start=1):
        filename = sanitize_filename(title) + ".txt"
        if (output_dir / filename).exists():
            skip_count += 1
            continue
        print(f"  [{i}/{len(titles)}] {title}")
        if download_page(base_url, title, output_dir):
            success_count += 1
        else:
            error_count += 1
        time.sleep(REQUEST_DELAY)
    print(f"\n{'─' * 40}")
    print(f"  ✅ Baixados: {success_count}")
    print(f"  ⏭️  Já existiam (pulados): {skip_count}")
    print(f"  ❌ Erros: {error_count}")
    if error_count > 0:
        print(f"  📄 Veja detalhes em: scraper_errors.log")
    print(f"{'─' * 40}")


if __name__ == "__main__":
    print("🌐 Wiki Scraper — Calamity Mod + Terraria")
    print("=" * 60)
    for wiki_name, wiki_url in WIKIS.items():
        scrape_wiki(wiki_name, wiki_url)
    print("\n🎉 Scraping completo!")
    print(f"📁 Arquivos salvos em: {OUTPUT_DIR.resolve()}")
