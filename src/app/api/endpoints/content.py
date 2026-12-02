from fastapi import APIRouter

router = APIRouter(tags=["conteudo"])


@router.get("/")
def listar_conteudo():
    """Placeholder. Endpoints de anos, topicos, lições e exercícios implementados na Task 3."""
    return {"mensagem": "Endpoints de conteúdo em implementação (Task 3)"}
