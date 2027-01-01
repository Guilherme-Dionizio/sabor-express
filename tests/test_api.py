import pytest
import requests
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)

CARDAPIO = [
    {"Company": "KFC", "Item": "Frango", "price": 45.5, "description": "Crocante"},
    {"Company": "Pizza Hut", "Item": "Pizza", "price": 60.0, "description": "Grande"},
]


class RespostaFalsa:
    def __init__(self, status_code=200, dados=None):
        self.status_code = status_code
        self.dados = dados

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError()

    def json(self):
        return self.dados


# Os testes não acessam a internet: requests.get é substituído
@pytest.fixture
def fonte(monkeypatch):
    def definir(resposta=None, erro=None):
        def get_falso(*args, **kwargs):
            if erro:
                raise erro
            return resposta
        monkeypatch.setattr(main.requests, "get", get_falso)
    return definir


def test_hello():
    assert client.get("/api/hello").json() == {"Hello": "World"}


def test_lista_sem_filtro(fonte):
    fonte(RespostaFalsa(dados=CARDAPIO))
    resposta = client.get("/api/restaurantes/")
    assert resposta.status_code == 200
    assert resposta.json() == {"Dados": CARDAPIO}


def test_filtra_ignorando_maiusculas(fonte):
    fonte(RespostaFalsa(dados=CARDAPIO))
    resposta = client.get("/api/restaurantes/", params={"restaurante": "kfc"})
    assert resposta.json()["Cardapio"] == [
        {"item": "Frango", "price": "45.5", "description": "Crocante"}
    ]


def test_restaurante_desconhecido_tem_cardapio_vazio(fonte):
    fonte(RespostaFalsa(dados=CARDAPIO))
    resposta = client.get("/api/restaurantes/", params={"restaurante": "Outro"})
    assert resposta.json()["Cardapio"] == []


@pytest.mark.parametrize("erro", [requests.ConnectionError(), requests.Timeout()])
def test_fonte_fora_do_ar_retorna_502(fonte, erro):
    fonte(erro=erro)
    assert client.get("/api/restaurantes/").status_code == 502


def test_erro_da_fonte_retorna_502(fonte):
    fonte(RespostaFalsa(status_code=503))
    assert client.get("/api/restaurantes/").status_code == 502
