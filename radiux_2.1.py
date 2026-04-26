import requests
import vlc
import time
import os

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def exibir_logo():
    print("   _______ _______ ___ ___ _______ ®")
    print("  /  ____//  _   //  //  //  _   /")
    print(" /  /_  //  //  //      //  //  / Search")
    print("/______//______//__//__//______/ WebRadios")
    print("-" * 42)

def buscar_radios(termo):
    url = f"https://de1.api.radio-browser.info/json/stations/byname/{termo}"
    params = {'hidebroken': 'true', 'limit': 50} 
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
        print("Erro: URL da rádio não encontrada.")
        time.sleep(2)
        return "voltar"

    media = instancia.media_new(url)
    player.set_media(media)
    player.play()
    
    ultima_faixa = "Carregando informações..."

    while True:
        # Atualiza metadados
        meta = media.get_meta(vlc.Meta.NowPlaying)
        if meta:
            ultima_faixa = meta

        limpar_tela()
        exibir_logo()
        
        # Lógica de Status aprimorada
        vlc_state = player.get_state()
        if vlc_state == vlc.State.Playing:
            status = "TOCANDO"
        elif vlc_state == vlc.State.Paused:
            status = "PAUSADO"
        elif vlc_state == vlc.State.Buffering:
            status = "CARREGANDO..."
        else:
            status = "CONECTANDO..."
        
        print(f"--- {status} ---")
        print(f"Rádio:  {estacao['name']}")
        print(f"País:   {estacao.get('country', 'N/A')}")
        print(f"Gênero: {estacao.get('tags', 'N/A')}")
        print(f"Codec:  {estacao.get('codec', '?')} | {estacao.get('bitrate', '?')}kbps")
        print(f"------------------------------------------")
        print(f"OUVINDO AGORA: \033[1;32m{ultima_faixa}\033[0m")
        print(f"------------------------------------------")
        print("\n[P] Pausar/Play | [V] Voltar | [N] Nova Busca | [S] Sair")
        
        opcao = input("\nEscolha uma opção: ").lower()
        
        if opcao == 'p':
            player.pause() # Alterna entre Pause e Play
        elif opcao == 'v':
            player.stop()
            return "voltar"
        elif opcao == 'n':
            player.stop()
            return "nova"
        elif opcao == 's':
            player.stop()
            exit()
        else:
            continue

def menu_principal():
    ultima_busca = []
    
    while True:
        if not ultima_busca:
            limpar_tela()
            exibir_logo()
            print("=== BUSCA DE WEBRÁDIOS ===")
            termo = input("Digite o nome ou gênero da rádio: ").strip()
            if not termo: continue
            
            print("Buscando...")
            ultima_busca = buscar_radios(termo)
        
        limpar_tela()
        exibir_logo()
        
        if not ultima_busca:
            print("\nNenhuma rádio encontrada para este termo.")
            input("\nPressione Enter para tentar novamente...")
            ultima_busca = []
            continue

        print(f"--- RESULTADOS ---")
        for i, radio in enumerate(ultima_busca[:20]):
            nome = radio['name'][:40]
            pais = radio.get('countrycode', '??')
            print(f"[{i+1:2}] {nome:<40} [{pais}]")
        
        print(f"------------------")
        print("[N] Nova Busca | [S] Sair")
        
        escolha = input("\nEscolha o número ou opção: ").lower()
        
        if escolha == 'n':
            ultima_busca = []
        elif escolha == 's':
            break
        elif escolha.isdigit():
            idx = int(escolha) - 1
            if 0 <= idx < len(ultima_busca):
                acao = player_radio(ultima_busca[idx])
                if acao == "nova":
                    ultima_busca = []
            else:
                print("Número inválido!")
                time.sleep(1)
        else:
            print("Comando inválido!")
            time.sleep(1)

if __name__ == "__main__":
    menu_principal()