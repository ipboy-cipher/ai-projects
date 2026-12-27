# 🛡️ IPBOY AI Phishing Detector

**HACKING THE FUTURE — Ipboy Cipher**

Aplicação educativa para triagem de mensagens suspeitas. Usa um classificador de machine learning treinado localmente com um conjunto pequeno de exemplos demonstrativos, e recorre à heurística existente se o modelo falhar ou a confiança for baixa.

> **Limitação importante:** os exemplos incluídos são uma base de demonstração, não um dataset representativo de ataques reais. O classificador não é uma solução de segurança de produção. A pontuação/confiança não é uma probabilidade garantida; existem falsos positivos e falsos negativos.

## Como funciona
- **Modelo primário:** TF-IDF + Logistic Regression, treinado localmente a partir dos exemplos rotulados em `ml_detector.py`.
- **Fallback:** se o scikit-learn não estiver disponível, ocorrer um erro ou a confiança for inferior a 62%, usa-se o motor heurístico em `detector.py`.
- **Explicabilidade:** apresenta o motor utilizado e os indicadores heurísticos disponíveis.
- **Privacidade:** o código não envia o texto para uma API externa; o modelo é executado no processo da aplicação.
- **Links:** são apresentados como texto, sem serem abertos.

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

Nunca introduza palavras-passe, códigos OTP, dados bancários ou mensagens com dados pessoais. Confirme pedidos por um canal oficial independente.

**Autor:** Ipboy Cipher · Angola
