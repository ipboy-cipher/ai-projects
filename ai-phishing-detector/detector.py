import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)

RULES = [
    ("Pressão ou urgência", ["urgente", "imediatamente", "último aviso", "ultimo aviso", "ultima oportunidade", "última oportunidade", "expira hoje", "24 horas", "evitar limitações", "evitar limitacoes", "evitar penalização", "evitar penalizacao"], 2),
    ("Ameaça de bloqueio ou suspensão", ["suspensa", "suspenso", "bloqueada", "bloqueado", "bloqueio permanente", "suspensão", "suspensao", "será suspensa", "sera suspensa", "será bloqueada", "sera bloqueada"], 2),
    ("Prémio ou oferta inesperada", ["ganhaste", "ganhou", "prémio", "premio", "oferta grátis", "oferta gratis", "recompensa", "selecionado"], 2),
    ("Pedido relacionado com pagamento", ["transferência", "transferencia", "pagamento pendente", "taxa de entrega", "confirmar pagamento"], 2),
    ("Ação solicitada através de link", ["clica no link", "clique no link", "link abaixo", "abre o link", "abra o link", "acede ao link", "acesse ao link"], 2),
    ("Pedido de confirmação de dados sob pressão", ["confirma imediatamente os teus dados", "confirme imediatamente os seus dados", "confirma os teus dados imediatamente", "confirme os seus dados imediatamente"], 1),
    ("Referência a uma organização ou serviço", ["banco", "conta", "suporte", "administração", "administracao", "microsoft", "google", "whatsapp", "correios"], 1),
]

SENSITIVE_TERMS = [
    "palavra-passe", "palavras-passe", "senha", "password", "código de verificação",
    "codigo de verificacao", "código otp", "codigo otp", "otp", "pin", "dados bancários",
    "dados bancarios", "dados de acesso", "credenciais", "código de confirmação",
    "codigo de confirmacao", "dados da tua conta", "dados da sua conta"
]
REQUEST_VERBS = [
    "envia", "envie", "enviar", "manda", "mande", "partilha", "partilhe",
    "fornece", "forneça", "introduz", "introduza", "insere", "insira",
    "confirma", "confirme", "digita", "digite", "responde com", "informa"
]
NEGATION_PATTERNS = [
    r"\bn[aã]o\s+(?:envies|envie|enviar|mandes|mande|partilhes|partilhe|forneças|forneca|forneça|introduzas|introduza|insiras|insira|divulgues|divulgue)\b",
    r"\bnunca\s+(?:envies|envie|mandes|mande|partilhes|partilhe|forneças|forneca|forneça|introduzas|introduza|insiras|insira)\b",
    r"\bn[aã]o\s+deves\s+(?:enviar|partilhar|fornecer|introduzir|divulgar)\b",
    r"\bnunca\s+(?:deves|deverás|deveras)\s+(?:fornecer|partilhar|compartilhar|enviar|divulgar)\b",
    r"\bn[aã]o\s+(?:deves|deverás|deveras)\s+(?:fornecer|partilhar|compartilhar|enviar|divulgar)\b",
    r"\bnunca\s+(?:deve|deverá|devera|pode)\s+ser\s+(?:partilhada|compartilhada|enviada|divulgada)\b",
    r"\bn[aã]o\s+(?:deve|deverá|devera|pode)\s+ser\s+(?:partilhada|compartilhada|enviada|divulgada)\b",
]

def _requests_sensitive_data(lower: str) -> bool:
    has_sensitive = any(term in lower for term in SENSITIVE_TERMS)
    if not has_sensitive:
        return False
    # Explicit safety advice must not be mistaken for a request to disclose data.
    if any(re.search(pattern, lower) for pattern in NEGATION_PATTERNS):
        return False
    has_request = any(verb in lower for verb in REQUEST_VERBS)
    # Also catch common direct requests without a listed verb.
    direct_request = any(phrase in lower for phrase in (
        "preciso da tua senha", "preciso da sua senha", "envia o código",
        "envia o codigo", "envia o teu código", "envia o teu codigo",
        "envia os teus dados", "envie os seus dados", "confirma o código otp",
        "confirme o código otp", "confirma o codigo otp", "confirme o codigo otp"
    ))
    return has_request or direct_request

def analyze_message(message: str) -> dict:
    """Triagem heurística contextual e educativa; não é um veredito de segurança."""
    text = (message or "").strip()
    lower = text.lower()
    if not text:
        return {"risk": "Sem conteúdo", "score": 0, "reasons": ["Introduza uma mensagem para analisar."], "urls": []}

    score = 0
    reasons = []
    urls = URL_RE.findall(text)

    for label, terms, points in RULES:
        matches = [term for term in terms if term in lower]
        if matches:
            score += points
            reasons.append(f"{label}: {', '.join(matches[:3])}.")

    if _requests_sensitive_data(lower):
        score += 5
        matched = [term for term in SENSITIVE_TERMS if term in lower]
        reasons.append(f"Pedido de credenciais ou dados sensíveis: {', '.join(matched[:3])}.")
    elif any(term in lower for term in SENSITIVE_TERMS):
        reasons.append("A mensagem menciona credenciais ou códigos, mas não foi identificado um pedido explícito para os divulgar.")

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
    if text.count("!") >= 3:
        score += 1
        reasons.append("Uso excessivo de pontos de exclamação.")

    score = min(score, 10)
    risk = "Alto" if score >= 6 else "Médio" if score >= 3 else "Baixo"
    if not reasons:
        reasons.append("Não foram detetados os indicadores simples configurados. Isso não garante que a mensagem seja legítima.")
    return {"risk": risk, "score": score, "reasons": reasons, "urls": urls}
