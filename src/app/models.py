from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    Boolean,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class AnoEscolar(Base):
    """Tabela de anos escolares (4o, 5o, 6o, 7o ano)."""

    __tablename__ = "ano_escolar"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(20), nullable=False, unique=True)  # ex.: "4º ano"
    descricao = Column(Text, nullable=True)
    topicos = relationship(
        "Topico", back_populates="ano", cascade="all, delete-orphan"
    )


class Topico(Base):
    """Tópicos de conteúdo por ano escolar."""

    __tablename__ = "topico"
    id = Column(Integer, primary_key=True, index=True)
    ano_id = Column(Integer, ForeignKey("ano_escolar.id"), nullable=False, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text, nullable=True)
    ordem = Column(Integer, default=0, nullable=False)
    ano = relationship("AnoEscolar", back_populates="topicos")
    licoes = relationship(
        "Licao", back_populates="topico", cascade="all, delete-orphan"
    )


class Licao(Base):
    """Lições didáticas por tópico."""

    __tablename__ = "licao"
    id = Column(Integer, primary_key=True, index=True)
    topico_id = Column(Integer, ForeignKey("topico.id"), nullable=False, index=True)
    titulo = Column(String(200), nullable=False)
    conteudo_teoria = Column(Text, nullable=True)
    exemplos_resolvidos = Column(Text, nullable=True)
    ordem = Column(Integer, default=0, nullable=False)
    topico = relationship("Topico", back_populates="licoes")
    exercicios = relationship(
        "Exercicio", back_populates="licao", cascade="all, delete-orphan"
    )


class Exercicio(Base):
    """Exercícios de cada lição."""

    __tablename__ = "exercicio"
    id = Column(Integer, primary_key=True, index=True)
    licao_id = Column(Integer, ForeignKey("licao.id"), nullable=False, index=True)
    enunciado = Column(Text, nullable=False)
    tipo = Column(String(50), default="multipla_escolha", nullable=False)
    resposta_esperada = Column(Text, nullable=True)
    dica = Column(Text, nullable=True)
    ordem = Column(Integer, default=0, nullable=False)
    licao = relationship("Licao", back_populates="exercicios")
    tentativas = relationship(
        "Tentativa", back_populates="exercicio", cascade="all, delete-orphan"
    )


class Tentativa(Base):
    """Tentativas/respostas do aluno a um exercício."""

    __tablename__ = "tentativa"
    id = Column(Integer, primary_key=True, index=True)
    exercicio_id = Column(
        Integer, ForeignKey("exercicio.id"), nullable=False, index=True
    )
    aluno_id = Column(String(100), nullable=False, default="default", index=True)
    resposta_aluno = Column(Text, nullable=False)
    imagem_url = Column(Text, nullable=True)
    correto = Column(Boolean, nullable=True)
    feedback_ia = Column(Text, nullable=True)
    explicacao_materia = Column(Text, nullable=True)
    data = Column(DateTime, default=datetime.utcnow, nullable=False)
    exercicio = relationship("Exercicio", back_populates="tentativas")


class Andamento(Base):
    """Andamento do aluno por lição."""

    __tablename__ = "andamento"
    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(String(100), nullable=False, index=True)
    licao_id = Column(
        Integer, ForeignKey("licao.id"), nullable=False, index=True
    )
    concluido = Column(Boolean, default=False, nullable=False)
    data_conclusao = Column(DateTime, nullable=True)
    exercicios_feitos = Column(Integer, default=0, nullable=False)
    acertos = Column(Integer, default=0, nullable=False)
    __table_args__ = (
        UniqueConstraint("aluno_id", "licao_id", name="uq_andamento_aluno_licao"),
    )
    licao = relationship("Licao")
