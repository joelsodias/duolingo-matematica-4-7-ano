from fastapi import APIRouter

router = APIRouter(tags=["ia"])


@router.post("/avaliar")
def avaliar_placeholder():
    """Placeholder. Avaliação por IA integrada na Task 6 via app.services.llm."""
    return {"mensagem": "Avaliação por IA em implementação (Task 6)"}


@router.get("/")
def ia_info():
    return {"servico": "IA", "mensagem": "Use POST /api/ia/avaliar (Task 6)"}
