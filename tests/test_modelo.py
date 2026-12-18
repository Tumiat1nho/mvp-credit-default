"""Teste de desempenho do modelo (portão de qualidade antes da implantação).

O modelo é avaliado no conjunto de teste exportado pelo notebook (golden_test.csv),
que nunca foi usado no treino. Se qualquer métrica ficar abaixo do limite,
o teste falha e o modelo NÃO deve ser implantado.

Para validar um modelo candidato antes de substituir o atual:
    MODEL_PATH=caminho/do/novo_modelo.pkl pytest tests/test_modelo.py
"""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from api import model_service

GOLDEN_PATH = Path(__file__).parent / "data" / "golden_test.csv"
ALVO = "DEFAULT"

# Requisitos de desempenho (justificativa no README e na seção 9 do notebook).
# A classe 1 (inadimplente) é minoritária (~22%), por isso o foco em recall e F1.
LIMITES = {
    "f1": 0.50,         # métrica principal: equilíbrio entre precisão e recall da classe 1
    "recall": 0.55,     # detectar pelo menos 55% dos inadimplentes
    "precision": 0.45,  # no máximo ~55% de alarmes falsos entre os sinalizados
    "accuracy": 0.75,   # não pode cair muito abaixo do modelo que sempre prevê "adimplente" (~0,78)
}

METRICAS = {
    "f1": f1_score,
    "recall": recall_score,
    "precision": precision_score,
    "accuracy": accuracy_score,
}


@pytest.fixture(scope="module")
def golden():
    dados = pd.read_csv(GOLDEN_PATH)
    return dados[model_service.FEATURES], dados[ALVO]


@pytest.fixture(scope="module")
def predicoes(golden):
    X, _ = golden
    modelo = model_service.load_model()
    return modelo.predict(X)


def test_conjunto_de_teste_tem_as_colunas_do_modelo(golden):
    X, y = golden
    assert list(X.columns) == model_service.FEATURES
    assert set(y.unique()) == {0, 1}


def test_modelo_preve_apenas_classes_validas(predicoes, golden):
    _, y = golden
    assert len(predicoes) == len(y)
    assert set(predicoes) <= {0, 1}


def test_modelo_detecta_inadimplentes(predicoes):
    # Um modelo que nunca prevê a classe 1 é inútil, mesmo com acurácia alta
    assert (predicoes == 1).any(), "O modelo nunca prevê inadimplência"


@pytest.mark.parametrize("metrica", LIMITES.keys())
def test_desempenho_minimo(metrica, predicoes, golden):
    _, y = golden
    valor = METRICAS[metrica](y, predicoes)
    assert valor >= LIMITES[metrica], (
        f"{metrica} = {valor:.3f} está abaixo do mínimo exigido ({LIMITES[metrica]:.2f}). "
        "Modelo reprovado para implantação."
    )
