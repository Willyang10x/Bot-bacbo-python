import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

def varredura_profunda(driver, nivel=0):
    # 1. Tenta achar as bolinhas neste andar atual
    resultados = driver.find_elements(By.CSS_SELECTOR, "svg[data-type='roadItem']")
    if len(resultados) > 0:
        return resultados
    
    # 2. Se não achou, procura todas as portas (iframes) deste andar
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    for i in range(len(iframes)):
        try:
            # Entra na porta
            driver.switch_to.frame(i)
            # Chama a si mesmo para procurar no andar de baixo (Recursividade)
            encontrados = varredura_profunda(driver, nivel + 1)
            
            if len(encontrados) > 0:
                return encontrados # Achou lá no fundo, traz a resposta de volta!
                
            # Se a porta deu num beco sem saída, volta um andar para cima e testa a próxima
            driver.switch_to.parent_frame()
        except Exception:
            # Se o navegador der erro de segurança ao olhar uma porta, apenas volta
            driver.switch_to.parent_frame()
            continue
            
    return [] # Não achou em lugar nenhum deste lado

def iniciar_leitura():
    print("🤖 A iniciar o Chrome (Modo Stealth/Varredura Profunda)...")
    options = uc.ChromeOptions()
    import os # Adicione isto no topo do ficheiro, se ainda não tiver

    # Isto cria a pasta 'perfil_chrome' automaticamente dentro da pasta do seu bot,
    # independentemente do computador onde estiver a rodar.
    caminho_perfil = os.path.join(os.getcwd(), "perfil_chrome")
    options.add_argument(f"--user-data-dir={caminho_perfil}")
    
    driver = uc.Chrome(options=options, version_main=147)
    url = "https://www.betano.bet.br/casino/live/games/bac-bo-ao-vivo/12352/tables/"
    driver.get(url)
    
    try:
        print("\n" + "="*50)
        print("🚨 TEMPO DE PREPARAÇÃO: 40 SEGUNDOS 🚨")
        print("1. Aguarde a página carregar.")
        print("2. Entre na mesa do Bac Bo.")
        print("3. Como você tem saldo, o caminho ficará livre!")
        print("="*50 + "\n")
        
        for i in range(40, 0, -1):
            print(f"⏳ O Radar será ligado em: {i} segundos... ", end="\r")
            time.sleep(1)
            
        print("\n\n📡 Radar ATIVADO! Iniciando mergulho nos Iframes...")
        
        tentativas = 0
        achou = False
        
        while tentativas < 30:
            print(f"🔎 Varredura {tentativas + 1}/30...")
            
            # Vai para a superfície do site e manda o escafandrista descer
            driver.switch_to.default_content()
            resultados = varredura_profunda(driver)
            
            if len(resultados) > 0:
                print("\n✅ BINGO! Chegamos ao núcleo do jogo.")
                print(f"🎉 Encontrados {len(resultados)} resultados no histórico!")
                print("-" * 30)
                for elemento in resultados[-5:]:
                    print(f"🎲 Resultado capturado: {elemento.get_attribute('name')}")
                print("-" * 30)
                achou = True
                break 
            else:
                time.sleep(5)
                tentativas += 1
        
        if not achou:
            print("⚠️ Fim das tentativas. Não encontrei o núcleo.")

    except Exception as e:
        print(f"❌ Ocorreu um erro: {e}")

    finally:
        print("\n⏸️ Fechando o navegador em 30 segundos...")
        time.sleep(30)
        driver.quit()

if __name__ == "__main__":
    iniciar_leitura()