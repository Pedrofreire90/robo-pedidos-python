"""
API de pedidos — FastAPI sobre o banco do robô de RPA
=====================================================

O robô (robo_pedidos.py) grava os pedidos validados em pedidos.db.
Esta API expõe esses mesmos dados pela web, como uma API REST de verdade:
é a evolução natural do projeto — e o que as vagas pedem quando falam
em "APIs REST".

Como rodar:
    pip install -r requirements.txt
    uvicorn api:app --reload

Depois abra no navegador:
    http://127.0.0.1:8000/docs   (documentação interativa, dá para testar por lá)

Endpoints:
    GET /                — status da API
    GET /pedidos         — todos os pedidos processados
    GET /pedidos/{id}    — um pedido pelo id (404 se não existir)
    GET /resumo          — total por produto (o mesmo GROUP BY do robô)
"""

import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException

PASTA = Path(__file__).parent
BANCO = PASTA / "pedidos.db"

app = FastAPI(
    title="API de Pedidos",
    description="Pedidos processados pelo robô de RPA — Python + SQL + FastAPI",
)


def conectar():
    """Abre o banco do robô e devolve linhas como dicionário."""
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


@app.get("/")
def raiz():
    return {"status": "ok", "projeto": "API de Pedidos — robô de RPA"}


@app.get("/pedidos")
def listar_pedidos():
    conexao = conectar()
    linhas = conexao.execute(
        "SELECT * FROM pedidos_processados ORDER BY id"
    ).fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]


@app.get("/resumo")
def resumo_por_produto():
    """O mesmo resumo do robô, agora servido pela API."""
    conexao = conectar()
    linhas = conexao.execute(
        """SELECT produto, COUNT(*) AS qtd_pedidos,
                  SUM(quantidade) AS qtd_itens,
                  ROUND(SUM(total), 2) AS valor_total
           FROM pedidos_processados
           GROUP BY produto ORDER BY valor_total DESC"""
    ).fetchall()
    conexao.close()
    return [dict(linha) for linha in linhas]


@app.get("/pedidos/{pedido_id}")
def buscar_pedido(pedido_id: int):
    conexao = conectar()
    linha = conexao.execute(
        "SELECT * FROM pedidos_processados WHERE id = ?", (pedido_id,)
    ).fetchone()
    conexao.close()
    if linha is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return dict(linha)
