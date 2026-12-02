import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from app.database import SessionLocal, init_db
from app.models import AnoEscolar, Exercicio


def test_tabelas_criadas_e_seed_populado():
    init_db()  # cria todas as tabelas e roda o seed de conteúdos
    db = SessionLocal()
    try:
        anos = db.query(AnoEscolar).all()
        assert len(anos) == 4  # 4º, 5º, 6º, 7º
        ex = db.query(Exercicio).filter(Exercicio.enunciado.like("%x/2%")).first()
        assert ex is not None
    finally:
        db.close()
