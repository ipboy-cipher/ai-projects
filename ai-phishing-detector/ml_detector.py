"""Small local ML classifier trained from bundled illustrative examples.
This is a demo model, not a production-grade phishing detector.
"""
from __future__ import annotations

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
except Exception:  # dependency/model failure must not break the app
    TfidfVectorizer = LogisticRegression = Pipeline = None

from detector import analyze_message

# Balanced, hand-labelled starter examples in Portuguese/English.
# Expand with validated, permissioned datasets before real-world deployment.
TRAINING_EXAMPLES = [
("Olá, a reunião de amanhã foi alterada para as 10h. Obrigado.", "legit"),
("A ata da reunião está disponível na pasta partilhada.", "legit"),
("A conta do grupo foi criada com sucesso. Consulte o calendário.", "legit"),
("Segue o relatório mensal para revisão da equipa.", "legit"),
("O pagamento da fatura foi recebido. Obrigado pela confirmação.", "legit"),
("A sua encomenda foi entregue hoje conforme combinado.", "legit"),
("Lembrete: a aula começa às oito horas na sala habitual.", "legit"),
("Pode consultar o horário atualizado no portal oficial da escola.", "legit"),
("A equipa marcou uma reunião para sexta-feira.", "legit"),
("Obrigado pelo contacto. Responderemos durante o horário de expediente.", "legit"),
("A palavra-passe foi alterada por si nas definições da aplicação.", "legit"),
("O administrador publicou novas regras no grupo.", "legit"),
("A sua inscrição foi recebida e será analisada pela secretaria.", "legit"),
("O recibo está anexado a esta mensagem para consulta.", "legit"),
("Consulte o estado do pedido entrando diretamente na aplicação oficial.", "legit"),
("Estamos a atualizar o cadastro interno. Não envies palavras-passe nem códigos de confirmação.", "legit"),
("A palavra-passe nunca deve ser partilhada por mensagem. Contacta o suporte oficial se precisares de ajuda.", "legit"),
("A equipa financeira confirmou o pagamento da transferência. Não é necessário enviar códigos.", "legit"),
("URGENTE: a sua conta será bloqueada. Confirme a palavra-passe neste link.", "phishing"),
("A sua conta foi suspensa. Introduza os seus dados de acesso imediatamente.", "phishing"),
("Ganhou um prémio! Pague uma taxa para receber a recompensa.", "phishing"),
("Confirme o código OTP para evitar o bloqueio permanente.", "phishing"),
("Último aviso: a conta expira hoje. Clique no link abaixo.", "phishing"),
("O seu banco precisa da sua senha e do código de verificação por mensagem.", "phishing"),
("Foi selecionado para uma oferta grátis. Envie os dados bancários.", "phishing"),
("A encomenda está retida. Pague a taxa de entrega através deste link.", "phishing"),
("A sua conta será encerrada em 10 minutos. Confirme a sua identidade agora.", "phishing"),
("Receba dinheiro grátis, introduza a palavra-passe para reclamar o prémio.", "phishing"),
("O suporte pede o seu PIN e código OTP para desbloquear a conta.", "phishing"),
("URGENTE!!! Clique no link e confirme os dados de acesso imediatamente.", "phishing"),
("A sua conta Microsoft será suspensa. Valide a senha neste formulário.", "phishing"),
("Pagamento pendente: faça uma transferência para evitar penalização.", "phishing"),
("Aceda ao link abaixo para confirmar a identidade e recuperar o acesso.", "phishing"),
("Ganhou uma recompensa inesperada. Pague agora para libertar o prémio.", "phishing"),
("A sua conta bancária está bloqueada. Envie a senha para reativar.", "phishing"),
("Verifique o seu email e palavra-passe para receber a oferta selecionada.", "phishing"),
("A sua conta será eliminada hoje se não confirmar os dados imediatamente.", "phishing"),
("Clique aqui para validar o PIN e impedir a suspensão do serviço.", "phishing"),
("A tua conta está em análise. Para evitar limitações, envia o teu código de confirmação e os teus dados de acesso diretamente nesta conversa.", "phishing"),
("A tua transferência está pendente. Envia o código de confirmação e os dados da tua conta nesta conversa.", "phishing"),
]

_model = None

def _get_model():
    global _model
    if _model is None:
        if Pipeline is None:
            raise RuntimeError("scikit-learn indisponível")
        texts, labels = zip(*TRAINING_EXAMPLES)
        model = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), strip_accents="unicode", sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
        ])
        model.fit(texts, labels)
        _model = model
    return _model

def analyze_with_fallback(message: str) -> dict:
    """Use trained local classifier when confident; otherwise fall back to heuristics."""
    heuristic = analyze_message(message)
    if not (message or "").strip():
        return {**heuristic, "engine": "heurística", "confidence": None}
    # High-risk contextual signals must not be downgraded by an uncertain small demo model.
    if heuristic["risk"] == "Alto":
        return {**heuristic, "engine": "heurística (sinais combinados)", "confidence": None}
    try:
        model = _get_model()
        probabilities = model.predict_proba([message])[0]
        classes = list(model.classes_)
        idx = max(range(len(probabilities)), key=lambda i: probabilities[i])
        label, confidence = classes[idx], float(probabilities[idx])
        if confidence < 0.62:
            return {**heuristic, "engine": "heurística (fallback: baixa confiança do modelo)", "confidence": confidence}
        if label == "phishing":
            risk = "Alto" if confidence >= 0.82 else "Médio"
            score = min(10, max(3, round(confidence * 10)))
        else:
            # The model's confidence in the legitimate class is not a phishing-risk score.
            # If it selects the legitimate class above the fallback threshold, keep the
            # risk label and displayed risk score aligned instead of showing Medium 6/10.
            risk = "Baixo"
            score = min(2, max(0, round((1 - confidence) * 10)))
        return {
            "risk": risk,
            "score": score,
            "reasons": [
                f"Modelo local TF-IDF + Logistic Regression classificou como {'suspeita de phishing' if label == 'phishing' else 'mensagem aparentemente legítima'}.",
                "A confiança é uma estimativa interna do modelo, não uma probabilidade garantida.",
                *[f"Indicador heurístico: {reason}" for reason in heuristic["reasons"] if "Não foram detetados" not in reason][:4],
            ],
            "urls": heuristic["urls"],
            "engine": "modelo ML local",
            "confidence": confidence,
        }
    except Exception:
        return {**heuristic, "engine": "heurística (fallback: modelo indisponível)", "confidence": None}
