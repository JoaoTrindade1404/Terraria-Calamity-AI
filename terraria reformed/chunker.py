import json
from pathlib import Path

files = Path('conhecimento').rglob('*.txt')

chunks = []

for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        linhas = f.readlines()

        page_title = linhas[0].replace("==", "").strip()

        if 'class guides' in file.parts:
            macro_stage = file.parent.name
            progression_stage = page_title.replace("Class Setups: ", "").strip()
            
            classe_atual = ""
            categoria_atual = ""
            current_content = []
            
            for line in linhas[1:]:
                linha_limpa = line.strip()
                if not linha_limpa: 
                    continue

                if linha_limpa.startswith("[") and linha_limpa.endswith("]"):
                    classe_atual = linha_limpa[1:-1]
                    categoria_atual = "" 

                elif linha_limpa.startswith("(") and linha_limpa.endswith("):"):
                    if current_content and classe_atual and categoria_atual:
                        texto_final = "\n".join(current_content)
                        chunks.append({
                            "page_content": texto_final,
                            "metadata": {
                                "title": page_title,
                                "macro_stage": macro_stage,
                                "stage": progression_stage,
                                "class": classe_atual,
                                "category": categoria_atual
                            }
                        })
                        current_content = [] 
                        
                    categoria_atual = linha_limpa[1:-2]
                    
                elif classe_atual and categoria_atual:
                    current_content.append(linha_limpa)
                    
            if current_content and classe_atual and categoria_atual:
                texto_final = "\n".join(current_content)
                chunks.append({
                    "page_content": texto_final,
                    "metadata": {
                        "title": page_title,
                        "macro_stage": macro_stage,
                        "stage": progression_stage,
                        "class": classe_atual,
                        "category": categoria_atual
                    }
                })
            pass
        else:

            secao_atual = ""
            current_content = []  

            for line in linhas[1:]:
                if line.strip().startswith("[") and line.strip().endswith("]"):
                    if current_content and secao_atual:
                        texto_final = "\n".join(current_content)
                        chunks.append({"page_content": texto_final, 
                        "metadata": {"title": page_title, "section": secao_atual}})
                        current_content = []
                    texto_limpo = line.strip()[1:-1]
                    secao_atual = texto_limpo
                elif secao_atual:
                    current_content.append(line.strip())
                
            if current_content and secao_atual:
                texto_final = "\n".join(current_content)
                chunks.append({"page_content": texto_final, 
                "metadata": {"title": page_title, "section": secao_atual}})
                current_content = []

with open('chunks.json', 'w', encoding='utf-8') as f:
    json.dump(chunks, f, ensure_ascii=False, indent=4)

