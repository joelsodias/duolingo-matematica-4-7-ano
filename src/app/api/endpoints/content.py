from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud import get, get_multi
from app.database import get_db
from app.models import AnoEscolar, Exercicio, Licao, Topico
from app.schemas import AnoEscolarOut, ExercicioOut, LicaoOut, TopicoOut

router = APIRouter(tags=["conteudo"])


@router.get("/")
def listar_conteudo():
    """Raiz da API de conteúdos (Task 3 implementada)."""
    return {
        "mensagem": "API de conteúdos: /anos, /anos/{ano_id}/topicos, "
        "/topicos/{topico_id}/licoes, /licoes/{licao_id}, "
        "/licoes/{licao_id}/exercicios, /exercicios/{exercicio_id}"
    }


def _buscar_multi_ordenado(db: Session, model, campo_filtro: str | None = None,
                           valor_filtro=None):
    """Busca registros com crud.get_multi, filtra por chave estrangeira quando
    informado e ordena pelo campo ``ordem`` para navegação didática."""
    itens = get_multi(db, model)
    if campo_filtro is not None:
        itens = [i for i in itens if getattr(i, campo_filtro) == valor_filtro]
    return sorted(itens, key=lambda i: i.ordem)


@router.get("/anos", response_model=list[AnoEscolarOut])
def listar_anos(db: Session = Depends(get_db)):
    """Lista os anos escolares (4º, 5º, 6º, 7º ano)."""
    return sorted(get_multi(db, AnoEscolar), key=lambda a: a.id)


@router.get("/anos/{ano_id}/topicos", response_model=list[TopicoOut])
def listar_topicos_do_ano(ano_id: int, db: Session = Depends(get_db)):
    """Tópicos de um ano escolar, ordenados por ordem."""
    if not get(db, AnoEscolar, ano_id):
        raise HTTPException(status_code=404, detail="Ano escolar não encontrado")
    return _buscar_multi_ordenado(db, Topico, "ano_id", ano_id)


@router.get("/topicos/{topico_id}/licoes", response_model=list[LicaoOut])
def listar_licoes_do_topico(topico_id: int, db: Session = Depends(get_db)):
    """Lições de um tópico, ordenadas por ordem."""
    if not get(db, Topico, topico_id):
        raise HTTPException(status_code=404, detail="Tópico não encontrado")
    return _buscar_multi_ordenado(db, Licao, "topico_id", topico_id)


@router.get("/licoes/{licao_id}", response_model=LicaoOut)
def obter_licao(licao_id: int, db: Session = Depends(get_db)):
    """Lição completa com teoria e exemplos resolvidos."""
    licao = get(db, Licao, licao_id)
    if not licao:
        raise HTTPException(status_code=404, detail="Lição não encontrada")
    return licao


@router.get("/licoes/{licao_id}/exercicios", response_model=list[ExercicioOut])
def listar_exercicios_da_licao(licao_id: int, db: Session = Depends(get_db)):
    """Exercícios de uma lição, ordenados por ordem."""
    if not get(db, Licao, licao_id):
        raise HTTPException(status_code=404, detail="Lição não encontrada")
    return _buscar_multi_ordenado(db, Exercicio, "licao_id", licao_id)


@router.get("/exercicios/{exercicio_id}", response_model=ExercicioOut)
def obter_exercicio(exercicio_id: int, db: Session = Depends(get_db)):
    """Detalhe de um exercício."""
    exercicio = get(db, Exercicio, exercicio_id)
    if not exercicio:
        raise HTTPException(status_code=404, detail="Exercício não encontrado")
    return exercicio
