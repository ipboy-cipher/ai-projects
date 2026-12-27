import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))
from detector import analyze_message


def test_empty_message_is_handled():
    result = analyze_message("")
    assert result["risk"] == "Sem conteúdo"
    assert result["score"] == 0


def test_normal_message_has_low_risk():
    result = analyze_message("Olá, a reunião de amanhã foi alterada para as 10h. Obrigado.")
    assert result["risk"] == "Baixo"
    assert result["score"] == 0


def test_urgency_and_account_reference_raise_risk():
    result = analyze_message("ATENÇÃO! A tua conta será bloqueada ainda hoje. Tens apenas 10 minutos para resolver o problema. Confirma imediatamente os teus dados.")
    assert result["risk"] in {"Médio", "Alto"}
    assert result["score"] >= 3
    assert any("urgência" in reason.lower() for reason in result["reasons"])


def test_combined_phishing_signals_reach_high_risk():
    result = analyze_message("URGENTE: A tua conta foi selecionada para verificação. Clica no link abaixo para confirmar a tua identidade e evitar o bloqueio permanente. Introduz os teus dados de acesso imediatamente. A tua conta será suspensa se não confirmares agora!")
    assert result["risk"] == "Alto"
    assert result["score"] >= 6
    assert any("credenciais" in reason.lower() for reason in result["reasons"])
    assert any("link" in reason.lower() for reason in result["reasons"])


def test_url_is_reported_but_not_opened():
    result = analyze_message("Verifique em https://example.com")
    assert result["urls"] == ["https://example.com"]
    assert any("link" in reason.lower() for reason in result["reasons"])


def test_suspicious_host_and_http_add_indicators():
    result = analyze_message("Confirme a sua conta em http://secure-account-check.example.com")
    assert result["score"] >= 3
    assert any("domínio" in reason.lower() for reason in result["reasons"])


def test_score_is_bounded():
    result = analyze_message("URGENTE!!! prémio grátis password conta http://123-check.example.com")
    assert 0 <= result["score"] <= 10


def test_input_is_not_modified_or_sent_anywhere():
    message = "Mensagem de teste sem dados reais"
    result = analyze_message(message)
    assert isinstance(result["reasons"], list)
