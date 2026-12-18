"""API FastAPI que serve o modelo de inadimplência e a interface web."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api import model_service
from api.schemas import ClienteEntrada, PredicaoSaida

FRONT_DIR = Path(__file__).resolve().parent.parent / "front"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # O modelo é carregado uma única vez, na inicialização do back-end
    app.state.model = model_service.load_model()
    yield


app = FastAPI(
    title="API de Previsão de Inadimplência",
    description="Classifica se um cliente de cartão de crédito ficará inadimplente no mês seguinte.",
    version="1.0.0",
    lifespan=lifespan,
)

# Permite abrir o front-end direto do arquivo (file://) durante o desenvolvimento
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["POST"], allow_headers=["*"])


@app.post("/predict", response_model=PredicaoSaida, tags=["Predição"])
def predict(cliente: ClienteEntrada) -> PredicaoSaida:
    """Recebe os dados do cliente e retorna a classe prevista.

    Os dados recebidos não são armazenados nem registrados em log.
    """
    classe = model_service.predict(app.state.model, cliente.model_dump())
    return PredicaoSaida(classe=classe, resultado=model_service.CLASSES[classe])


# Front-end servido pelo próprio back-end (precisa vir depois das rotas da API)
app.mount("/", StaticFiles(directory=FRONT_DIR, html=True), name="front")
