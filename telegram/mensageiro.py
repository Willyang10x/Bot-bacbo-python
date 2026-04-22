import os
import requests
from dotenv import load_dotenv

# Isto diz ao Python para ir ler o seu ficheiro .env escondido
load_dotenv()

# Vai buscar as chaves exatas que acabou de guardar
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def enviar_mensagem(texto):
    if not TOKEN or not CHAT_ID:
        print("⚠️ Erro: TOKEN ou CHAT_ID não encontrados no ficheiro .env!")
        return False
        
    # O URL mágico da API do Telegram que faz o envio direto
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    
    # O pacote de dados que vamos enviar
    payload = {
        "chat_id": CHAT_ID,
        "text": texto,
        "parse_mode": "Markdown" # Permite usar *negrito* e _itálico_ na mensagem
    }
    
    try:
        # Dispara a mensagem para os servidores do Telegram
        resposta = requests.post(url, json=payload)
        
        if resposta.status_code == 200:
            print("✅ Alerta enviado para o telemóvel com sucesso!")
            return True
        else:
            print(f"❌ O Telegram recusou a mensagem. Erro: {resposta.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ocorreu um erro ao tentar contactar o Telegram: {e}")
        return False

# Bloco de teste: só corre se executarmos este ficheiro diretamente
if __name__ == "__main__":
    print("📱 A testar a ligação ao Telegram...")
    mensagem_teste = "🤖 *Olá, Chefe!*\n\nA minha ligação está 100% operacional. Já estou pronto para enviar os sinais do Bac Bo!"
    
    enviar_mensagem(mensagem_teste)