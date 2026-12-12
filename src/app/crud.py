from typing import Any, List, Optional, Type
from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

ModelType = Type[Any]
CreateSchemaType = Type[BaseModel]


def create(db: Session, model: ModelType, data: CreateSchemaType) -> Any:
    obj = model(**data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get(db: Session, model: ModelType, id: Any) -> Optional[Any]:
    return db.get(model, id)


def get_multi(db: Session, model: ModelType, skip: int = 0, limit: int = 100) -> List[Any]:
    return db.execute(select(model).offset(skip).limit(limit)).scalars().all()


def update(db: Session, model: ModelType, id: Any, data: CreateSchemaType) -> Optional[Any]:
    obj = db.get(model, id)
    if not obj:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


def remove(db: Session, model: ModelType, id: Any) -> Optional[Any]:
    obj = db.get(model, id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj


# ---------------------------------------------------------------------------
# Task 5: tentativas e andamento
# ---------------------------------------------------------------------------

def criar_tentativa(
    db: Session,
    exercicio_id: int,
    aluno_id: str,
    resposta_aluno: str,
    imagem_url: Optional[str] = None,
    correto: Optional[bool] = None,
    feedback_ia: Optional[str] = None,
    explicacao_materia: Optional[str] = None,
) -> Any:
    from app.models import Tentativa

    tentativa = Tentativa(
        exercicio_id=exercicio_id,
        aluno_id=aluno_id,
        resposta_aluno=resposta_aluno,
        imagem_url=imagem_url,
        correto=correto,
        feedback_ia=feedback_ia,
        explicacao_materia=explicacao_materia,
    )
    db.add(tentativa)
    db.commit()
    db.refresh(tentativa)
    return tentativa


def atualizar_andamento(
    db: Session, aluno_id: str, licao_id: int, acertou: bool
) -> Any:
    from app.models import Andamento, Exercicio, Tentativa

    andamento = (
        db.query(Andamento)
        .filter_by(aluno_id=aluno_id, licao_id=licao_id)
        .first()
    )
    if andamento is None:
        andamento = Andamento(
            aluno_id=aluno_id,
            licao_id=licao_id,
            exercicios_feitos=0,
            acertos=0,
            concluido=False,
        )
        db.add(andamento)

    andamento.exercicios_feitos += 1
    if acertou:
        andamento.acertos += 1

    # A lição está concluída quando todos os exercícios dela têm pelo menos
    # uma resposta correta do aluno.
    ids_da_licao = [
        row[0]
        for row in db.query(Exercicio.id).filter(Exercicio.licao_id == licao_id).all()
    ]
    if ids_da_licao:
        exercicios_corretos = {
            row[0]
            for row in db.query(Tentativa.exercicio_id)
            .filter(Tentativa.aluno_id == aluno_id, Tentativa.correto.is_(True))
            .distinct()
            .all()
        }
        concluido_agora = set(ids_da_licao).issubset(exercicios_corretos)
        andamento.concluido = concluido_agora
        # Registra a data de conclusão quando a lição é concluída (especifica
        # o campo data_conclusao). Usa datetime.now (não o obsoleto utcnow).
        if concluido_agora and not andamento.data_conclusao:
            andamento.data_conclusao = datetime.now()
    else:
        andamento.concluido = False

    db.add(andamento)
    db.commit()
    db.refresh(andamento)
    return andamento


def listar_tentativas_por_aluno(db: Session, aluno_id: str = "default") -> List[Any]:
    from app.models import Tentativa

    return (
        db.query(Tentativa)
        .filter(Tentativa.aluno_id == aluno_id)
        .order_by(Tentativa.data.desc())
        .all()
    )
