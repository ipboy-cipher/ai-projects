# 🛡️ IPBOY AI Phishing Detector

**HACKING THE FUTURE — Ipboy Cipher**

Aplicação educativa que analisa mensagens e assinala indicadores comuns de phishing, explicando os motivos da classificação. Foi pensada para demonstração pública e aprendizagem de cibersegurança defensiva.

> **Transparência:** a primeira versão utiliza regras heurísticas explicáveis. Não é um modelo de IA treinado e não determina com certeza se uma mensagem é maliciosa.

## Funcionalidades

- Análise local do texto introduzido.
- Indicadores de urgência, ameaças de bloqueio, pedidos de credenciais, ofertas inesperadas, pagamentos, ações por link e URLs suspeitos.
- Pontuação indicativa de 0 a 10 e classificação Baixo/Médio/Alto.
- Explicação dos indicadores detetados.
- Links apresentados como texto, sem serem abertos.
- Exportação de um relatório TXT.
- Exemplos de demonstração e testes automatizados.

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
```

Ative o ambiente virtual e instale as dependências:

```bash
pip install -r requirements.txt
streamlit run app.py
```

A aplicação abre no endereço local indicado pelo Streamlit.

## Executar os testes

```bash
pytest -q
```

Os testes verificam mensagens vazias, exemplos suspeitos, mensagens comuns, deteção de links e limites da pontuação.

## Publicar uma demonstração

Pode ser publicado no Streamlit Community Cloud selecionando este diretório como raiz da aplicação e indicando `app.py` como ficheiro principal. As dependências estão em `requirements.txt`. Não são necessárias chaves de API.

## Como interpretar os resultados

- **Baixo:** poucas regras foram acionadas; não é garantia de segurança.
- **Médio:** existem sinais que justificam confirmação por um canal independente.
- **Alto:** vários indicadores foram encontrados; não clique nem forneça dados antes de verificar.

A pontuação é uma heurística simples, não uma probabilidade estatística. Falsos positivos e falsos negativos são possíveis.

## Privacidade e segurança

- Não introduza palavras-passe, códigos OTP, dados bancários ou mensagens com dados pessoais.
- O código desta versão não envia o texto para APIs externas.
- Confirme qualquer alegação contactando a organização por um canal oficial, nunca através do link recebido.
- Use apenas para aprendizagem e triagem defensiva.

## Estrutura

```text
ai-phishing-detector/
├── app.py
├── requirements.txt
├── README.md
└── tests/
    └── test_detector.py
```

## Próximos passos

- Melhorar a normalização de URLs e deteção de domínios visualmente semelhantes.
- Adicionar conjuntos de teste rotulados e métricas de precisão/recall.
- Comparar as regras com um classificador treinado, mantendo avaliação transparente.
- Acrescentar capturas reais da aplicação após execução e validação.

**Autor:** Ipboy Cipher · Angola
