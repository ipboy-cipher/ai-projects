import json
from unittest.mock import patch

from grok_analyzer import analyze_with_grok


def test_grok_skips_when_api_key_missing():
    assert analyze_with_grok("mensagem", {"risk": "Baixo"}, api_key="") is None


def test_grok_sends_local_context_and_returns_explanation():
    response_body = {
        "model": "grok-test",
        "output": [{
            "type": "message",
            "content": [{"type": "output_text", "text": "A mensagem apresenta sinais que devem ser verificados."}],
        }],
    }

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(response_body).encode("utf-8")

    with patch("grok_analyzer.urlopen", return_value=FakeResponse()) as mocked:
        result = analyze_with_grok(
            "AVISO URGENTE: confirme os dados.",
            {"risk": "Alto", "score": 8, "engine": "heurística", "reasons": ["urgência"], "urls": []},
            api_key="test-key",
        )

    assert result["available"] is True
    assert result["model"] == "grok-test"
    assert "sinais" in result["explanation"]
    request = mocked.call_args.args[0]
    assert request.full_url == "https://api.x.ai/v1/responses"
    sent = json.loads(request.data.decode("utf-8"))
    assert sent["store"] is False
    assert "AVISO URGENTE" in sent["input"][1]["content"]
    assert "Alto" in sent["input"][1]["content"]


def test_grok_api_failure_returns_none_for_local_fallback():
    with patch("grok_analyzer.urlopen", side_effect=TimeoutError):
        result = analyze_with_grok("mensagem", {"risk": "Médio"}, api_key="test-key")
    assert result is None
