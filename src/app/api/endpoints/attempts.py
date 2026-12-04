"""Endpoints de submissão de tentativas, upload de imagem e histórico (Task 5).

O router é montado em /api/attempts (convenção da Task 1) e também em
/api/tentativas, caminho chamado pelo frontend da Task 4 e usado nos testes
da Task 5.
"""

import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.crud import criar_tentativa, atualizar_andamento, listar_tentativas_por_aluno
from app.database import get_db
from app.models import Exercicio
from app.schemas import (
    TentativaCreate,
    TentativaOut,
    TentativaResultado,
)
from app.services.llm import avaliar_resolucao

router = APIRouter(tags=["tentativas"])

# Diretório onde as imagens das resoluções enviadas pelos alunos são guardadas.
UPLOAD_DIR = Path(__file__).resolve().parents[4] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _normalizar_resposta(texto: Optional[str]) -> str:
    """Normaliza uma resposta para comparação determinística.

    Remove espaços ao redor, colapsa espaços internos, ignora caixa e trata o
    sinal de menos unicode ("−") como hífen ("-").
    """
    if texto is None:
        return ""
    return " ".join(str(texto).strip().lower().replace("−", "-").split())


@router.post("", response_model=TentativaResultado)
def registrar_tentativa(dados: TentativaCreate, db: Session = Depends(get_db)):
    """Salva a tentativa do aluno, valida a resposta contra a resposta
    esperada do exercício e atualiza o andamento. Retorna { correto, feedback }."""
    exercicio = db.get(Exercicio, dados.exercicio_id)
    if exercicio is None:
        raise HTTPException(status_code=404, detail="Exercício não encontrado")

    esperado = exercicio.resposta_esperada
    if esperado:
        correto = _normalizar_resposta(dados.resposta_aluno) == _normalizar_resposta(
            esperado
        )
        if correto:
            feedback = "Resposta correta!"
        else:
            feedback = f"Resposta incorreta. Resposta esperada: {esperado}"
    else:
        correto = None
        feedback = "Este exercício não tem resposta esperada cadastrada."

    # Avaliação por IA (Task 6): enriquece o feedback com o diagnóstico da IA
    # e guarda feedback_ia e explicacao_materia na tentativa. A chamada é
    # feita sempre (acertos e erros) e nunca quebra o fluxo: sem chave ou em
    # falha da API, o app continua com o feedback determinístico apenas.
    feedback_ia = None
    explicacao_materia = None
    try:
        avaliacao = avaliar_resolucao(exercicio.enunciado, dados.resposta_aluno)
        feedback_ia = avaliacao.get("feedback")
        explicacao_materia = avaliacao.get("explicacao_materia")
        if feedback_ia:
            feedback = f"{feedback} {feedback_ia}".strip()
    except Exception:
        feedback_ia = None
        explicacao_materia = None

    tentativa = criar_tentativa(
        db=db,
        exercicio_id=dados.exercicio_id,
        aluno_id=dados.aluno_id,
        resposta_aluno=dados.resposta_aluno,
        imagem_url=dados.imagem_url,
        correto=correto,
        feedback_ia=feedback_ia,
        explicacao_materia=explicacao_materia,
    )
    atualizar_andamento(
        db=db, aluno_id=dados.aluno_id, licao_id=exercicio.licao_id, acertou=bool(correto)
    )

    return {
        "id": tentativa.id,
        "exercicio_id": tentativa.exercicio_id,
        "aluno_id": tentativa.aluno_id,
        "resposta_aluno": tentativa.resposta_aluno,
        "imagem_url": tentativa.imagem_url,
        "correto": tentativa.correto,
        "feedback": feedback,
        "feedback_ia": tentativa.feedback_ia,
        "explicacao_materia": tentativa.explicacao_materia,
        "data": tentativa.data,
    }


@router.get("", response_model=list[TentativaOut])
def listar_tentativas(aluno_id: str = "default", db: Session = Depends(get_db)):
    """Histórico de tentativas do aluno, mais recentes primeiro."""
    return listar_tentativas_por_aluno(db, aluno_id=aluno_id)


upload_router = APIRouter(tags=["upload"])


@upload_router.post("/upload")
def upload_imagem(file: UploadFile = File(...)):
    """Salva o arquivo enviado em uploads/ e retorna a URL de acesso."""
    sufixo = Path(file.filename or "arquivo").suffix
    nome = f"{uuid.uuid4().hex}{sufixo}"
    destino = UPLOAD_DIR / nome
    with destino.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"url": f"/uploads/{nome}"}
