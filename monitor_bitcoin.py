# ============================================================
# MONITOR BITCOIN — ALERTA DE PREÇO (US$ 30.000 / US$ 50.000)
# ============================================================
import json
import os
import urllib.request
from datetime import datetime

# ============================================================
# CONFIGURAÇÕES
# ============================================================
ALERTA_BAIXO = 30000.00   # Avisar se chegar a US$ 30.000
ALERTA_ALTO  = 50000.00   # Avisar se chegar a US$ 50.000

REMETENTE = "gabrielcapote@gmail.com"
DESTINATARIO = "gabrielcapote@gmail.com"

BREVO_API_KEY = os.environ.get("BREVO_API_KEY")
if not BREVO_API_KEY:
    print("ERRO: variável BREVO_API_KEY não encontrada.")
    raise SystemExit(1)

# ============================================================
# BUSCAR PREÇO DO BITCOIN (CoinGecko API pública)
# ============================================================
def buscar_preco_btc():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
            return dados["bitcoin"]["usd"]
    except Exception as erro:
        print(f"Erro ao buscar preço: {erro}")
        return None

# ============================================================
# ENVIAR E-MAIL VIA BREVO
# ============================================================
def enviar_email(preco):
    linhas = [
        "🚨 MONITOR BITCOIN — ALERTA DE PREÇO",
        f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"Preço atual: US$ {preco:,.2f}",
        "",
        f"O Bitcoin atingiu a faixa de alerta configurada (US$ {ALERTA_BAIXO:,.0f} ou US$ {ALERTA_ALTO:,.0f}).",
    ]

    payload = {
        "sender": {"name": "Monitor Bitcoin", "email": REMETENTE},
        "to": [{"email": DESTINATARIO}],
        "subject": f"🚨 BITCOIN: US$ {preco:,.2f}",
        "textContent": "\n".join(linhas),
    }

    dados = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    requisicao = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=dados,
        headers={
            "accept": "application/json",
            "api-key": BREVO_API_KEY,
            "content-type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(requisicao, timeout=25) as resposta:
            return resposta.status in (200, 201, 202)
    except Exception as erro:
        print(f"Erro ao enviar e-mail: {erro}")
        return False

# ============================================================
# EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    print("Monitor Bitcoin — execução agendada")
    print(f"Alertas configurados: US$ {ALERTA_BAIXO:,.0f} / US$ {ALERTA_ALTO:,.0f}")

    preco = buscar_preco_btc()

    if preco is None:
        print("Não foi possível obter o preço do Bitcoin.")
        raise SystemExit(1)

    print(f"Preço atual do Bitcoin: US$ {preco:,.2f}")

    # Verifica se o preço está na faixa de alerta
    if preco <= ALERTA_BAIXO or preco >= ALERTA_ALTO:
        print("Preço dentro da faixa de alerta! Enviando e-mail...")
        if enviar_email(preco):
            print("E-mail enviado com sucesso.")
        else:
            print("Falha no envio do e-mail.")
            raise SystemExit(1)
    else:
        print("Preço fora da faixa de alerta. Nenhum e-mail enviado.")
