import os

import streamlit as st
from ml_detector import analyze_with_fallback
from grok_analyzer import analyze_with_grok

st.set_page_config(page_title="IPBOY AI Phishing Detector", page_icon="🛡️", layout="wide")
st.title("🛡️ IPBOY AI Phishing Detector")
st.caption("HACKING THE FUTURE · Triagem educativa de mensagens suspeitas")
st.warning("O classificador local usa exemplos demonstrativos pequenos. Nenhum resultado garante segurança. A análise contextual Grok é opcional e só funciona quando XAI_API_KEY está configurada.")

with st.sidebar:
    st.header("Como utilizar")
    st.markdown("1. Cole o texto recebido.\n2. Selecione **Analisar mensagem**.\n3. Confirme qualquer pedido através de um canal oficial.")
    st.markdown("**Não introduza** palavras-passe, códigos OTP ou dados pessoais reais.")
    st.markdown("Se a Grok estiver configurada, o texto submetido e os resultados locais serão enviados à API externa para análise contextual.")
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
        with st.spinner("A Grok está a analisar o contexto…"):
            grok_result = analyze_with_grok(message, result, api_key=grok_key)

    st.divider()
    st.subheader("Resultado da análise local")
    a, b, c = st.columns(3)
    a.metric("Nível indicativo de risco", result["risk"])
    b.metric("Pontuação local", f'{result["score"]}/10')
    c.metric("Motor utilizado", result.get("engine", "heurística"))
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

    st.markdown("#### Análise contextual Grok")
    if grok_result:
        st.caption(f"Modelo externo: {grok_result['model']}. A Grok não altera o nível de risco nem a pontuação local.")
        st.markdown(grok_result["explanation"])
    elif grok_key:
        st.info("A Grok não respondeu nesta tentativa. O resultado local continua disponível; verifica a configuração, os limites e a disponibilidade da API.")
    else:
        st.info("Grok não configurada: a aplicação utilizou apenas o sistema local. Para ativar, define XAI_API_KEY nos Secrets do Streamlit.")

    report_lines = [
        "IPBOY AI Phishing Detector — relatório educativo",
        f"Risco local: {result['risk']}",
        f"Pontuação local: {result['score']}/10",
        f"Motor local: {result.get('engine', 'heurística')}",
        f"Confiança interna: {confidence:.0%}" if confidence is not None else "Confiança interna: indisponível",
        "", "Indicadores locais:", *[f"- {r}" for r in result["reasons"]],
    ]
    if grok_result:
        report_lines.extend(["", "Análise contextual Grok:", grok_result["explanation"]])
    report_lines.extend(["", "Limitação: resultado indicativo; pode haver falsos positivos e falsos negativos."])
    report = "\n".join(report_lines)
    st.download_button("Descarregar relatório TXT", report, file_name="relatorio-phishing.txt", mime="text/plain")

st.divider()
st.caption("O texto só é enviado à API Grok se XAI_API_KEY estiver configurada. Caso contrário, a aplicação usa apenas a análise local. Não cole dados pessoais reais. A plataforma de alojamento pode ter registos operacionais.")
