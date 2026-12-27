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
