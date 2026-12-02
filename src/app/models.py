from sqlalchemy import Column, Integer

from app.database import Base


class AnoEscolar(Base):
    """Tabela de anos escolares (4o, 5o, 6o, 7o ano).

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "ano_escolar"
    id = Column(Integer, primary_key=True, index=True)


class Topico(Base):
    """Tópicos de conteúdo por ano escolar.

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "topico"
    id = Column(Integer, primary_key=True, index=True)


class Licao(Base):
    """Lições didáticas por tópico.

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "licao"
    id = Column(Integer, primary_key=True, index=True)


class Exercicio(Base):
    """Exercícios de cada lição.

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "exercicio"
    id = Column(Integer, primary_key=True, index=True)


class Tentativa(Base):
    """Tentativas/respostas do aluno a um exercício.

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "tentativa"
    id = Column(Integer, primary_key=True, index=True)


class Andamento(Base):
    """Andamento do aluno por lição.

    Task 2: preencher colunas e relacionamentos.
    """

    __tablename__ = "andamento"
    id = Column(Integer, primary_key=True, index=True)
