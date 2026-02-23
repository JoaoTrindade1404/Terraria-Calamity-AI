import os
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


def processar_arquivo(arquivo_path, fonte):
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
                }
            )
    return chunks
