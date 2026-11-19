# Study AI Assistant

Assistente de estudos em Python com interface Streamlit. Usa **OpenAI como provedor principal** e faz fallback automático para **Google Gemini**.

## Funcionalidades

- Resumo de textos e documentos
- Geração de perguntas de revisão
- Criação de flashcards
- Fallback automático entre provedores
- Chaves fornecidas por variáveis de ambiente

## Configuração

```bash
cd study-ai-assistant
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Configure `.env` com suas próprias chaves:

```env
OPENAI_API_KEY=your_openai_key
GOOGLE_API_KEY=your_google_key
OPENAI_MODEL=gpt-4o-mini
GEMINI_MODEL=gemini-2.0-flash
```

## Uso

Cole ou envie um texto, escolha o modo desejado e clique em processar. A aplicação tenta primeiro o OpenAI e utiliza o Gemini somente quando necessário.
