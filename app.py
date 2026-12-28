import streamlit as st
from google import genai
from google.genai import types
from prompts import obter_system_prompt
from feedback import registrar_feedback, enviar_comentario_discord

# 1. Configuração da página
st.set_page_config(
    page_title="Chloe — Assistente Financeira",
    page_icon="✨",
    layout="centered"
)

st.title("✨ Chloe")
st.caption("Organize suas finanças com clareza, segurança e um plano passo a passo.")

# 2. Inicializa prompt e cliente da API
SYSTEM_PROMPT = obter_system_prompt()
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 3. Saudação visual fixa
with st.chat_message("assistant"):
    st.markdown("Olá! Eu sou a **Chloe**, sua assistente financeira. Me conte sua situação atual (renda, gastos, dívidas ou objetivos) para eu montar seu plano de prioridades de forma clara e simples!")

# 4. Histórico real da conversa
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

# 5. Caixa de entrada com streaming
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
