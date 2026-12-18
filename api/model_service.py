"""Carregamento do modelo de machine learning e execução das predições."""
import os
import pickle
from pathlib import Path

import pandas as pd

# Ordem dos atributos exatamente como no treino (ver notebook, seção 4)
FEATURES = [
    "LIMIT_BAL", "EDUCATION", "AGE",
    "PAY_1", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6",
    "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
    "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
]

DEFAULT_MODEL_PATH = Path(__file__).parent / "model" / "modelo_inadimplencia.pkl"
CLASSES = {0: "Adimplente", 1: "Inadimplente"}


def model_path() -> Path:
    """Caminho do modelo; pode ser trocado pela variável de ambiente MODEL_PATH."""
    return Path(os.getenv("MODEL_PATH", DEFAULT_MODEL_PATH))


def load_model(path: Path | None = None):
    """Carrega o pipeline (scaler + classificador) exportado pelo notebook.

    Só deve receber arquivos do próprio repositório: pickle pode executar
    código ao ser carregado, então nunca carregamos arquivos enviados por usuários.
    """
    with open(path or model_path(), "rb") as arquivo:
        return pickle.load(arquivo)


def predict(model, dados: dict) -> int:
    """Retorna a classe prevista (0 = adimplente, 1 = inadimplente) para um cliente."""
    entrada = pd.DataFrame([dados], columns=FEATURES)
    return int(model.predict(entrada)[0])
