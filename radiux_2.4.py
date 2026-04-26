#importando bibliotecas
import requests
import vlc
import time
import os
import sys
import tty
import termios

#função para limpar a tela
def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

#função para exibir logomarca
def exibir_logo():
    print("\033[31m   _______ _______ ___ ___ _______ ®")
    print("  /  ____//  _   //  //  //  _   /")
    print(" /  /_  //  //  //  _   //  //  / Search")
    print("/______//______//__//__//______/ WebRadios\033[0m")
    print("\033[33m(Python Inside)\033[0m")
    print("-" * 65)

#função que aguarda um digito do telado
def getch():
    """Lê um caractere do teclado instantaneamente no Linux/macOS"""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch


def buscar_radios(termo):
    url = f"https://de1.api.radio-browser.info/json/stations/byname/{termo}"
    params = {'hidebroken': 'true', 'limit': 100} 
    try:
        response = requests.get(url, params=params, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Erro na busca: {e}")
        return []

def player_radio(estacao):
    instancia = vlc.Instance()
    player = instancia.media_player_new()
    
    url = estacao.get('url_resolved') or estacao.get('url')
    if not url:
        return "voltar"

    media = instancia.media_new(url)
    player.set_media(media)
    player.play()
    
    ultima_faixa = "Carregando metadados..."

    while True:
        meta = media.get_meta(vlc.Meta.NowPlaying)
        if meta:
            ultima_faixa = meta

        limpar_tela()
        exibir_logo()
        
        vlc_state = player.get_state()
        status = {
            vlc.State.Playing: "TOCANDO",
            vlc.State.Paused: "PAUSADO",
            vlc.State.Buffering: "CARREGANDO...",
        }.get(vlc_state, "CONECTANDO...")
        
        print(f"--- {status} ---")
        print(f"Rádio:  {estacao['name']}")
        print(f"País:   {estacao.get('country', 'N/A')}")
        print(f"Gênero: {estacao.get('tags', 'N/A')}")
        print(f"Codec:  {estacao.get('codec', '?')} | {estacao.get('bitrate', '?')}kbps")
        print(f"-----------------------------------------------------------------")
        print(f"OUVINDO AGORA: \033[1;32m{ultima_faixa}\033[0m")
        print(f"-----------------------------------------------------------------")
        print("\n\033[31m[>]\033[0mPausar/Play  \033[31m[<]\033[0mVoltar  \033[31m[?]\033[0mNova Busca  \033[31m[:]\033[0mSair")
        
        opcao = getch().lower()
        if opcao == '>': player.pause()
        elif opcao == '<': player.stop(); return "voltar"
        elif opcao == '?': player.stop(); return "nova"
        elif opcao == ':': player.stop(); exit()

def menu_principal():
    ultima_busca = []
    
    while True:
        if not ultima_busca:
            limpar_tela()
            exibir_logo()
            print("=== BUSCA DE WEBRÁDIOS ===")
            termo = input("Digite o nome ou gênero: ").strip()
            if not termo: continue
            ultima_busca = buscar_radios(termo)
        
        limpar_tela()
        exibir_logo()
        
        if not ultima_busca:
            print("\nNenhuma rádio encontrada.")
            input("\nEnter para tentar novamente...")
            ultima_busca = []
            continue

        radios_exibir = ultima_busca[:26]
        metade = (len(radios_exibir) + 1) // 2
        
        #print(f"{'--- COLUNA A (a-m) ---':<33} {'--- COLUNA B (n-z) ---'}")
        for i in range(metade):
            # Coluna 1
            r1 = radios_exibir[i]
            letra1 = chr(97 + i)
            pais1 = r1.get('countrycode', '??')
            col1 = f"\033[31m[{letra1}]\033[0m {r1['name'][:20]} \033[33m({pais1})\033[0m"
            
            # Coluna 2
            col2 = ""
            if i + metade < len(radios_exibir):
                r2 = radios_exibir[i + metade]
                letra2 = chr(97 + i + metade)
                pais2 = r2.get('countrycode', '??')
                col2 = f"\033[31m[{letra2}]\033[0m {r2['name'][:20]} \033[33m({pais2})\033[0m"
            
            print(f"{col1:<50} {col2}")
        
        print("-" * 65)
        print("\033[31m[?]\033[0mNova Busca  \033[31m[:]\033[0mSair")
        
        escolha = getch().lower()
        
        if escolha == '?':
            ultima_busca = []
        elif escolha == ':':
            break
        elif 'a' <= escolha <= 'z':
            idx = ord(escolha) - 97
            if idx < len(radios_exibir):
                acao = player_radio(radios_exibir[idx])
                if acao == "nova": ultima_busca = []

if __name__ == "__main__":
    menu_principal()