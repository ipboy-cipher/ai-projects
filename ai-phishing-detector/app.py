import os

import streamlit as st
from ml_detector import analyze_with_fallback
from grok_analyzer import analyze_with_grok

st.set_page_config(page_title="IPBOY AI Phishing Detector", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
.ipboy-hero {
    padding: 1.15rem 1.35rem;
    margin: 0 0 0.8rem 0;
    border: 1px solid rgba(70, 150, 255, 0.25);
    border-left: 4px solid #42A5F5;
    border-radius: 12px;
    background: linear-gradient(115deg, rgba(18, 42, 76, 0.72), rgba(15, 22, 38, 0.42));
}
.ipboy-hero-title {
    margin: 0;
    font-size: clamp(1.65rem, 3.2vw, 2.35rem);
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: 0.035em;
    color: #DCEBFF;
}
.ipboy-hero-title span { color: #55B6FF; }
.ipboy-hero-subtitle {
    margin: 0.45rem 0 0 0;
    color: #B7C7DA;
    font-size: 0.96rem;
}
.ipboy-hero-tagline {
    margin-top: 0.85rem;
    color: #70BFFF;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.16em;
}
</style>
<div class="ipboy-hero">
  <div class="ipboy-hero-title">🛡️ IPBOY <span>AI</span> PHISHING DETECTOR</div>
  <div class="ipboy-hero-subtitle">Análise inteligente de mensagens suspeitas</div>
  <div class="ipboy-hero-tagline">HACKING THE FUTURE · TRIAGEM EDUCATIVA</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Como utilizar")
    st.markdown("1. Cole o texto recebido.\n2. Selecione **Analisar mensagem**.\n3. Confirme qualquer pedido através de um canal oficial.")
    st.markdown("**Não introduza** palavras-passe, códigos OTP ou dados pessoais reais.")
    st.markdown("Projeto demonstrativo de Ipboy Cipher.")

def load_example(text):
    st.session_state["message_input"] = text

if "message_input" not in st.session_state:
    st.session_state["message_input"] = ""

left, right = st.columns([3, 2])
with right:
    st.subheader("Exemplos seguros")
    st.button(
        "Carregar exemplo suspeito",
        use_container_width=True,
        on_click=load_example,
        args=("URGENTE: a sua conta bancária será bloqueada. Confirme a sua palavra-passe em http://secure-account-check.example.com",),
    )
    st.button(
        "Carregar exemplo comum",
        use_container_width=True,
        on_click=load_example,
        args=("Olá, a reunião de amanhã foi alterada para as 10h. Obrigado.",),
    )
    st.button(
        "Carregar exemplo educativo",
        use_container_width=True,
        on_click=load_example,
        args=("Nunca deves fornecer a tua palavra-passe a terceiros. Protege os teus dados e ativa a autenticação de dois fatores.",),
    )
    st.caption("Os exemplos usam texto demonstrativo e domínios reservados para documentação; não abras os links.")

with left:
    st.text_area(
        "Mensagem a analisar",
        height=220,
        placeholder="Cole aqui uma mensagem suspeita (remova dados pessoais primeiro)...",
        key="message_input",
    )
    run = st.button("🔎 Analisar mensagem", type="primary", use_container_width=True)

message = st.session_state["message_input"]

if run:
    result = analyze_with_fallback(message)
    grok_key = ""
    try:
        grok_key = str(st.secrets.get("XAI_API_KEY", "")).strip()
    except Exception:
        pass
    grok_key = grok_key or os.getenv("XAI_API_KEY", "").strip()

    grok_result = None
    if message.strip() and grok_key:
        with st.spinner("A especialização de IA está a analisar o contexto…"):
            grok_result = analyze_with_grok(message, result, api_key=grok_key)

    st.divider()
    st.subheader("Resultado da análise local")
    a, b = st.columns(2)
    a.metric("Nível indicativo de risco", result["risk"])
    b.metric("Pontuação local", f'{result["score"]}/10')
    engine_label = result.get("engine", "heurística/ML local").split(" (")[0]
    st.caption(f"Motor de análise: {engine_label}")
    confidence = result.get("confidence")
    if confidence is not None:
        st.caption(f"Confiança interna do classificador local: {confidence:.0%} — não é uma probabilidade garantida.")
    if result["risk"] == "Alto":
        st.error("Risco elevado: não clique nos links nem forneça dados. Contacte a organização através do seu site/app oficial.")
    elif result["risk"] == "Médio":
        st.warning("Existem sinais que merecem verificação. Confirme o remetente e o domínio por um canal independente.")
    elif result["risk"] == "Baixo":
        st.success("Poucos sinais suspeitos foram identificados. Isto não significa que a mensagem seja segura.")
    else:
        st.info("Introduza uma mensagem para iniciar a análise.")

    st.markdown("#### Indicadores locais")
    for reason in result["reasons"]:
        st.markdown(f"- {reason}")
    if result["urls"]:
        st.markdown("#### Links detetados (não abertos)")
        for url in result["urls"]:
            st.code(url)

    st.markdown("#### Especialização de IA")
    if grok_result:
        st.caption("A análise contextual complementa o resultado local e não altera o nível de risco nem a pontuação.")
        st.markdown(grok_result["explanation"])
    elif grok_key:
        st.info("A especialização de IA não está disponível nesta tentativa. O resultado local continua disponível.")
    else:
        st.caption("A especialização de IA não está disponível nesta sessão; resultado local apresentado.")

    report_lines = [
        "IPBOY AI Phishing Detector — relatório educativo",
        f"Risco local: {result['risk']}",
        f"Pontuação local: {result['score']}/10",
        f"Confiança interna: {confidence:.0%}" if confidence is not None else "Confiança interna: indisponível",
        "", "Indicadores locais:", *[f"- {r}" for r in result["reasons"]],
    ]
    if grok_result:
        report_lines.extend(["", "Especialização de IA:", grok_result["explanation"]])
    report_lines.extend(["", "Limitação: resultado indicativo; pode haver falsos positivos e falsos negativos."])
    report = "\n".join(report_lines)
    st.download_button("Descarregar relatório TXT", report, file_name="relatorio-phishing.txt", mime="text/plain")

st.divider()
st.caption("Confirma sempre pedidos sensíveis através dos canais oficiais. Não introduzas palavras-passe, códigos OTP, credenciais ou dados pessoais reais. Quando a especialização de IA externa estiver ativa, o texto submetido é enviado a um fornecedor externo para análise. Nenhuma análise automática garante segurança.")
