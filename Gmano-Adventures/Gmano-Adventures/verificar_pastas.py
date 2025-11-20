import os
import pygame

# Inicializa pygame (só para carregar imagens se precisar testar)
pygame.init()

# Define a raiz do projeto (onde este script está)
RAIZ = os.path.dirname(os.path.abspath(__file__))
PASTA_IMG = os.path.join(RAIZ, "img")

print("-" * 50)
print(f"DIAGNÓSTICO DE IMAGENS - GEMANO ADVENTURES")
print("-" * 50)
print(f"Pasta Raiz detectada: {RAIZ}")
print(f"Pasta de Imagens esperada: {PASTA_IMG}")

if not os.path.exists(PASTA_IMG):
    print(f"\n[CRÍTICO] A pasta 'img' NÃO EXISTE na raiz!")
    print("Crie uma pasta chamada 'img' ao lado do main.py.")
    exit()
else:
    print(f"[OK] Pasta 'img' encontrada.")

# Lista de arquivos essenciais que o jogo pede
arquivos_para_checar = [
    # Player
    "player/player_waitr.png",
    "player/player_runningr1.png",
    "player/player_jumpingr1.png",
    
    # Inimigos
    "enemies/menina.png",
    "enemies/bandido.png",
    "enemies/carro.png",
    "enemies/banana.png",
    "enemies/cobra.png",
    "enemies/pitbull.png",
    "enemies/boss_pitbull.png",
    
    # Cenário
    "calcada.png",
    "terra.png",
    "bg_caxias.png",
    "bg_floresta.png",
    "level1_van/van_view.png"
]

print("\n--- VERIFICANDO ARQUIVOS ---")

arquivos_faltando = 0

for arquivo_relativo in arquivos_para_checar:
    caminho_completo = os.path.join(PASTA_IMG, arquivo_relativo)
    
    # Verifica se o arquivo existe
    if os.path.exists(caminho_completo):
        # Verifica se é um arquivo válido (não é pasta)
        if os.path.isfile(caminho_completo):
            print(f"[OK] Encontrado: {arquivo_relativo}")
        else:
            print(f"[ERRO] '{arquivo_relativo}' existe mas é uma PASTA, não um arquivo!")
            arquivos_faltando += 1
    else:
        # Tenta achar arquivos com nomes parecidos (ex: .png.png)
        pasta = os.path.dirname(caminho_completo)
        nome_arquivo = os.path.basename(caminho_completo)
        print(f"[FALHOU] Não encontrado: {arquivo_relativo}")
        
        # Ajuda extra: lista o que tem na pasta para ver se o nome está errado
        if os.path.exists(pasta):
            conteudo = os.listdir(pasta)
            sugestao = None
            for item in conteudo:
                # Procura algo parecido (ignora maiusculas/minusculas)
                if item.lower() == nome_arquivo.lower():
                    print(f"    -> AVISO: Você tem um arquivo '{item}'. O Python difere maiúsculas de minúsculas!")
                elif item.startswith(nome_arquivo.split('.')[0]):
                    print(f"    -> DICA: Encontrei '{item}'. Será que é esse?")
        else:
             print(f"    -> A pasta '{os.path.dirname(arquivo_relativo)}' nem existe dentro de 'img'!")
        
        arquivos_faltando += 1

print("-" * 50)
if arquivos_faltando == 0:
    print("SUCESSO! Todos os arquivos essenciais foram encontrados.")
    print("Se as imagens ainda não aparecem, reinicie o VS Code.")
else:
    print(f"PROBLEMA: Faltam {arquivos_faltando} arquivos.")
    print("O jogo vai usar retângulos coloridos no lugar deles.")
print("-" * 50)