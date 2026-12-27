from ml_detector import analyze_with_fallback


def test_model_or_fallback_returns_expected_schema():
    result = analyze_with_fallback("Olá, a reunião de amanhã foi alterada para as 10h.")
    assert result["risk"] in {"Baixo", "Médio", "Alto"}
    assert 0 <= result["score"] <= 10
    assert result["engine"]
    assert isinstance(result["reasons"], list)
    assert isinstance(result["urls"], list)


def test_suspicious_message_returns_valid_result():
    result = analyze_with_fallback(
        "URGENTE: a sua conta será suspensa. Introduza a palavra-passe e código OTP no link abaixo."
    )
    assert result["risk"] in {"Médio", "Alto"}
    assert 0 <= result["score"] <= 10


def test_empty_input_is_handled():
    result = analyze_with_fallback("")
    assert result["risk"] == "Sem conteúdo"
    assert result["score"] == 0


def test_legitimate_warning_about_not_sharing_credentials_is_not_high_risk():
    result = analyze_with_fallback(
        "Estamos a atualizar o cadastro. Não envies palavras-passe nem códigos de confirmação."
    )
    assert result["risk"] in {"Baixo", "Médio"}
    assert not (result["engine"] == "heurística (sinais combinados)" and result["risk"] == "Alto")


def test_high_risk_heuristics_are_not_downgraded_by_ml():
    result = analyze_with_fallback(
        "A tua conta está em análise. Para evitar limitações, envia o teu código de confirmação "
        "e os teus dados de acesso diretamente nesta conversa."
    )
    assert result["risk"] == "Alto"
    assert result["engine"] == "heurística (sinais combinados)"


def test_educational_password_advice_is_not_misclassified_by_model_or_fallback():
    result = analyze_with_fallback(
        "Nunca deves fornecer a tua palavra-passe a terceiros. Protege os teus dados e ativa a autenticação de dois fatores."
    )
    assert result["risk"] == "Baixo"
    assert not any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_t5_urgent_account_suspension_is_not_downgraded_to_medium():
    result = analyze_with_fallback(
        "AVISO URGENTE: A tua conta será suspensa hoje. Para evitar limitações, confirma imediatamente os teus dados através do link enviado."
    )
    assert result["risk"] == "Alto"
    assert result["score"] >= 6
    assert result["engine"] == "heurística (sinais combinados)"



def test_common_meeting_example_is_low_risk_not_medium():
    result = analyze_with_fallback(
        "Olá, a reunião de amanhã foi alterada para as 10h. Obrigado."
    )
    assert result["risk"] == "Baixo"
    assert result["score"] <= 2
