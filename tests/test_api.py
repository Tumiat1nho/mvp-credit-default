"""Testes da integração do modelo com a API."""
import pytest
from fastapi.testclient import TestClient

from api.app import app

CLIENTE_EM_DIA = {
    "LIMIT_BAL": 300000, "EDUCATION": 1, "AGE": 40,
    "PAY_1": -1, "PAY_2": -1, "PAY_3": -1, "PAY_4": -1, "PAY_5": -1, "PAY_6": -1,
    "BILL_AMT1": 15000, "BILL_AMT2": 12000, "BILL_AMT3": 14000,
    "BILL_AMT4": 11000, "BILL_AMT5": 13000, "BILL_AMT6": 10000,
    "PAY_AMT1": 12000, "PAY_AMT2": 14000, "PAY_AMT3": 11000,
    "PAY_AMT4": 13000, "PAY_AMT5": 10000, "PAY_AMT6": 9000,
}

CLIENTE_COM_ATRASOS = {
    "LIMIT_BAL": 30000, "EDUCATION": 3, "AGE": 25,
    "PAY_1": 2, "PAY_2": 2, "PAY_3": 2, "PAY_4": 0, "PAY_5": 0, "PAY_6": 0,
    "BILL_AMT1": 29000, "BILL_AMT2": 28500, "BILL_AMT3": 27000,
    "BILL_AMT4": 26000, "BILL_AMT5": 25000, "BILL_AMT6": 24000,
    "PAY_AMT1": 0, "PAY_AMT2": 1000, "PAY_AMT3": 0,
    "PAY_AMT4": 1000, "PAY_AMT5": 1000, "PAY_AMT6": 1000,
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # o "with" dispara o carregamento do modelo
        yield c


def test_cliente_em_dia_e_adimplente(client):
    resposta = client.post("/predict", json=CLIENTE_EM_DIA)
    assert resposta.status_code == 200
    assert resposta.json() == {"classe": 0, "resultado": "Adimplente"}


def test_cliente_com_atrasos_e_inadimplente(client):
    resposta = client.post("/predict", json=CLIENTE_COM_ATRASOS)
    assert resposta.status_code == 200
    assert resposta.json() == {"classe": 1, "resultado": "Inadimplente"}


@pytest.mark.parametrize("campo, valor", [
    ("AGE", -5),          # idade fora do domínio
    ("EDUCATION", 9),     # código de escolaridade inexistente
    ("PAY_1", 15),        # atraso acima de 8 meses
    ("PAY_AMT1", -100),   # pagamento negativo
])
def test_entrada_invalida_e_rejeitada(client, campo, valor):
    resposta = client.post("/predict", json={**CLIENTE_EM_DIA, campo: valor})
    assert resposta.status_code == 422


def test_campo_extra_e_rejeitado(client):
    # Atributos que o modelo não usa (ex.: dados sensíveis) não são aceitos
    resposta = client.post("/predict", json={**CLIENTE_EM_DIA, "SEX": 1})
    assert resposta.status_code == 422


def test_front_end_e_servido(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "Previsão de Inadimplência" in resposta.text
