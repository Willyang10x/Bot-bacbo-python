import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from telegram.mensageiro import enviar_mensagem

# ---------------------------------------------------------
# 1. OS OLHOS: VARREDURA PROFUNDA DE PRECISÃO
# ---------------------------------------------------------
def varredura_profunda(driver):
    try:
        container = driver.find_element(By.CSS_SELECTOR, "[data-role='bead-road']")
        bolinhas = container.find_elements(By.CSS_SELECTOR, "svg[data-type='roadItem']")
        
        if len(bolinhas) > 0:
            bolinhas_validas = []
            for b in bolinhas:
                try:
                    if b.get_attribute("name") or b.find_elements(By.TAG_NAME, "text"):
                        bolinhas_validas.append(b)
                except:
                    pass

            bolinhas_ordenadas = sorted(
                bolinhas_validas,
                key=lambda b: (
                    int(b.find_element(By.XPATH, "..").get_attribute("data-x") or 0),
                    int(b.find_element(By.XPATH, "..").get_attribute("data-y") or 0)
                )
            )
            return bolinhas_ordenadas
    except:
        pass

    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    for i in range(len(iframes)):
        try:
            driver.switch_to.frame(i)
            encontrados = varredura_profunda(driver)
            if encontrados: return encontrados
            driver.switch_to.parent_frame()
        except:
            try: driver.switch_to.parent_frame()
            except: pass
            continue
            
    return []

# ---------------------------------------------------------
# 2. O CÉREBRO: ESTRATÉGIA + GERENCIADOR DE GALE
# ---------------------------------------------------------
def analisar_estrategia(resultados, qtd_anterior, estado):
    total_atual = len(resultados)
    
    if total_atual <= qtd_anterior:
        return qtd_anterior, estado

    print(f"⏳ Nova rodada detetada ({total_atual}). A estabilizar leitura...")
    time.sleep(3) 
    
    historico_limpo = []
    for r in resultados:
        try:
            texto_elementos = r.find_elements(By.TAG_NAME, "text")
            if len(texto_elementos) > 0:
                letra = texto_elementos[0].get_attribute("innerHTML")
                if "P" in letra: historico_limpo.append("AZUL")
                elif "B" in letra: historico_limpo.append("VERMELHO")
                elif "T" in letra: historico_limpo.append("EMPATE")
                continue
                
            nome = r.get_attribute("name")
            if nome:
                if "Player" in nome and "Tie" not in nome: historico_limpo.append("AZUL")
                elif "Banker" in nome and "Tie" not in nome: historico_limpo.append("VERMELHO")
                elif "Tie" in nome: historico_limpo.append("EMPATE")
        except:
            continue

    ultima_cor = historico_limpo[-1] if historico_limpo else None
    hist_sem_empate = [cor for cor in historico_limpo if cor != "EMPATE"]

    # ========================================================
    # FASE A: CONFERÊNCIA DE SINAL (GREEN, GALE OU RED)
    # ========================================================
    if estado['sinal_ativo'] is not None:
        alvo = estado['sinal_ativo']
        print(f"🎯 A verificar aposta no {alvo}... Saiu: {ultima_cor}")
        
        if ultima_cor == alvo:
            enviar_mensagem(f"✅ *GREEN!* Lucro garantido no {alvo}! 🤑")
            estado['sinal_ativo'] = None
            estado['gale_atual'] = 0
            
        elif ultima_cor == "EMPATE":
            enviar_mensagem("🤝 *EMPATE!* A proteção salvou a aposta. Volte o valor inicial. 💸")
            # No empate, normalmente repete-se a mesma entrada sem aumentar a mão
            
        else:
            # ERROU A COR, HORA DO MARTINGALE
            estado['gale_atual'] += 1
            if estado['gale_atual'] == 1:
                enviar_mensagem(f"⚠️ *GALE 1* -> Dobre a aposta no *{alvo}* 🔄")
            elif estado['gale_atual'] == 2:
                enviar_mensagem(f"⚠️ *GALE 2* -> Última tentativa no *{alvo}* 🔄")
            else:
                enviar_mensagem("❌ *RED!* A onda quebrou. Assumimos a perda e vamos buscar o próximo padrão. 🛑")
                estado['sinal_ativo'] = None
                estado['gale_atual'] = 0
                
        # Se estamos no meio de uma aposta (Gale), não procuramos sinais novos ainda
        if estado['sinal_ativo'] is not None:
            return total_atual, estado

    # ========================================================
    # FASE B: PROCURAR NOVO PADRÃO (SURF OU PING-PONG)
    # ========================================================
    ultimos_4 = hist_sem_empate[-4:]
    
    if len(ultimos_4) == 4:
        if ultimos_4[-3:] == ['AZUL', 'AZUL', 'AZUL']:
            enviar_mensagem("🌊 *ONDA AZUL* 🌊\n👉 Entrar no *AZUL* 🔵\n🛡 Proteção no Empate!")
            estado['sinal_ativo'] = "AZUL"
            
        elif ultimos_4[-3:] == ['VERMELHO', 'VERMELHO', 'VERMELHO']:
            enviar_mensagem("🌊 *ONDA VERMELHA* 🌊\n👉 Entrar no *VERMELHO* 🔴\n🛡 Proteção no Empate!")
            estado['sinal_ativo'] = "VERMELHO"

        elif ultimos_4 == ['VERMELHO', 'AZUL', 'VERMELHO', 'AZUL']:
            enviar_mensagem("🏓 *PING-PONG DETETADO* 🏓\n👉 Entrar no *VERMELHO* 🔴\n🛡 Proteção no Empate!")
            estado['sinal_ativo'] = "VERMELHO"

        elif ultimos_4 == ['AZUL', 'VERMELHO', 'AZUL', 'VERMELHO']:
            enviar_mensagem("🏓 *PING-PONG DETETADO* 🏓\n👉 Entrar no *AZUL* 🔵\n🛡 Proteção no Empate!")
            estado['sinal_ativo'] = "AZUL"

    return total_atual, estado

# ---------------------------------------------------------
# 3. O MOTOR: EXECUÇÃO PRINCIPAL
# ---------------------------------------------------------
def iniciar_bot():
    print("🤖 Bot Bac Bo Betano v6.0 - Sistema de Gestão e Gale")
    options = uc.ChromeOptions()
    import os # Adicione isto no topo do ficheiro, se ainda não tiver

    # Isto cria a pasta 'perfil_chrome' automaticamente dentro da pasta do seu bot,
    # independentemente do computador onde estiver a rodar.
    caminho_perfil = os.path.join(os.getcwd(), "perfil_chrome")
    options.add_argument(f"--user-data-dir={caminho_perfil}")
    
    driver = uc.Chrome(options=options, version_main=147)
    driver.get("https://www.betano.bet.br/casino/live/games/bac-bo-ao-vivo/12352/tables/")
    
    try:
        print("\n" + "="*50)
        print("🕒 TEMPO DE PREPARAÇÃO (40 SEG)")
        print("="*50)
        time.sleep(40)
        
        enviar_mensagem("✅ *Bot Online!* Sistema de gestão de banca e análise de Surf/Ping-Pong ativado.")
        
        qtd_bolinhas = 0
        # O bot agora tem uma "Memória" para gerir o seu dinheiro
        estado_bot = {'sinal_ativo': None, 'gale_atual': 0} 
        
        while True:
            driver.switch_to.default_content()
            resultados_atuais = varredura_profunda(driver)
            
            if resultados_atuais:
                qtd_bolinhas, estado_bot = analisar_estrategia(resultados_atuais, qtd_bolinhas, estado_bot)
            else:
                print("⚠️ A procurar a mesa...", end="\r")

            time.sleep(random.uniform(7.0, 11.0))

    except Exception as e:
        print(f"\n❌ Erro: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    iniciar_bot()