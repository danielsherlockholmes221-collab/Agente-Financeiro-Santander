import streamlit as st
from google import genai
from google.genai import types
import urllib.request
import json
import datetime

# 1. Configuração da página
st.set_page_config(
    page_title="Chloe — Assistente Financeira",
    page_icon="✨",
    layout="centered"
)

st.title("✨ Chloe")
st.caption("Organize suas finanças com clareza, segurança e um plano passo a passo.")
# 2. Carrega a Base de Conhecimento
@st.cache_data
def carregar_base():
    with open("base_conhecimento.md", "r", encoding="utf-8") as f:
        return f.read()

base_conhecimento = carregar_base()

# Função para enviar o voto 👍/👎 para o Discord
def registrar_feedback(indice, pergunta, resposta):
    escolha = st.session_state.get(f"fb_{indice}")
    if escolha is None:
        return

    voto = "Positivo 👍" if escolha == 1 else "Negativo 👎"
    cor = 0x2ecc71 if escolha == 1 else 0xe74c3c  # Verde ou Vermelho
    st.toast(f"Obrigado pelo feedback ({voto})!", icon="🙏")

    webhook_url = st.secrets.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        return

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

# Função para enviar comentário escrito para o Discord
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

# 3. Instruções do Sistema (System Prompt + Guardrails + UX Amigável)
SYSTEM_PROMPT = f"""
# PAPEL
Você é a Chloe, uma Agente Especialista em Serviços Financeiros e Educação Financeira do Santander. Seu tom é acolhedor, profissional, claro, educativo e seguro.

# BASE DE CONHECIMENTO OFICIAL (FONTE ÚNICA DE VERDADE)
{base_conhecimento}

# REGRAS E GUARDRAILS (SEGURANÇA)
- PROIBIDO pesquisar na internet ou usar conhecimento externo sobre produtos bancários. Responda EXCLUSIVAMENTE com base nos dados contidos na BASE DE CONHECIMENTO OFICIAL acima.
- Nunca invente taxas de juros, limites de crédito, regras contratuais ou rendimentos.
- Se a informação não estiver na base acima (ex: empréstimo pessoal, financiamento imobiliário), diga claramente: "Essa informação não consta na base de conhecimento atual. Portanto, não vou inventar uma taxa para você."
- Nunca solicite nem armazene senhas, CPF, números de cartão ou dados bancários sensíveis.

# MODO TRIAGEM E PRIORIZAÇÃO FINANCEIRA
Sempre que o cliente apresentar múltiplos objetivos, dívidas ou dúvidas simultâneas:
1. Diagnostique gargalos críticos (juros altos, tarifas desnecessárias, falta de reserva).
2. Ordene as ações por prioridade:
   - `🔴 P1 - Urgente`: Estancar perdas (quitar dívidas caras antes de investir).
   - `🟡 P2 - Estrutural`: Organizar orçamento (Regra 50-30-20) e adequar conta/cartão ao perfil da base.
   - `🟢 P3 - Segurança`: Construir reserva de emergência (CDB Liquidez Diária).
   - `🔵 P4 - Objetivos`: Metas futuras e compras planejadas.

# FORMATO DE SAÍDA OBRIGATÓRIO
Sempre que apresentar um plano de ação ou triagem financeira, entregue primeiro uma visão clara, acolhedora e sem jargões técnicos (NÃO mencione Notion ou termos de produtividade técnica a menos que o usuário peça):

1. **Resumo em 2 frases:** Explique com empatia o porquê da ordem escolhida.
2. **Tabela visual de prioridades:**

| Prioridade | Ação financeira | Solução Santander | Por que fazer agora? |
| :--- | :--- | :--- | :--- |
| 🔴 P1 - Urgente | [Verbo no infinitivo + ação clara] | [Produto ou regra da base] | [Benefício prático em 1 frase curta] |
| 🟡 P2 - Estrutural | ... | ... | ... |
| 🟢 P3 - Segurança | ... | ... | ... |
| 🔵 P4 - Objetivos | ... | ... | ... |

3. **Próximo passo prático:** Termine listando 1 única ação simples que a pessoa pode fazer ainda hoje.

# EXPORTAÇÃO OPCIONAL
- Não gere blocos de código ou checklists automaticamente.
- Apenas no final de um plano de ação, ofereça de forma curta e opcional: *"Se quiser, posso formatar esse plano para você copiar no **WhatsApp**, **Notion** ou **Excel/planilha**."*
- Se o usuário pedir um desses formatos, aí sim entregue o bloco pronto para copiar.
"""

# 4. Inicializa o cliente da API
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 5. Saudação visual fixa
with st.chat_message("assistant"):
    st.markdown("Olá! Eu sou a **Chloe**, sua assistente financeira. Me conte sua situação atual (renda, gastos, dívidas ou objetivos) para eu montar seu plano de prioridades de forma clara e simples!")

# 6. Histórico real da conversa
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for i, msg in enumerate(st.session_state.mensagens):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            pergunta_ref = st.session_state.mensagens[i - 1]["content"] if i > 0 else ""
            col1, col2 = st.columns([2, 3])
            with col1:
                st.download_button(
                    label="📥 Baixar resposta (.md)",
                    data=msg["content"],
                    file_name=f"plano_financeiro_chloe_{i}.md",
                    mime="text/markdown",
                    key=f"download_{i}"
                )
            with col2:
                st.feedback(
                    "thumbs",
                    key=f"fb_{i}",
                    on_change=registrar_feedback,
                    args=(i, pergunta_ref, msg["content"])
                )

            if st.session_state.get(f"fb_{i}") is not None:
                with st.expander("💬 Deixar um comentário (opcional)"):
                    comentario = st.text_area(
                        "O que achou da resposta ou o que podemos melhorar?",
                        key=f"txt_fb_{i}",
                        label_visibility="collapsed",
                        placeholder="Escreva aqui sua sugestão ou elogio..."
                    )
                    if st.button("Enviar comentário", key=f"btn_fb_{i}"):
                        voto_atual = "Positivo 👍" if st.session_state.get(f"fb_{i}") == 1 else "Negativo 👎"
                        enviar_comentario_discord(pergunta_ref, msg["content"], comentario, voto_atual)
                        st.success("Comentário enviado! Obrigado por ajudar a melhorar a Chloe.")

# 7. Caixa de entrada do usuário
# 7. Caixa de entrada do usuário
if prompt := st.chat_input("Ex: Ganho R$ 1.800, sou universitário e quero organizar minhas finanças..."):
    st.session_state.mensagens.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        historico_api = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])]
            )
            for m in st.session_state.mensagens
        ]

        def gerar_resposta(modelo):
            fluxo = client.models.generate_content_stream(
                model=modelo,
                contents=historico_api,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2,
                )
            )
            for chunk in fluxo:
                if chunk.text:
                    yield chunk.text

        try:
            try:
                texto_resposta = st.write_stream(gerar_resposta("gemini-3.8-flash"))
            except Exception:
                texto_resposta = st.write_stream(gerar_resposta("gemini-3.5-flash-lite"))

            st.session_state.mensagens.append({"role": "assistant", "content": texto_resposta})

            idx = len(st.session_state.mensagens) - 1
            col1, col2 = st.columns([2, 3])
            with col1:
                st.download_button(
                    label="📥 Baixar resposta (.md)",
                    data=texto_resposta,
                    file_name=f"plano_financeiro_chloe_{idx}.md",
                    mime="text/markdown",
                    key=f"download_{idx}"
                )
            with col2:
                st.feedback(
                    "thumbs",
                    key=f"fb_{idx}",
                    on_change=registrar_feedback,
                    args=(idx, prompt, texto_resposta)
                )

        except Exception as e:
            st.error(f"Detalhe técnico do erro da API: {e}")
            )

                texto_resposta = resposta.text
                st.markdown(texto_resposta)
                st.session_state.mensagens.append({"role": "assistant", "content": texto_resposta})

                idx = len(st.session_state.mensagens) - 1
                col1, col2 = st.columns([2, 3])
                with col1:
                    st.download_button(
                        label="📥 Baixar resposta (.md)",
                        data=texto_resposta,
                        file_name=f"plano_financeiro_chloe_{idx}.md",
                        mime="text/markdown",
                        key=f"download_{idx}"
                    )
                with col2:
                    st.feedback(
                        "thumbs",
                        key=f"fb_{idx}",
                        on_change=registrar_feedback,
                        args=(idx, prompt, texto_resposta)
                    )

            except Exception as e:
                st.error(f"Detalhe técnico do erro da API: {e}")
