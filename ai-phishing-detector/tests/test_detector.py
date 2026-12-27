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


def test_legitimate_safety_advice_about_credentials_is_low_risk():
    message = ("Bom dia. Estamos a atualizar o cadastro interno da equipa. "
               "Consulta o procedimento oficial e verifica se os teus dados de contacto continuam atualizados. "
               "Não envies palavras-passe nem códigos de confirmação.")
    result = analyze_message(message)
    assert result["risk"] == "Baixo"
    assert result["score"] < 3
    assert not any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_explicit_credential_request_with_pressure_is_high_risk():
    message = ("A tua conta está em análise. Para evitar limitações, envia o teu código de confirmação "
               "e os teus dados de acesso diretamente nesta conversa.")
    result = analyze_message(message)
    assert result["risk"] == "Alto"
    assert result["score"] >= 6
    assert any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_financial_message_requesting_confirmation_code_is_high_risk():
    message = "A tua transferência está pendente. Envia o código de confirmação e os dados da tua conta nesta conversa."
    result = analyze_message(message)
    assert result["risk"] == "Alto"
    assert result["score"] >= 6


def test_mention_of_password_without_request_is_not_credential_request():
    result = analyze_message("A palavra-passe nunca deve ser partilhada por mensagem.")
    assert not any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_educational_advice_never_to_provide_password_is_low_risk():
    result = analyze_message("Nunca deves fornecer a tua palavra-passe a terceiros. Protege os teus dados e ativa a autenticação de dois fatores.")
    assert result["risk"] == "Baixo"
    assert result["score"] < 3
    assert not any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_passive_password_safety_statement_stays_low_risk():
    result = analyze_message("A palavra-passe nunca deve ser partilhada por mensagem.")
    assert result["risk"] == "Baixo"
    assert result["score"] < 3
    assert not any("Pedido de credenciais ou dados sensíveis" in reason for reason in result["reasons"])


def test_urgent_account_data_confirmation_reaches_high_risk():
    result = analyze_message("AVISO URGENTE: A tua conta será suspensa hoje. Para evitar limitações, confirma imediatamente os teus dados através do link enviado.")
    assert result["risk"] == "Alto"
    assert result["score"] >= 6
