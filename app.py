import streamlit as st
from google import genai
from google.genai import types

# 1. Configuração da página
st.set_page_config(
    page_title="Chloe — Assistente Financeira | Santander DIO",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 Assistente Financeira Inteligente")
st.caption("Protótipo de Agente IA (RAG + Priorização) | Bootcamp Santander DIO")

# 2. Carrega a Base de Conhecimento
@st.cache_data
def carregar_base():
    with open("base_conhecimento.md", "r", encoding="utf-8") as f:
        return f.read()

base_conhecimento = carregar_base()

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

# 5. Saudação visual fixa (fora do histórico enviado à API)
with st.chat_message("assistant"):
    st.markdown("Olá! Eu sou a **Chloe**, sua assistente financeira. Me conte sua situação atual (renda, gastos, dívidas ou objetivos) para eu montar seu plano de prioridades de forma clara e simples!")

# 6. Histórico real da conversa (começa sempre com a mensagem do usuário)
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for i, msg in enumerate(st.session_state.mensagens):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            st.download_button(
                label="📥 Baixar resposta (.md)",
                data=msg["content"],
                file_name=f"plano_financeiro_chloe_{i}.md",
                mime="text/markdown",
                key=f"download_{i}"
            )

# 7. Caixa de entrada do usuário
if prompt := st.chat_input("Ex: Ganho R$ 1.800, sou universitário e quero organizar minhas finanças..."):
    st.session_state.mensagens.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analisando seu perfil financeiro..."):
            historico_api = [
                types.Content(
                    role="user" if m["role"] == "user" else "model",
                    parts=[types.Part.from_text(text=m["content"])]
                )
                for m in st.session_state.mensagens
            ]

            try:
                try:
                    resposta = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=historico_api,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            temperature=0.2,
                        )
                    )
               except Exception:
                    resposta = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=historico_api,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            temperature=0.2,
                        )
                    )
                        )
                    )

                texto_resposta = resposta.text
                st.markdown(texto_resposta)
                st.session_state.mensagens.append({"role": "assistant", "content": texto_resposta})

                idx = len(st.session_state.mensagens) - 1
                st.download_button(
                    label="📥 Baixar resposta (.md)",
                    data=texto_resposta,
                    file_name=f"plano_financeiro_chloe_{idx}.md",
                    mime="text/markdown",
                    key=f"download_{idx}"
                )

            except Exception as e:
                st.error(f"Detalhe técnico do erro da API: {e}")
