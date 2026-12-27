# 🛡️ IPBOY AI Phishing Detector

**HACKING THE FUTURE — Ipboy Cipher**

Aplicação educativa para triagem de mensagens suspeitas. Combina um classificador local de machine learning, regras heurísticas e, quando configurada, uma camada externa Grok para análise contextual.

> **Limitação importante:** os exemplos incluídos são uma base de demonstração, não um dataset representativo de ataques reais. O classificador não é uma solução de segurança de produção. A pontuação/confiança não é uma probabilidade garantida; existem falsos positivos e falsos negativos.

## Como funciona
- **Análise local:** TF-IDF + Logistic Regression, treinado localmente a partir de exemplos rotulados em `ml_detector.py`.
- **Fallback local:** se o modelo falhar ou a confiança for baixa, a aplicação recorre à heurística em `detector.py`.
- **Grok opcional:** recebe a mensagem submetida e um resumo estruturado dos resultados locais para produzir uma explicação contextual. A Grok não altera a classificação local apresentada.
- **Fallback da API:** se `XAI_API_KEY` não estiver definida ou a API falhar, a análise local continua disponível.
- **Explicabilidade:** mostra o motor utilizado e os indicadores heurísticos disponíveis.
- **Links:** são apresentados como texto, sem serem abertos.

## Configurar a API Grok
1. Crie/confirme uma chave na consola oficial da xAI.
2. No ambiente local, defina a variável `XAI_API_KEY`.
3. No Streamlit Cloud, abra as definições da aplicação e adicione em **Secrets**:

```toml
XAI_API_KEY = "a_sua_chave_secreta"
# Opcional: escolha outro modelo disponível na sua conta
XAI_MODEL = "grok-4.7"
```

Nunca coloque a chave no código, no repositório ou em mensagens públicas. Se a chave já tiver sido exposta, revogue-a e crie outra. A utilização da Grok pode ter custos e limites definidos pela xAI.

**Privacidade:** quando a chave está configurada, o texto que o utilizador escolhe analisar e os resultados locais são enviados à API xAI. Não cole palavras-passe, códigos OTP, dados bancários nem mensagens com dados pessoais reais. O pedido à API desativa o armazenamento da resposta quando suportado pelo endpoint, mas isso não substitui a leitura da política de privacidade do fornecedor.

## Executar
Requer Python 3.10 ou superior.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Testes
```bash
pytest -q
```

## Melhorias necessárias antes de uso sério
1. Substituir/ampliar os exemplos demonstrativos com um dataset público, licenciado e rotulado, validado em português.
2. Separar dados de treino, validação e teste para evitar avaliação enganadora.
3. Medir precision, recall, F1 e matriz de confusão.
4. Reavaliar o limiar de confiança e o fallback com dados fora do conjunto de treino.
5. Adicionar limitação de utilização no alojamento público para controlar custos da API.

Nunca introduza palavras-passe, códigos OTP, dados bancários ou mensagens com dados pessoais. Confirme pedidos por um canal oficial independente.

**Autor:** Ipboy Cipher · Angola
