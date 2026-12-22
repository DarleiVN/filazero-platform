import os
from contextlib import asynccontextmanager

import psycopg
import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.environ["DATABASE_URL"]
REDIS_URL = os.environ["REDIS_URL"]

cache = redis.Redis.from_url(REDIS_URL)


def conectar():
    return psycopg.connect(DATABASE_URL)


@asynccontextmanager
async def lifespan(app):
    with conectar() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS pedidos ("
            "id SERIAL PRIMARY KEY, descricao TEXT NOT NULL)"
        )
    yield


app = FastAPI(title="filazero-pedidos", lifespan=lifespan)


class Pedido(BaseModel):
    descricao: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with conectar() as conn:
            conn.execute("SELECT 1")
        cache.ping()
    except Exception:
        raise HTTPException(status_code=503, detail="dependencias indisponiveis")
    return {"status": "pronto"}


@app.post("/pedidos")
def criar_pedido(pedido: Pedido):
    with conectar() as conn:
        linha = conn.execute(
            "INSERT INTO pedidos (descricao) VALUES (%s) RETURNING id",
            (pedido.descricao,),
        ).fetchone()
    return {"id": linha[0], "descricao": pedido.descricao}


@app.get("/pedidos")
def listar_pedidos():
    with conectar() as conn:
        linhas = conn.execute("SELECT id, descricao FROM pedidos ORDER BY id").fetchall()
    return [{"id": l[0], "descricao": l[1]} for l in linhas]


@app.get("/visitas")
def visitas():
    return {"visitas": cache.incr("visitas")}
