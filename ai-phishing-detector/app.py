import re
from urllib.parse import urlparse
import pandas as pd
import streamlit as st

st.set_page_config(page_title="IPBOY AI Phishing Detector", page_icon="🛡️", layout="wide")

URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
URGENT = ["urgente", "imediatamente", "último aviso", "ultima oportunidade", "suspensa", "bloqueada", "expira hoje", "24 horas"]
CREDENTIALS = ["palavra-passe", "senha", "password", "código de verificação", "codigo de verificacao", "código otp", "pin", "dados bancários", "dados bancarios"]
PRIZE = ["ganhaste", "ganhou", "prémio", "premio", "oferta grátis", "oferta gratis", "recompensa", "selecionado"]
PAYMENT = ["transferência", "transferencia", "pagamento pendente", "taxa de entrega", "confirmar pagamento"]
IMPERSONATION = ["banco", "conta", "suporte", "administração", "administracao", "microsoft", "google", "whatsapp", "correios"]

def analyze_message(message: str) -> dict:
    """Heuristic triage only; not a definitive verdict or an ML model."""
    text = (message or "").strip()
    lower = text.lower()
    reasons, score = [], 0
    urls = URL_RE.findall(text)
    if not text:
        return {"risk": "Sem conteúdo", "score": 0, "reasons": ["Introduza uma mensagem para analisar."], "urls": []}

    for label, terms, points in [
        ("Pressão ou urgência", URGENT, 2),
        ("Pedido de credenciais ou códigos", CREDENTIALS, 4),
        ("Prémio ou oferta inesperada", PRIZE, 2),
        ("Pedido relacionado com pagamento", PAYMENT, 2),
        ("Referência a uma organização ou serviço", IMPERSONATION, 1),
    ]:
        matches = [term for term in terms if term in lower]
        if matches:
            score += points
            reasons.append(f"{label}: {', '.join(matches[:3])}.")

    if urls:
        reasons.append(f"A mensagem contém {len(urls)} link(s); confirme o domínio antes de abrir.")
        for raw in urls:
            try:
                host = (urlparse(raw).hostname or "").lower()
                if host and (host.count("-") >= 2 or any(ch.isdigit() for ch in host.split(".")[0])):
                    score += 2
                    reasons.append(f"Domínio merece verificação manual: {host}.")
            except ValueError:
                score += 1
                reasons.append("Foi encontrado um URL que não pôde ser interpretado com segurança.")
    if "http://" in lower:
        score += 1
        reasons.append("Foi encontrado um link sem HTTPS; isso, isoladamente, não prova fraude.")
    if "!" in text * 1 and text.count("!") >= 3:
        score += 1
        reasons.append("Uso excessivo de pontos de exclamação.")

    score = min(score, 10)
    risk = "Alto" if score >= 6 else "Médio" if score >= 3 else "Baixo"
    if not reasons:
        reasons.append("Não foram detetados os indicadores simples configurados. Isso não garante que a mensagem seja legítima.")
    return {"risk": risk, "score": score, "reasons": reasons, "urls": urls}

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
    else:
        st.success("Poucos indicadores foram encontrados. Isto não significa que a mensagem seja segura.")
    st.markdown("#### Indicadores encontrados")
    for reason in result["reasons"]:
        st.markdown(f"- {reason}")
    if result["urls"]:
        st.markdown("#### Links detetados (não abertos)")
        for url in result["urls"]:
            st.code(url)
    st.download_button("Descarregar relatório TXT", "\n".join([
        "IPBOY AI Phishing Detector — relatório educativo",
        f"Risco: {result['risk']}",
        f"Pontuação heurística: {result['score']}/10",
        "", "Indicadores:", *[f"- {r}" for r in result["reasons"]],
        "", "Limitação: classificação baseada em regras; não é uma garantia."
    ]), file_name="relatorio-phishing.txt", mime="text/plain")

st.divider()
st.caption("Privacidade: o texto é analisado localmente pela aplicação e não é enviado para uma API externa por este código.")
