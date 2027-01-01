from typing import Any, List, Dict, Optional
from fastapi import FastAPI, HTTPException, Query
import requests

app = FastAPI()

@app.get('/api/hello')
def hello_world() -> Dict[str, str]:
    return {'Hello': 'World'}

@app.get('/api/restaurantes/')
def get_restaurantes(restaurante: Optional[str] = Query(None)):
    url: str = 'https://guilhermeonrails.github.io/api-restaurantes/restaurantes.json'

    try:
        response: requests.Response = requests.get(url, timeout=10)
        response.raise_for_status()
        dados_json: List[Dict[str, Any]] = response.json()
    except (requests.RequestException, ValueError):
        raise HTTPException(status_code=502, detail='Falha ao consultar a fonte de dados externa')

    # Se não filtrar por restaurante, retorna todos
    if restaurante is None:
        return {'Dados': dados_json}

    cardapio: List[Dict[str, str]] = [
        {
            'item': str(item.get('Item', '')),
            'price': str(item.get('price', '')),
            'description': str(item.get('description', ''))
        }
        for item in dados_json
        if item.get('Company', '').lower() == restaurante.lower()
    ]

    return {'Restaurante': restaurante, 'Cardapio': cardapio}
