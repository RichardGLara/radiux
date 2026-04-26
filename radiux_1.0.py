import requests
import vlc
import time
import os

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')
  
def buscar_radios(termo):
    url = f"https://de1.api.radio-browser.info/json/stations/byname/{termo}"
    try:
        response = requests.get(url, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Erro na busca: {e}")
        return []

def player_radio(estacao):
    instancia = vlc.Instance()
    player = instancia.media_player_new()
    media = instancia.media_new(estacao['url_resolved'])
    player.set_media(media)
    
    player.play()
    
    while True:
        limpar_tela()
        print("   _______ _______ ___ ___ _______ ®")
        print("  /  ____//  _   //  //  //  _   /")
        print(" /  /_  //  //  //      //  //  / Search")
        print("/______//______//__//__//______/ WebRadios")
        print(f"--- TOCANDO AGORA ---")
        print(f"Nome: {estacao['name']}")
        print(f"País: {estacao['country']}")
        print(f"Gênero: {estacao['tags']}")
        print(f"Codec: {estacao['codec']} | Bitrate: {estacao['bitrate']}kbps")
        print(f"----------------------")
        print("\n[V] Voltar para a lista | [N] Nova Busca | [S] Sair")
        
        opcao = input("\nEscolha uma opção: ").lower()
        
        if opcao == 'v':
            player.stop()
            return "voltar"
        elif opcao == 'n':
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
            print("   _______ _______ ___ ___ _______ ®")
            print("  /  ____//  _   //  //  //  _   /")
            print(" /  /_  //  //  //      //  //  / Search")
            print("/______//______//__//__//______/ WebRadios")
            print("=== BUSCA DE WEBRÁDIOS ===")
            termo = input("Digite o nome ou gênero da rádio: ")
            print("Buscando...")
            ultima_busca = buscar_radios(termo)
        
        limpar_tela()
        if not ultima_busca:
            print("   _______ _______ ___ ___ _______ ®")
            print("  /  ____//  _   //  //  //  _   /")
            print(" /  /_  //  //  //      //  //  / Search")
            print("/______//______//__//__//______/ WebRadios")
            print("")
            print("Nenhuma rádio encontrada.")
            input("Pressione Enter para tentar novamente...")
            ultima_busca = []
            continue

        print("   _______ _______ ___ ___ _______ ®")
        print("  /  ____//  _   //  //  //  _   /")
        print(" /  /_  //  //  //      //  //  / Search")
        print("/______//______//__//__//______/ WebRadios")
        print(f"--- RESULTADOS ---")
        for i, radio in enumerate(ultima_busca[:20]): # Limita a 20 resultados para não poluir
            print(f"[{i+1}] {radio['name'][:50]} ({radio['countrycode']})")
        
        print(f"------------------")
        print("[N] Nova Busca | [S] Sair")
        
        escolha = input("\nEscolha o número da rádio ou uma opção: ").lower()
        
        if escolha == 'n':
            ultima_busca = []
            continue
        elif escolha == 's':
            break
        elif escolha.isdigit():
            idx = int(escolha) - 1
            if 0 <= idx < len(ultima_busca):
                acao = player_radio(ultima_busca[idx])
                if acao == "nova":
                    ultima_busca = []
            else:
                print("Índice inválido!")
                time.sleep(1)
        else:
            print("Opção inválida!")
            time.sleep(1)

if __name__ == "__main__":
    menu_principal()
