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

from app.crud import criar_tentativa, atualizar_andamento, listar_tentativas_por_aluno, get
from app.database import get_db
from app.models import Exercicio
from app.schemas import (
    TentativaCreate,
    TentativaOut,
    TentativaResultado,
)
from app.services.llm import avaliar_resolucao, _chave_configurada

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
        # Anexa o diagnóstico da IA ao feedback do aluno apenas quando a chave
        # está configurada e a chamada efetivamente retornou um diagnóstico real
        # (não a mensagem de infraestrutura "IA indisponível: ..."). Sem chave,
        # o feedback do aluno fica apenas com o resultado determinístico. O
        # feedback_ia continua sendo persistido no registro da Tentativa para o
        # painel de progresso.
        if _chave_configurada() and feedback_ia and not str(feedback_ia).startswith("IA indisponível:"):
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


# ---------------------------------------------------------------------------
# Task 7: andamento (painel de progresso do aluno)
#
# Endpoints de consulta (somente leitura): resumo geral do aluno e
# andamento de uma lição específica. O router é montado em /api/andamento
# em app/main.py, ao lado de /api/content, /api/attempts e /api/ia.
# ---------------------------------------------------------------------------

andamento_router = APIRouter(tags=["andamento"])


@andamento_router.get("")
def resumo_andamento(
    aluno_id: str = "default", db: Session = Depends(get_db)
):
    """Resumo de andamento do aluno.

    Retorna lições concluídas, total de exercícios respondidos, acertos,
    erros e porcentagem de aproveitamento (0 a 100). Sem tentativas,
    todos os valores vêm zerados.
    """
    from app.models import Andamento, Tentativa

    tentativas = (
        db.query(Tentativa)
        .filter(Tentativa.aluno_id == aluno_id)
        .all()
    )
    total_exercicios = len({t.exercicio_id for t in tentativas})
    acertos = sum(1 for t in tentativas if t.correto is True)
    erros = sum(1 for t in tentativas if t.correto is False)
    porcentagem = round((acertos / total_exercicios) * 100, 2) if total_exercicios else 0.0

    licoes_concluidas = (
        db.query(Andamento)
        .filter(Andamento.aluno_id == aluno_id, Andamento.concluido.is_(True))
        .count()
    )

    return {
        "aluno_id": aluno_id,
        "licoes_concluidas": licoes_concluidas,
        "total_exercicios": total_exercicios,
        "acertos": acertos,
        "erros": erros,
        "porcentagem": porcentagem,
    }


@andamento_router.get("/licoes/{licao_id}")
def andamento_por_licao(
    licao_id: int, aluno_id: str = "default", db: Session = Depends(get_db)
):
    """Andamento do aluno em uma lição específica.

    Retorna exercícios feitos, acertos, erros e se a lição está concluída.
    Retorna 404 se a lição não existir.
    """
    from app.models import Andamento, Licao

    if not get(db, Licao, licao_id):
        raise HTTPException(status_code=404, detail="Lição não encontrada")

    andamento = (
        db.query(Andamento)
        .filter_by(aluno_id=aluno_id, licao_id=licao_id)
        .first()
    )
    if andamento is None:
        return {
            "aluno_id": aluno_id,
            "licao_id": licao_id,
            "concluido": False,
            "data_conclusao": None,
            "exercicios_feitos": 0,
            "acertos": 0,
            "erros": 0,
        }

    return {
        "aluno_id": andamento.aluno_id,
        "licao_id": andamento.licao_id,
        "concluido": andamento.concluido,
        "data_conclusao": andamento.data_conclusao,
        "exercicios_feitos": andamento.exercicios_feitos,
        "acertos": andamento.acertos,
        "erros": andamento.exercicios_feitos - andamento.acertos,
    }
