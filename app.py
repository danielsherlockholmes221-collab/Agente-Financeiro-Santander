def enviar_comentario_discord(pergunta, resposta, comentario, voto="Comentário"):
    if not comentario.strip():
        return

    webhook_url = st.secrets.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        return

    agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    cor = 0x3498db  # Azul para comentário

    payload = {
        "embeds": [
            {
                "title": f"💬 Novo Comentário de Feedback ({voto})",
                "color": cor,
                "fields": [
                    {"name": "Comentário do usuário", "value": comentario[:900], "inline": False},
                    {"name": "Pergunta original", "value": (pergunta[:500] + "...") if len(pergunta) > 500 else (pergunta or "(vazio)"), "inline": False},
                ],
                "footer": {"text": f"Chloe QA • {agora}"}
            }
        ]
    }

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
