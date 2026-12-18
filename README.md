# MVP — Previsão de Inadimplência de Cartão de Crédito

MVP da disciplina **Engenharia de Sistemas de Software Inteligentes** (MBA em Engenharia de Software — PUC-Rio).

O projeto treina um modelo de *machine learning* que prevê se um cliente de cartão de crédito ficará **inadimplente no mês seguinte** e o disponibiliza em uma aplicação *full stack* (FastAPI + HTML/CSS/JS), com um teste automatizado que impede a implantação de modelos abaixo dos requisitos de desempenho.

- **Dataset:** [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) — UCI Machine Learning Repository (30.000 clientes, Taiwan, 2005)
- **Modelo final:** SVM (kernel RBF, `C=0.5`, `class_weight="balanced"`) com padronização (`StandardScaler`)
- **Desempenho no teste:** F1 = 0,526 · recall = 0,575 · precisão = 0,485 · acurácia = 0,771

## Estrutura do repositório

```
mvp-credit-default/
├── notebook/
│   └── MVP_Inadimplencia_Cartao.ipynb   # Criação do modelo (Colab)
├── data/
│   └── credit_default.csv               # Dataset carregado pelo notebook via URL raw
├── api/                                 # Back-end (FastAPI)
│   ├── app.py                           # Rotas e inicialização (carrega o modelo)
│   ├── model_service.py                 # Carga do modelo e predição
│   ├── schemas.py                       # Validação de entrada (Pydantic)
│   └── model/modelo_inadimplencia.pkl   # Pipeline exportado pelo notebook
├── front/                               # Front-end (HTML, CSS, JS)
├── tests/
│   ├── test_modelo.py                   # Teste de desempenho do modelo (PyTest)
│   ├── test_api.py                      # Testes da integração com a API
│   └── data/golden_test.csv             # Conjunto de teste exportado pelo notebook
├── requirements.txt
└── pytest.ini
```

## 1. Notebook de machine learning

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Tumiat1nho/mvp-credit-default/blob/main/notebook/MVP_Inadimplencia_Cartao.ipynb)

O notebook roda do início ao fim no Google Colab sem nenhuma configuração: o dataset é lido da versão *raw* do CSV deste repositório. A execução completa leva cerca de 7 minutos (o SVM é o algoritmo mais lento).

Etapas: definição do problema → análise exploratória → preparação (anonimização e minimização de dados) → *holdout* estratificado 80/20 → comparação de KNN, Árvore de Classificação, Naive Bayes e SVM em *pipelines* (original, padronizado e normalizado) com validação cruzada → otimização de hiperparâmetros (`GridSearchCV`) → avaliação no teste → exportação do modelo → análise dos resultados, boas práticas de segurança e conclusão.

## 2. Aplicação full stack

Requer **Python 3.11 ou superior**.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Subir o back-end (que também serve o front-end)
uvicorn api.app:app --reload
```

Acesse:

- **Aplicação:** http://127.0.0.1:8000
- **Documentação da API (Swagger):** http://127.0.0.1:8000/docs

O modelo é carregado uma única vez, quando o back-end inicia, e fica embarcado na aplicação. No front-end, os botões **Cliente em dia** e **Cliente com atrasos** preenchem o formulário com exemplos prontos.

### Endpoint

`POST /predict` — recebe os 21 atributos do cliente e retorna a classe prevista:

```json
{ "classe": 1, "resultado": "Inadimplente" }
```

Valores fora do domínio (idade negativa, escolaridade inexistente, atraso acima de 8 meses etc.) ou campos que o modelo não usa são rejeitados com HTTP 422.

## 3. Teste automatizado do modelo

```bash
pytest -v
```

`tests/test_modelo.py` avalia o modelo no conjunto de teste exportado pelo notebook (`golden_test.csv`, 5.985 clientes que nunca foram usados no treino) e exige:

| Métrica (classe inadimplente) | Mínimo | Modelo atual | Por quê |
|---|---|---|---|
| F1-score | 0,50 | 0,526 | Métrica principal: equilibra precisão e recall em dados desbalanceados |
| Recall | 0,55 | 0,575 | Detectar pelo menos 55% dos inadimplentes |
| Precisão | 0,45 | 0,485 | Limitar os alarmes falsos |
| Acurácia | 0,75 | 0,771 | Não ficar muito abaixo do modelo que sempre prevê "adimplente" (0,779) |

Também verifica se o modelo prevê ao menos um inadimplente, já que um modelo que só prevê a classe majoritária teria acurácia alta e nenhuma utilidade.

**Substituição do modelo:** antes de trocar o arquivo `.pkl`, valide o candidato. Se algum teste falhar, o modelo não deve ser implantado:

```bash
# Windows (PowerShell)
$env:MODEL_PATH="caminho\novo_modelo.pkl"; pytest tests/test_modelo.py
# Linux/Mac
MODEL_PATH=caminho/novo_modelo.pkl pytest tests/test_modelo.py
```

`tests/test_api.py` verifica a integração: predições dos dois exemplos, rejeição de entradas inválidas e entrega do front-end.

## 4. Boas práticas de software seguro

Detalhadas na seção 10 do notebook. Em resumo:

- **Anonimização e minimização (LGPD):** remoção do identificador `ID` e dos atributos `SEX` e `MARRIAGE`, sem perda de desempenho (F1 0,536 sem eles × 0,535 com eles). Com dados reais, CPF e número do cartão seriam pseudonimizados e a idade poderia ser agrupada em faixas.
- **Validação de entrada** no back-end com Pydantic, incluindo a rejeição de campos extras.
- **Integridade do modelo:** o `pickle` só é carregado a partir do repositório, nunca de um arquivo enviado pelo usuário.
- **Portão de qualidade:** o teste com PyTest bloqueia modelos abaixo dos requisitos.
- **Privacidade:** os dados enviados para predição não são armazenados nem registrados em log.
- **Revisão humana** da decisão de crédito (LGPD, art. 20), já que o modelo é uma ferramenta de triagem.

## Observação sobre versões

O `modelo_inadimplencia.pkl` foi gerado com **scikit-learn 1.9.1**, a mesma versão fixada no `requirements.txt`. Se você retreinar o modelo no Colab e usar o arquivo exportado de lá, ajuste a versão do scikit-learn no `requirements.txt` para a que aparece na primeira célula de código do notebook.
