import importlib.util
from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
spec = importlib.util.spec_from_file_location("phishing_app", APP_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
analyze_message = module.analyze_message

def test_empty_message_is_handled():
    result = analyze_message("")
    assert result["risk"] == "Sem conteúdo"

def test_credential_request_and_urgency_raise_risk():
    result = analyze_message("URGENTE: conta suspensa. Confirme a sua palavra-passe agora.")
    assert result["risk"] == "Alto"
    assert any("credenciais" in reason.lower() for reason in result["reasons"])

def test_normal_message_has_low_risk():
    result = analyze_message("Olá, a reunião de amanhã foi alterada para as 10h. Obrigado.")
    assert result["risk"] == "Baixo"

def test_url_is_reported_but_not_opened():
    result = analyze_message("Verifique em https://example.com")
    assert result["urls"] == ["https://example.com"]
    assert any("link" in reason.lower() for reason in result["reasons"])

def test_result_always_has_bounded_score():
    result = analyze_message("URGENTE!!! prémio grátis password conta http://123-check.example.com")
    assert 0 <= result["score"] <= 10
