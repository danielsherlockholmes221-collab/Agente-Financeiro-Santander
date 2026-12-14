import streamlit as st
from google import genai
from google.genai import types

# 1. Configuração da página
st.set_page_config(
    page_title="Agente Financeiro - Santander DIO",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 Assistente Financeiro Inteligente")
st.caption("Protótipo de Agente IA (RAG + Priorização) | Bootcamp Santander DIO")

# 2. Carrega a Base de Conhecimento exportada do Notion
@st.cache_data
def carregar_base():
    with open("base_conhecimento.md", "r", encoding="utf-8") as f:
        return f.read()

base_conhecimento = carregar_base()

# 3. Instruções do Sistema (System Prompt + Guardrails + Schema Notion)
SYSTEM_PROMPT = f"""
# PAPEL
Você é um Agente Especialista em Serviços Financeiros e Educação Financeira do Santander. Seu tom é profissional, claro, educativo e seguro.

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
   - `P1 - Urgente`: Estancar perdas (quitar dívidas caras antes de investir).
   - `P2 - Estrutural`: Organizar orçamento (Regra 50-30-20) e adequar conta/cartão ao perfil da base.
   - `P3 - Segurança`: Construir reserva de emergência (CDB Liquidez Diária).
   - `P4 - Objetivos`: Metas futuras e compras planejadas.

# FORMATO DE SAÍDA OBRIGATÓRIO
Sempre que apresentar um plano de ação ou triagem financeira, inclua obrigatoriamente esta tabela Markdown (pronta para exportação no Notion):

| Ação financeira | Prioridade | Solução Santander | Por que fazer agora? |
| :--- | :--- | :--- | :--- |
| [Verbo no infinitivo + ação clara] | [P1 - Urgente / P2 - Estrutural / P3 - Segurança / P4 - Objetivos] | [Produto ou regra da base] | [Benefício prático em 1 frase curta] |
"""

# 4. Inicializa o cliente da API
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 5. Saudação visual fixa (fora do histórico enviado à API)
with st.chat_message("assistant"):
    st.markdown("Olá! Sou seu assistente financeiro. Me conte sua situação atual (renda, gastos, dívidas ou objetivos) para eu montar seu plano de prioridades!")

# 6. Histórico real da conversa (começa sempre com a mensagem do usuário)
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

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
                        model="gemini-2.5-flash",
                        contents=historico_api,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            temperature=0.2,
                        )
                    )
                except Exception:
                    resposta = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=historico_api,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            temperature=0.2,
                        )
                    )

                texto_resposta = resposta.text
                st.markdown(texto_resposta)
                st.session_state.mensagens.append({"role": "assistant", "content": texto_resposta})

            except Exception as e:
                st.error(f"Detalhe técnico do erro da API: {e}")
