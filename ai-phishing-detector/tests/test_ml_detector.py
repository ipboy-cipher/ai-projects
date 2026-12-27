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
