"""Esquemas de entrada e saída da API, com validação de domínio de cada atributo."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# Situação de pagamento: -2 = sem consumo, -1 = pago em dia, 0 = rotativo, 1..8 = meses de atraso
Atraso = Field(ge=-2, le=8)
Fatura = Field(ge=-1_000_000, le=10_000_000)
Pagamento = Field(ge=0, le=10_000_000)


class ClienteEntrada(BaseModel):
    """Dados de um cliente de cartão para a predição."""

    model_config = ConfigDict(extra="forbid")

    LIMIT_BAL: int = Field(ge=1_000, le=10_000_000, description="Limite de crédito (NT$)")
    EDUCATION: Literal[1, 2, 3, 4] = Field(description="1 = pós, 2 = universidade, 3 = ensino médio, 4 = outros")
    AGE: int = Field(ge=18, le=100, description="Idade em anos")

    PAY_1: int = Atraso
    PAY_2: int = Atraso
    PAY_3: int = Atraso
    PAY_4: int = Atraso
    PAY_5: int = Atraso
    PAY_6: int = Atraso

    BILL_AMT1: int = Fatura
    BILL_AMT2: int = Fatura
    BILL_AMT3: int = Fatura
    BILL_AMT4: int = Fatura
    BILL_AMT5: int = Fatura
    BILL_AMT6: int = Fatura

    PAY_AMT1: int = Pagamento
    PAY_AMT2: int = Pagamento
    PAY_AMT3: int = Pagamento
    PAY_AMT4: int = Pagamento
    PAY_AMT5: int = Pagamento
    PAY_AMT6: int = Pagamento


class PredicaoSaida(BaseModel):
    """Resultado da predição."""

    classe: Literal[0, 1]
    resultado: str
