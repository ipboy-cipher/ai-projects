import re
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\\s<>\\\"']+", re.IGNORECASE)

RULES = [
    ("Pressão ou urgência", ["urgente", "imediatamente", "último aviso", "ultimo aviso", "ultima oportunidade", "última oportunidade", "expira hoje", "24 horas"], 2),
    ("Ameaça de bloqueio ou suspensão", ["suspensa", "suspenso", "bloqueada", "bloqueado", "bloqueio permanente", "suspensão", "suspensao", "será suspensa", "sera suspensa"], 2),
    ("Pedido de credenciais ou códigos", ["palavra-passe", "palavras-passe", "senha", "password", "código de verificação", "codigo de verificacao", "código otp", "codigo otp", "otp", "pin", "dados bancários", "dados bancarios", "dados de acesso", "credenciais", "introduz os teus dados", "introduza os seus dados", "confirmar a tua identidade", "confirmar a sua identidade"], 4),
    ("Prémio ou oferta inesperada", ["ganhaste", "ganhou", "prémio", "premio", "oferta grátis", "oferta gratis", "recompensa", "selecionado"], 2),
    ("Pedido relacionado com pagamento", ["transferência", "transferencia", "pagamento pendente", "taxa de entrega", "confirmar pagamento"], 2),
    ("Ação solicitada através de link", ["clica no link", "clique no link", "link abaixo", "abre o link", "abra o link", "acede ao link", "acesse ao link"], 2),
    ("Referência a uma organização ou serviço", ["banco", "conta", "suporte", "administração", "administracao", "microsoft", "google", "whatsapp", "correios"], 1),
]

def analyze_message(message: str) -> dict:
    """Triagem heurística educativa; não é um modelo treinado nem um veredito."""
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
