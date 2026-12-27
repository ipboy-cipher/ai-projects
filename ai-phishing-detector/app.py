import streamlit as st
from detector import analyze_message

st.set_page_config(page_title="IPBOY AI Phishing Detector", page_icon="🛡️", layout="wide")

st.title("🛡️ IPBOY AI Phishing Detector")
st.caption("HACKING THE FUTURE · Ferramenta educativa de triagem de mensagens suspeitas")
st.warning("Esta versão usa regras transparentes, não um modelo de IA treinado. A classificação é indicativa: não garante que uma mensagem seja segura ou maliciosa.")

with st.sidebar:
    st.header("Como utilizar")
    st.markdown("1. Cole o texto recebido.\n2. Selecione **Analisar mensagem**.\n3. Reveja os indicadores e confirme por um canal oficial.")
    st.markdown("**Nunca** introduza palavras-passe, códigos OTP ou dados pessoais reais.")
    st.markdown("Projeto demonstrativo de Ipboy Cipher.")

left, right = st.columns([3, 2])
with left:
    message = st.text_area("Mensagem a analisar", height=220, placeholder="Cole aqui uma mensagem suspeita (remova dados pessoais primeiro)...")
    run = st.button("🔎 Analisar mensagem", type="primary", use_container_width=True)
with right:
    st.subheader("Exemplos seguros")
    if st.button("Carregar exemplo suspeito", use_container_width=True):
        st.session_state["demo_message"] = "URGENTE: a sua conta bancária será bloqueada. Confirme a sua palavra-passe em http://secure-account-check.example.com"
    if st.button("Carregar exemplo comum", use_container_width=True):
        st.session_state["demo_message"] = "Olá, a reunião de amanhã foi alterada para as 10h. Obrigado."
    st.caption("Os exemplos usam domínios reservados para documentação; não os abra.")

if "demo_message" in st.session_state and not message:
    message = st.session_state["demo_message"]

if run:
    result = analyze_message(message)
    st.divider()
    st.subheader("Resultado da análise")
    a, b = st.columns(2)
    a.metric("Nível indicativo de risco", result["risk"])
    b.metric("Pontuação heurística", f'{result["score"]}/10')
    if result["risk"] == "Alto":
        st.error("Risco elevado: não clique nos links nem forneça dados. Contacte a organização através do seu site/app oficial.")
    elif result["risk"] == "Médio":
        st.warning("Existem sinais que merecem verificação. Confirme o remetente e o domínio por um canal independente.")
    elif result["risk"] == "Baixo":
        st.success("Poucos indicadores foram encontrados. Isto não significa que a mensagem seja segura.")
    else:
        st.info("Introduza uma mensagem para iniciar a análise.")
    st.markdown("#### Indicadores encontrados")
    for reason in result["reasons"]:
        st.markdown(f"- {reason}")
    if result["urls"]:
        st.markdown("#### Links detetados (não abertos)")
        for url in result["urls"]:
            st.code(url)
    report = "\n".join([
        "IPBOY AI Phishing Detector — relatório educativo",
        f"Risco: {result['risk']}",
        f"Pontuação heurística: {result['score']}/10",
        "", "Indicadores:", *[f"- {r}" for r in result["reasons"]],
        "", "Limitação: classificação baseada em regras; não é uma garantia."
    ])
    st.download_button("Descarregar relatório TXT", report, file_name="relatorio-phishing.txt", mime="text/plain")

st.divider()
st.caption("Privacidade: o texto é analisado localmente pela aplicação e não é enviado para uma API externa por este código.")
