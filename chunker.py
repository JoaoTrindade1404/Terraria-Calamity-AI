import re
from pathlib import Path


def split_por_tamanho(texto, max_tamanho=1000):
    pedaços = []
    linhas = texto.splitlines()
    chunk_atual = []
    tamanho_atual = 0
    for linha in linhas:
        tamanho_linha = len(linha) + 1
        if tamanho_atual > max_tamanho:
            pedaços.append("\n".join(chunk_atual))
            chunk_atual = []
            tamanho_atual = 0
        chunk_atual.append(linha)
        tamanho_atual += tamanho_linha
    if chunk_atual:
        pedaços.append("\n".join(chunk_atual))
    return pedaços


_CLASS_SETUP_PATTERN = re.compile(
    r"\[Class Setups\] At progression stage '(?P<stage>[^']+)', "
    r"for the '(?P<cls>[^']+)' class, "
    r"the recommended options for '(?P<category>[^']+)' are: (?P<items>.+)",
    re.IGNORECASE,
)


def _normalizar_stage(stage: str) -> str:
    return stage.strip().rstrip(".")


def processar_guide_de_classe(arquivo_path: Path, fonte: str) -> list[dict]:
    texto = arquivo_path.read_text(encoding="utf-8")
    chunks = []

    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha:
            continue

        m = _CLASS_SETUP_PATTERN.match(linha)
        if not m:
            continue

        stage = _normalizar_stage(m.group("stage"))
        cls = m.group("cls").strip()
        category = m.group("category").strip()
        items_raw = m.group("items").strip().rstrip(".")

        items = [i.strip() for i in items_raw.split(",") if i.strip()]

        for item in items:
            texto_chunk = (
                f"{item} — {stage} {cls} {category} "
                f"(recomendado no Class Setups Guide)"
            )
            chunks.append(
                {
                    "page_title": arquivo_path.stem,
                    "source": fonte,
                    "secao": "Class Setups",
                    "texto": texto_chunk,
                    "progression_stage": stage,
                    "class": cls,
                    "category": category,
                }
            )

        chunks.append(
            {
                "page_title": arquivo_path.stem,
                "source": fonte,
                "secao": "Class Setups",
                "texto": linha,
                "progression_stage": stage,
                "class": cls,
                "category": category,
            }
        )

    return chunks


def _is_guide_de_classe(arquivo_path: Path) -> bool:
    try:
        amostra = arquivo_path.read_text(encoding="utf-8", errors="ignore")[:500]
        return "[Class Setups]" in amostra
    except Exception:
        return False


SECOES_CONHECIDAS = [
    "Crafting",
    "Recipe",
    "Used in",
    "History",
    "Statistics",
    "Notes",
    "Tips",
    "Trivia",
    "Types",
    "Behavior",
    "Drops",
    "Buffs",
    "Debuffs",
    "Attacks",
    "Lore",
    "Recipes",
    "Dialogue",
    "Intro",
]


def processar_arquivo(arquivo_path: Path, fonte: str) -> list[dict]:
    if _is_guide_de_classe(arquivo_path):
        return processar_guide_de_classe(arquivo_path, fonte)

    texto = arquivo_path.read_text(encoding="utf-8")
    all_lines = texto.split("\n")
    clean_lines = []
    if all_lines[0].startswith("Redirect to:"):
        return []
    for line in all_lines:
        strip_line = line.strip()
        if not strip_line:
            continue
        if strip_line in ["v", "View or edit this template"]:
            break
        if strip_line in ["Contents", "edit", "contents"]:
            continue
        clean_lines.append(strip_line)

    chunks = []
    secao_atual = "Intro"
    linhas_da_secao = []
    for line in clean_lines:
        if line in SECOES_CONHECIDAS:
            if linhas_da_secao:
                texto_junto = "\n".join(linhas_da_secao)
                pedaços = split_por_tamanho(texto_junto, max_tamanho=1000)
                for pedaço in pedaços:
                    chunks.append(
                        {
                            "page_title": arquivo_path.stem,
                            "source": fonte,
                            "secao": secao_atual,
                            "texto": pedaço,
                            "progression_stage": "",
                            "class": "",
                            "category": "",
                        }
                    )
            linhas_da_secao = []
            secao_atual = line
        else:
            linhas_da_secao.append(line)

    if linhas_da_secao:
        texto_junto = "\n".join(linhas_da_secao)
        pedaços = split_por_tamanho(texto_junto, max_tamanho=1000)
        for pedaço in pedaços:
            chunks.append(
                {
                    "page_title": arquivo_path.stem,
                    "source": fonte,
                    "secao": secao_atual,
                    "texto": pedaço,
                    "progression_stage": "",
                    "class": "",
                    "category": "",
                }
            )
    return chunks
