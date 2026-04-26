import requests
import vlc
import time
import os
import sys
import tty
import termios

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def exibir_logo():
    print("\033[33m   _______ _______ ___  ___ _______ ®")
    print("  /  ____//  _   //  /_/  //  _   /")
    print(" /  /_  //  //  //  __   //  //  / Search")
    print("/______//______//__/ /__//______/ WebRadios\033[0m")
    print("\033[31m-\033[0m" * 42)

def getch():
    """Lê um caractere do teclado sem precisar de Enter (Linux/macOS)"""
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
    params = {'hidebroken': 'true', 'limit': 50} 
    try:
        response = requests.get(url, params=params, timeout=10)
        return response.json()
    except Exception as e:
        print(f"\033[31mErro na busca: {e}\033[0m")
        return []

def player_radio(estacao):
    instancia = vlc.Instance()
    player = instancia.media_player_new()
    
    url = estacao.get('url_resolved') or estacao.get('url')
    if not url:
        print("\033[31mErro: URL da rádio não encontrada.\033[0m")
        time.sleep(2)
        return "voltar"

    media = instancia.media_new(url)
    player.set_media(media)
    player.play()
    
    ultima_faixa = "Carregando informações..."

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
            vlc.State.Error: "ERRO NA REPRODUÇÃO"
        }.get(vlc_state, "CONECTANDO...")
        
        print(f"\033[34m--- {status} ---\033[0m")
        print(f"Rádio:  \033[33m{estacao['name']}\033[0m")
        print(f"País:   {estacao.get('country', 'N/A')}")
        print(f"Gênero: {estacao.get('tags', 'N/A')}")
        print(f"Codec:  {estacao.get('codec', '?')} | {estacao.get('bitrate', '?')}kbps")
        print(f"------------------------------------------")
        print(f"OUVINDO AGORA: \033[33m{ultima_faixa}\033[0m")
        print(f"------------------------------------------")
        print("\n\033[31m[P]\033[0mPausar/Play \033[31m[V]\033[0mVoltar \033[31m[Q]\033[0mNova Busca \033[31m[S]\033[0mSair")
        #print("\n(Aguardando comando...)")
        
        # Captura a tecla instantaneamente
        opcao = getch().lower()
        
        if opcao == 'p':
            player.pause()
        elif opcao == 'v':
            player.stop()
            return "voltar"
        elif opcao == 'q':
            player.stop()
            return "nova"
        elif opcao == 's':
            player.stop()
            exit()

def menu_principal():
    ultima_busca = []
    
    while True:
        if not ultima_busca:
            limpar_tela()
            exibir_logo()
            print("\033[31m=== BUSCA DE WEBRADIOS ===\033[0m")
            # Para a busca, ainda precisamos do input/enter por ser uma frase
            termo = input("Digite o nome ou gênero da rádio: ").strip()
            if not termo: continue
            
            print("Buscando...")
            ultima_busca = buscar_radios(termo)
        
        limpar_tela()
        exibir_logo()
        
        if not ultima_busca:
            print("\033[31m\nNenhuma rádio encontrada para este termo.\033[0m")
            input("\nPressione Enter para tentar novamente...")
            ultima_busca = []
            continue

        print(f"\033[34--- RESULTADOS ---\033[0m")
        for i, radio in enumerate(ultima_busca[:15]): # Reduzi para 15 para caber melhor
            nome = radio['name'][:40]
            pais = radio.get('countrycode', '??')
            print(f"[{chr(97+i)}] {nome:<40} [{pais}]") # Usa letras a, b, c... para seleção rápida
        
        print(f"------------------")
        print("\033[31m[Q]\033[0mNova Busca \033[31m[S]\033[0mSair")
        print("\nEscolha a letra da rádio ou opção:")
        
        escolha = getch().lower()
        
        if escolha == 'q':
            ultima_busca = []
        elif escolha == 's':
            break
        else:
            # Converte a letra de volta para o índice da lista (a=0, b=1...)
            idx = ord(escolha) - 97
            if 0 <= idx < len(ultima_busca[:15]):
                acao = player_radio(ultima_busca[idx])
                if acao == "nova":
                    ultima_busca = []

if __name__ == "__main__":
    menu_principal()