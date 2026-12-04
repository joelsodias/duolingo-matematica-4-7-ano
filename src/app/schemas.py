from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AnoEscolarCreate(BaseModel):
    nome: str
    descricao: Optional[str] = None


class AnoEscolarOut(BaseModel):
    id: int
    nome: str
    descricao: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class TopicoCreate(BaseModel):
    ano_id: int
    nome: str
    descricao: Optional[str] = None
    ordem: int = 0


class TopicoOut(BaseModel):
    id: int
    ano_id: int
    nome: str
    descricao: Optional[str] = None
    ordem: int

    model_config = ConfigDict(from_attributes=True)


class LicaoCreate(BaseModel):
    topico_id: int
    titulo: str
    conteudo_teoria: Optional[str] = None
    exemplos_resolvidos: Optional[str] = None
    ordem: int = 0


class LicaoOut(BaseModel):
    id: int
    topico_id: int
    titulo: str
    conteudo_teoria: Optional[str] = None
    exemplos_resolvidos: Optional[str] = None
    ordem: int

    model_config = ConfigDict(from_attributes=True)


class ExercicioCreate(BaseModel):
    licao_id: int
    enunciado: str
    tipo: str = "multipla_escolha"
    resposta_esperada: Optional[str] = None
    dica: Optional[str] = None
    ordem: int = 0


class ExercicioOut(BaseModel):
    id: int
    licao_id: int
    enunciado: str
    tipo: str
    resposta_esperada: Optional[str] = None
    dica: Optional[str] = None
    ordem: int

    model_config = ConfigDict(from_attributes=True)


class TentativaCreate(BaseModel):
    exercicio_id: int
    aluno_id: str = "default"
    resposta_aluno: str
    imagem_url: Optional[str] = None


class TentativaOut(BaseModel):
    id: int
    exercicio_id: int
    aluno_id: str
    resposta_aluno: str
    imagem_url: Optional[str] = None
    correto: Optional[bool] = None
    feedback_ia: Optional[str] = None
    explicacao_materia: Optional[str] = None
    data: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AndamentoCreate(BaseModel):
    aluno_id: str = "default"
    licao_id: int
    concluido: bool = False


class AndamentoOut(BaseModel):
    aluno_id: str
    licao_id: int
    concluido: bool
    data_conclusao: Optional[datetime] = None
    exercicios_feitos: int = 0
    acertos: int = 0

    model_config = ConfigDict(from_attributes=True)


class TentativaResultado(BaseModel):
    """Retorno de POST /api/tentativas (submissão de resposta)."""

    id: int
    exercicio_id: int
    aluno_id: str
    resposta_aluno: str
    imagem_url: Optional[str] = None
    correto: Optional[bool] = None
    feedback: str
    feedback_ia: Optional[str] = None
    explicacao_materia: Optional[str] = None
    data: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
