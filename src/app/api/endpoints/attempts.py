from fastapi import APIRouter

router = APIRouter(tags=["tentativas"])


@router.get("/")
def listar_tentativas():
    """Placeholder. Endpoints de submissão de tentativas implementados na Task 5."""
    return {"mensagem": "Endpoints de tentativas em implementação (Task 5)"}
