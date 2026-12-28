import streamlit as st
import urllib.request
import json
import datetime

def _enviar_embed(payload):
    webhook_url = st.secrets.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        return

    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Chloe-Finance-Bot/1.0"
        },
        method="POST"
    )
    try:
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass

def registrar_feedback(indice, pergunta, resposta):
    escolha = st.session_state.get(f"fb_{indice}")
    if escolha is None:
        return

    voto = "Positivo 👍" if escolha == 1 else "Negativo 👎"
    cor = 0x2ecc71 if escolha == 1 else 0xe74c3c
    st.toast(f"Obrigado pelo feedback ({voto})!", icon="🙏")

    pergunta_curta = (pergunta[:900] + "...") if len(pergunta) > 900 else pergunta
    resposta_curta = (resposta[:900] + "...") if len(resposta) > 900 else resposta
    agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")

    payload = {
        "embeds": [
            {
                "title": f"Novo Feedback: {voto}",
                "color": cor,
                "fields": [
                    {"name": "Pergunta do usuário", "value": pergunta_curta or "(vazio)", "inline": False},
                    {"name": "Resposta da Chloe (início)", "value": resposta_curta or "(vazio)", "inline": False},
                ],
                "footer": {"text": f"Chloe QA • {agora}"}
            }
        ]
    }
    _enviar_embed(payload)

def enviar_comentario_discord(pergunta, resposta, comentario, voto="Comentário"):
    if not comentario.strip():
        return

    agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    payload = {
        "embeds": [
            {
                "title": f"💬 Novo Comentário de Feedback ({voto})",
                "color": 0x3498db,
                "fields": [
                    {"name": "Comentário do usuário", "value": comentario[:900], "inline": False},
                    {"name": "Pergunta original", "value": (pergunta[:500] + "...") if len(pergunta) > 500 else (pergunta or "(vazio)"), "inline": False},
                ],
                "footer": {"text": f"Chloe QA • {agora}"}
            }
        ]
    }
    _enviar_embed(payload)
