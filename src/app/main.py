from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.endpoints import attempts, content, ia
from app.database import Base, engine, SessionLocal

app = FastAPI(title="Duolingo Matemática — 4º ao 7º ano")

# CORS liberado para a rede local (tablet acessa via IP da máquina anfitriã)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}


# Rotas da API em /api (implementadas parcialmente; preenchidas nas tarefas seguintes)
app.include_router(content.router, prefix="/api/content")
app.include_router(attempts.router, prefix="/api/attempts")
# Alias do caminho chamado pelo frontend (Task 4) e usado nos testes (Task 5).
app.include_router(attempts.router, prefix="/api/tentativas")
# Upload dedicado (apenas o endpoint de upload): exposto em /api/upload
# (chamado pelo frontend da Task 4) e mantido em /api/tentativas/upload
# (caminho já existente). O router de attempts não é montado em /api para não
# duplicar POST/GET "/" sob /api.
app.include_router(attempts.upload_router, prefix="/api")
app.include_router(attempts.upload_router, prefix="/api/tentativas")
app.include_router(ia.router, prefix="/api/ia")
# Painel de andamento (Task 7): resumo do aluno e andamento por lição.
app.include_router(attempts.andamento_router, prefix="/api/andamento")

# Arquivos de imagem enviados pelos alunos via POST /api/upload.
uploads_dir = Path(__file__).resolve().parents[2] / "uploads"
uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

# Frontend (HTML/JS puro) servido a partir de / — montado por último para não
# sobrepor as rotas de API, de upload e de health.
app.mount(
    "/",
    StaticFiles(directory=str(Path(__file__).resolve().parent / "static"), html=True),
    name="static",
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    # Seed de conteúdos (Task 2): executado quando app/seed.py existir.
    try:
        from app.seed import seed_conteudos  # type: ignore

        db = SessionLocal()
        try:
            seed_conteudos(db)
        finally:
            db.close()
    except Exception:
        pass
