import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient

from app.database import SessionLocal, Base, engine
from app.main import app
from app.models import AnoEscolar, Exercicio, Licao, Topico


client = TestClient(app)


@pytest.fixture
def db():
    """Sessão de teste do banco de dados (arquivo data/app.db)."""
    Base.metadata.create_all(bind=engine)
    sessao = SessionLocal()
    try:
        yield sessao
    finally:
        sessao.rollback()
        sessao.close()


def _ou_criar(sessao, modelo, chave, **padroes):
    """Retorna o registro existente ou cria um novo.

    ``chave`` são as colunas de busca (ex.: a coluna única) e ``padroes`` são
    usados apenas ao criar um novo registro.
    """
    instancia = sessao.query(modelo).filter_by(**chave).first()
    if instancia is None:
        instancia = modelo(**chave, **padroes)
        sessao.add(instancia)
        sessao.flush()
    return instancia


def criar_exercicio(db, enunciado, resposta_esperada, tipo="multipla_escolha"):
    """Cria ano/tópico/lição (reutilizando o ano 7º ano) e insere um
    exercício com a resposta esperada informada. O tópico e a lição são
    únicos por chamada, deixando o andamento isolado e determinístico.
    Retorna o exercício criado."""
    sufixo = uuid.uuid4().hex[:8]
    ano = _ou_criar(db, AnoEscolar, chave={"nome": "7º ano"}, descricao="7º ano (testes)")
    topico = _ou_criar(
        db,
        Topico,
        chave={"ano_id": ano.id, "nome": f"Álgebra (testes) — {sufixo}"},
        descricao="testes", ordem=1,
    )
    licao = _ou_criar(
        db, Licao, chave={"topico_id": topico.id, "titulo": f"Exercício de teste ({sufixo})"},
        conteudo_teoria="", ordem=1,
    )
    exercicio = Exercicio(
        licao_id=licao.id,
        enunciado=enunciado,
        tipo=tipo,
        resposta_esperada=resposta_esperada,
        ordem=1,
    )
    db.add(exercicio)
    db.commit()
    db.refresh(exercicio)
    return exercicio
