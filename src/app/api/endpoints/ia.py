from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.llm import avaliar_resolucao

router = APIRouter(tags=["ia"])


class AvaliarRequest(BaseModel):
    enunciado: str
    resolucao_aluno: str


class AvaliarResponse(BaseModel):
    correto: Optional[bool]
    feedback: str
    explicacao_materia: str


@router.post("/avaliar", response_model=AvaliarResponse)
def avaliar(dados: AvaliarRequest):
    """Avalia a resolução do aluno com o Google Gemini.

    Recebe { enunciado, resolucao_aluno } e retorna { correto, feedback,
    explicacao_materia }. Sem GEMINI_API_KEY ou em falha da API, retorna o
    fallback de "IA indisponível" e o app continua funcionando.
    """
    return avaliar_resolucao(dados.enunciado, dados.resolucao_aluno)


@router.get("/")
def ia_info():
    return {"servico": "IA", "mensagem": "Use POST /api/ia/avaliar"}
